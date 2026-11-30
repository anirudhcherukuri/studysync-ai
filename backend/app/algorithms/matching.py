import re
from typing import Dict, Iterable, List, Set, Tuple
from app.models.models import CollaborationRequest, StudentPreference, StudentProfile, User

SKILL_LEVEL_MAP = {
    "beginner": 1,
    "intermediate": 2,
    "advanced": 3,
}

STOPWORDS = {
    "a", "an", "the", "and", "or", "to", "in", "for", "of", "with", "on", "at", "by", "from", "my", "learn", "study"
}


def _normalize_list(items: Iterable[str]) -> List[str]:
    seen = set()
    result = []
    for item in items or []:
        cleaned = item.strip()
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            result.append(cleaned)
    return result


def _tokenize_goals(goals: Iterable[str]) -> Set[str]:
    tokens: Set[str] = set()
    for g in goals or []:
        for word in re.findall(r"[a-z0-9]+", g.lower()):
            if word not in STOPWORDS and len(word) > 1:
                tokens.add(word)
    return tokens


def _set_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    if intersection == 0:
        return 0.0
    union = len(set_a | set_b)
    jaccard = intersection / union
    overlap_min = intersection / min(len(set_a), len(set_b))
    return 0.6 * jaccard + 0.4 * overlap_min


def compute_subject_similarity(subjects_a: List[str], subjects_b: List[str]) -> Tuple[float, List[str]]:
    map_a = {s.strip().lower(): s.strip() for s in subjects_a if s.strip()}
    map_b = {s.strip().lower(): s.strip() for s in subjects_b if s.strip()}
    shared_keys = set(map_a.keys()) & set(map_b.keys())
    shared = [map_a[k] for k in sorted(shared_keys)]
    score = _set_similarity(set(map_a.keys()), set(map_b.keys()))
    return score, shared


def compute_goal_similarity(goals_a: List[str], goals_b: List[str]) -> Tuple[float, List[str]]:
    map_a = {g.strip().lower(): g.strip() for g in goals_a if g.strip()}
    map_b = {g.strip().lower(): g.strip() for g in goals_b if g.strip()}
    exact_shared_keys = set(map_a.keys()) & set(map_b.keys())
    exact_shared = [map_a[k] for k in sorted(exact_shared_keys)]

    exact_score = _set_similarity(set(map_a.keys()), set(map_b.keys()))
    tokens_a = _tokenize_goals(goals_a)
    tokens_b = _tokenize_goals(goals_b)
    token_score = _set_similarity(tokens_a, tokens_b)

    combined = 0.55 * exact_score + 0.45 * token_score
    return min(combined, 1.0), exact_shared


def compute_availability_overlap(
    days_a: List[str],
    days_b: List[str],
    slots_a: List[str],
    slots_b: List[str],
) -> Tuple[float, List[str], List[str]]:
    d_map_a = {d.strip().lower(): d.strip() for d in days_a if d.strip()}
    d_map_b = {d.strip().lower(): d.strip() for d in days_b if d.strip()}
    shared_days = [d_map_a[k] for k in sorted(set(d_map_a.keys()) & set(d_map_b.keys()))]
    day_score = _set_similarity(set(d_map_a.keys()), set(d_map_b.keys()))

    s_map_a = {s.strip().lower(): s.strip() for s in slots_a if s.strip()}
    s_map_b = {s.strip().lower(): s.strip() for s in slots_b if s.strip()}
    shared_slots = [s_map_a[k] for k in sorted(set(s_map_a.keys()) & set(s_map_b.keys()))]
    slot_score = _set_similarity(set(s_map_a.keys()), set(s_map_b.keys()))

    combined = 0.55 * day_score + 0.45 * slot_score
    return combined, shared_days, shared_slots


def compute_skill_compatibility(level_a: str, level_b: str) -> float:
    a = SKILL_LEVEL_MAP.get((level_a or "intermediate").strip().lower(), 2)
    b = SKILL_LEVEL_MAP.get((level_b or "intermediate").strip().lower(), 2)
    diff = abs(a - b)
    if diff == 0:
        return 1.0
    if diff == 1:
        return 0.7
    return 0.35


def compute_learning_preference(
    mode_a: str,
    mode_b: str,
    style_a: str,
    style_b: str,
    size_a: int,
    size_b: int,
) -> float:
    ma = (mode_a or "group").strip().lower()
    mb = (mode_b or "group").strip().lower()
    if ma == mb:
        mode_score = 1.0
    elif "hybrid" in (ma, mb):
        mode_score = 0.75
    else:
        mode_score = 0.2

    sa = (style_a or "discussion").strip().lower()
    sb = (style_b or "discussion").strip().lower()
    style_score = 1.0 if sa == sb else 0.4

    size_diff = abs((size_a or 4) - (size_b or 4))
    size_score = max(0.0, 1.0 - size_diff / 6.0)

    return 0.4 * mode_score + 0.35 * style_score + 0.25 * size_score


def build_explanation(
    shared_subjects: List[str],
    shared_goals: List[str],
    overlapping_days: List[str],
    overlapping_slots: List[str],
    level_a: str,
    level_b: str,
    style_a: str,
    style_b: str,
) -> str:
    parts: List[str] = []
    if shared_subjects:
        parts.append(f"Shares focus in {', '.join(shared_subjects[:3])}")
    if shared_goals:
        parts.append(f"aligned on '{shared_goals[0]}'")
    if overlapping_days and overlapping_slots:
        parts.append(f"available together on {', '.join(overlapping_days[:3])} ({', '.join(overlapping_slots[:2])})")
    elif overlapping_days:
        parts.append(f"free on {', '.join(overlapping_days[:3])}")
    if (level_a or "").lower() == (level_b or "").lower():
        parts.append(f"matched {level_b} skill level")
    else:
        parts.append(f"complementary {level_b} background")
    if (style_a or "").lower() == (style_b or "").lower():
        parts.append(f"prefers {style_b.replace('_', ' ')} collaboration")

    if not parts:
        return "Potential cross-disciplinary study partner with complementary availability."
    sentence = "; ".join(parts)
    return sentence[0].upper() + sentence[1:] + "."


def calculate_match_for_pair(
    current_profile: StudentProfile,
    current_pref: StudentPreference,
    candidate_user: User,
    candidate_profile: StudentProfile,
    candidate_pref: StudentPreference,
    connection_status: str | None = None,
) -> Dict:
    subjects_a = _normalize_list((current_pref.subjects or []) + (current_profile.subjects or []))
    subjects_b = _normalize_list((candidate_pref.subjects or []) + (candidate_profile.subjects or []))

    goals_a = _normalize_list((current_pref.learning_goals or []) + (current_profile.learning_goals or []))
    goals_b = _normalize_list((candidate_pref.learning_goals or []) + (candidate_profile.learning_goals or []))

    subj_sim, shared_subjects = compute_subject_similarity(subjects_a, subjects_b)
    goal_sim, shared_goals = compute_goal_similarity(goals_a, goals_b)
    avail_sim, overlapping_days, overlapping_slots = compute_availability_overlap(
        current_pref.available_days or [],
        candidate_pref.available_days or [],
        current_pref.available_slots or [],
        candidate_pref.available_slots or [],
    )
    skill_sim = compute_skill_compatibility(
        current_pref.skill_level or current_profile.skill_level,
        candidate_pref.skill_level or candidate_profile.skill_level,
    )
    pref_sim = compute_learning_preference(
        current_pref.learning_mode,
        candidate_pref.learning_mode,
        current_pref.collaboration_style,
        candidate_pref.collaboration_style,
        current_pref.preferred_group_size,
        candidate_pref.preferred_group_size,
    )

    # Exact required weights: 30% + 25% + 20% + 15% + 10% = 100%
    weighted_score = (
        0.30 * subj_sim
        + 0.25 * goal_sim
        + 0.20 * avail_sim
        + 0.15 * skill_sim
        + 0.10 * pref_sim
    ) * 100.0

    explanation = build_explanation(
        shared_subjects=shared_subjects,
        shared_goals=shared_goals,
        overlapping_days=overlapping_days,
        overlapping_slots=overlapping_slots,
        level_a=current_pref.skill_level or current_profile.skill_level,
        level_b=candidate_pref.skill_level or candidate_profile.skill_level,
        style_a=current_pref.collaboration_style,
        style_b=candidate_pref.collaboration_style,
    )

    return {
        "user_id": candidate_user.id,
        "full_name": candidate_user.full_name,
        "email": candidate_user.email,
        "college": candidate_profile.college,
        "degree": candidate_profile.degree,
        "academic_year": candidate_profile.academic_year,
        "bio": candidate_profile.bio,
        "avatar_url": candidate_profile.avatar_url,
        "skill_level": candidate_pref.skill_level or candidate_profile.skill_level,
        "subjects": subjects_b,
        "learning_goals": goals_b,
        "available_days": candidate_pref.available_days or [],
        "available_slots": candidate_pref.available_slots or [],
        "preferred_group_size": candidate_pref.preferred_group_size,
        "learning_mode": candidate_pref.learning_mode,
        "collaboration_style": candidate_pref.collaboration_style,
        "compatibility_score": round(weighted_score, 1),
        "breakdown": {
            "subject_similarity": round(subj_sim * 100, 1),
            "goal_similarity": round(goal_sim * 100, 1),
            "availability_overlap": round(avail_sim * 100, 1),
            "skill_compatibility": round(skill_sim * 100, 1),
            "learning_preference": round(pref_sim * 100, 1),
        },
        "shared_subjects": shared_subjects,
        "shared_goals": shared_goals,
        "overlapping_days": overlapping_days,
        "overlapping_slots": overlapping_slots,
        "explanation": explanation,
        "connection_status": connection_status,
    }


def generate_recommendations(
    current_user: User,
    candidates: List[User],
    collab_requests: List[CollaborationRequest],
    limit: int = 20,
) -> List[Dict]:
    """Rank compatible study partners dynamically for current_user."""
    if not current_user.profile or not current_user.preference:
        return []

    excluded_ids: Set[int] = {current_user.id}
    connection_map: Dict[int, str] = {}

    for req in collab_requests:
        other_id = req.receiver_id if req.sender_id == current_user.id else req.sender_id
        if req.status in ("blocked", "rejected"):
            excluded_ids.add(other_id)
        elif req.status == "accepted":
            connection_map[other_id] = "accepted"
        elif req.status == "pending":
            connection_map[other_id] = (
                "pending_sent" if req.sender_id == current_user.id else "pending_received"
            )

    seen_ids: Set[int] = set()
    results: List[Dict] = []

    for candidate in candidates:
        if candidate.id in excluded_ids or candidate.id in seen_ids or not candidate.is_active:
            continue
        if not candidate.profile or not candidate.preference:
            continue
        seen_ids.add(candidate.id)

        match_data = calculate_match_for_pair(
            current_profile=current_user.profile,
            current_pref=current_user.preference,
            candidate_user=candidate,
            candidate_profile=candidate.profile,
            candidate_pref=candidate.preference,
            connection_status=connection_map.get(candidate.id),
        )
        results.append(match_data)

    results.sort(key=lambda x: x["compatibility_score"], reverse=True)
    return results[:limit]
