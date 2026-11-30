from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import GroupMembership, Notification, StudyGroup, User
from app.schemas.schemas import GroupMemberOut, StudyGroupCreate, StudyGroupOut, StudyGroupUpdate

router = APIRouter(prefix="/api/groups", tags=["Study Groups"])


def _serialize_group(group: StudyGroup, current_user_id: int) -> StudyGroupOut:
    members: List[GroupMemberOut] = []
    is_member = False
    for m in group.memberships:
        if m.user_id == current_user_id:
            is_member = True
        u = m.user
        prof = u.profile if u else None
        members.append(
            GroupMemberOut(
                user_id=m.user_id,
                full_name=u.full_name if u else "Student",
                email=u.email if u else "",
                college=prof.college if prof else "",
                skill_level=prof.skill_level if prof else "Intermediate",
                role=m.role,
                joined_at=m.joined_at,
            )
        )

    return StudyGroupOut(
        id=group.id,
        name=group.name,
        subject=group.subject,
        description=group.description,
        learning_goal=group.learning_goal,
        skill_level=group.skill_level,
        max_members=group.max_members,
        progress_percent=group.progress_percent,
        creator_id=group.creator_id,
        member_count=len(members),
        is_member=is_member,
        members=members,
        created_at=group.created_at,
    )


def _get_group_or_404(db: Session, group_id: int) -> StudyGroup:
    group = (
        db.query(StudyGroup)
        .options(
            joinedload(StudyGroup.memberships)
            .joinedload(GroupMembership.user)
            .joinedload(User.profile)
        )
        .filter(StudyGroup.id == group_id)
        .first()
    )
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study group not found.")
    return group


@router.get("", response_model=List[StudyGroupOut])
def list_groups(
    subject: Optional[str] = Query(None),
    mine_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    groups = (
        db.query(StudyGroup)
        .options(
            joinedload(StudyGroup.memberships)
            .joinedload(GroupMembership.user)
            .joinedload(User.profile)
        )
        .order_by(StudyGroup.created_at.desc())
        .all()
    )

    result = [_serialize_group(g, current_user.id) for g in groups]
    if subject:
        s_lower = subject.strip().lower()
        result = [g for g in result if s_lower in g.subject.lower()]
    if mine_only:
        result = [g for g in result if g.is_member]
    return result


@router.post("", response_model=StudyGroupOut, status_code=status.HTTP_201_CREATED)
def create_group(
    payload: StudyGroupCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    group = StudyGroup(
        name=payload.name.strip(),
        subject=payload.subject.strip(),
        description=payload.description.strip(),
        learning_goal=payload.learning_goal.strip(),
        skill_level=payload.skill_level.strip(),
        max_members=payload.max_members,
        progress_percent=payload.progress_percent,
        creator_id=current_user.id,
    )
    db.add(group)
    db.flush()

    membership = GroupMembership(group_id=group.id, user_id=current_user.id, role="owner")
    notif = Notification(
        user_id=current_user.id,
        title="Study Group Created",
        message=f"You created '{group.name}' for {group.subject}.",
        type="group",
    )
    db.add_all([membership, notif])
    db.commit()

    return _serialize_group(_get_group_or_404(db, group.id), current_user.id)


@router.get("/{group_id}", response_model=StudyGroupOut)
def get_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _serialize_group(_get_group_or_404(db, group_id), current_user.id)


@router.put("/{group_id}", response_model=StudyGroupOut)
def update_group(
    group_id: int,
    payload: StudyGroupUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    group = _get_group_or_404(db, group_id)
    is_member = any(m.user_id == current_user.id for m in group.memberships)
    if group.creator_id != current_user.id and not is_member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only group members can edit group details.")

    if payload.name is not None:
        group.name = payload.name.strip()
    if payload.subject is not None:
        group.subject = payload.subject.strip()
    if payload.description is not None:
        group.description = payload.description.strip()
    if payload.learning_goal is not None:
        group.learning_goal = payload.learning_goal.strip()
    if payload.skill_level is not None:
        group.skill_level = payload.skill_level.strip()
    if payload.max_members is not None:
        if payload.max_members < len(group.memberships):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Capacity cannot be less than current member count.",
            )
        group.max_members = payload.max_members
    if payload.progress_percent is not None:
        group.progress_percent = payload.progress_percent

    db.commit()
    return _serialize_group(_get_group_or_404(db, group.id), current_user.id)


@router.post("/{group_id}/join", response_model=StudyGroupOut)
def join_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    group = _get_group_or_404(db, group_id)
    if any(m.user_id == current_user.id for m in group.memberships):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are already a member of this group.")
    if len(group.memberships) >= group.max_members:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This study group is already full.")

    membership = GroupMembership(group_id=group.id, user_id=current_user.id, role="member")
    notif = Notification(
        user_id=current_user.id,
        title="Joined Study Group",
        message=f"You joined '{group.name}' ({group.subject}).",
        type="group",
    )
    db.add_all([membership, notif])
    db.commit()
    return _serialize_group(_get_group_or_404(db, group.id), current_user.id)


@router.post("/{group_id}/leave", response_model=StudyGroupOut)
def leave_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    group = _get_group_or_404(db, group_id)
    membership = next((m for m in group.memberships if m.user_id == current_user.id), None)
    if not membership:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are not a member of this group.")

    db.delete(membership)
    db.commit()
    return _serialize_group(_get_group_or_404(db, group.id), current_user.id)
