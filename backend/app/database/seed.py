from datetime import datetime, timedelta, timezone
from app.core.security import hash_password
from app.database.session import SessionLocal, init_db
from app.models.models import (
    CollaborationRequest,
    GroupMembership,
    Notification,
    ProgressRecord,
    StudentPreference,
    StudentProfile,
    StudyGroup,
    StudySession,
    User,
)

DEMO_STUDENTS = [
    {
        "full_name": "Alex Morgan",
        "email": "alex.morgan@studysync.edu",
        "college": "Stanford University",
        "degree": "B.S. Computer Science",
        "academic_year": "Junior",
        "bio": "Passionate about Machine Learning, Python backends, and building collaborative AI study tools.",
        "skills": ["Python", "FastAPI", "PyTorch", "SQL"],
        "subjects": ["Python", "Machine Learning", "Generative AI"],
        "learning_goals": ["Build end-to-end ML models", "Master RAG architectures", "Prepare for AI internships"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Friday", "Saturday"],
        "available_slots": ["Evening", "Afternoon"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Priya Nair",
        "email": "priya.nair@studysync.edu",
        "college": "MIT",
        "degree": "B.S. Artificial Intelligence",
        "academic_year": "Junior",
        "bio": "Exploring Generative AI, transformer architectures, and applied ML pipelines.",
        "skills": ["Python", "Scikit-learn", "Transformers", "Pandas"],
        "subjects": ["Machine Learning", "Generative AI", "Python"],
        "learning_goals": ["Master RAG architectures", "Build end-to-end ML models", "Publish a research note"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Friday", "Sunday"],
        "available_slots": ["Evening", "Afternoon"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Lucas Vance",
        "email": "lucas.vance@studysync.edu",
        "college": "UC Berkeley",
        "degree": "B.A. Data Science",
        "academic_year": "Senior",
        "bio": "Data science enthusiast focused on statistical modeling, SQL optimization, and ML.",
        "skills": ["Python", "SQL", "Pandas", "Tableau"],
        "subjects": ["Data Science", "Machine Learning", "SQL"],
        "learning_goals": ["Build end-to-end ML models", "Master SQL window functions", "Ace data science interviews"],
        "skill_level": "Advanced",
        "available_days": ["Monday", "Tuesday", "Thursday", "Saturday"],
        "available_slots": ["Evening", "Night"],
        "preferred_group_size": 5,
        "learning_mode": "group",
        "collaboration_style": "discussion",
    },
    {
        "full_name": "Sofia Alvarez",
        "email": "sofia.alvarez@studysync.edu",
        "college": "Carnegie Mellon University",
        "degree": "B.S. Software Engineering",
        "academic_year": "Sophomore",
        "bio": "Full-stack React & Python developer looking for peers to build real-world web apps.",
        "skills": ["TypeScript", "React", "Python", "Tailwind CSS"],
        "subjects": ["Web Development", "Python", "SQL"],
        "learning_goals": ["Build full-stack SaaS apps", "Improve system design", "Prepare for AI internships"],
        "skill_level": "Intermediate",
        "available_days": ["Tuesday", "Wednesday", "Friday", "Saturday"],
        "available_slots": ["Afternoon", "Evening"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Ethan Brooks",
        "email": "ethan.brooks@studysync.edu",
        "college": "Georgia Tech",
        "degree": "B.S. Computer Science",
        "academic_year": "Senior",
        "bio": "Cloud architecture & distributed systems learner studying AWS concepts and Java microservices.",
        "skills": ["Java", "Spring Boot", "Docker", "SQL"],
        "subjects": ["AWS", "Java", "SQL"],
        "learning_goals": ["Earn Solutions Architect knowledge", "Build resilient Java APIs", "Master database indexing"],
        "skill_level": "Advanced",
        "available_days": ["Monday", "Thursday", "Saturday", "Sunday"],
        "available_slots": ["Morning", "Evening"],
        "preferred_group_size": 3,
        "learning_mode": "hybrid",
        "collaboration_style": "structured",
    },
    {
        "full_name": "Maya Lin",
        "email": "maya.lin@studysync.edu",
        "college": "University of Washington",
        "degree": "B.S. Informatics",
        "academic_year": "Junior",
        "bio": "Focused on Generative AI UX, prompt engineering, and React/TypeScript frontends.",
        "skills": ["React", "TypeScript", "Python", "Figma"],
        "subjects": ["Generative AI", "Web Development", "Python"],
        "learning_goals": ["Master RAG architectures", "Build full-stack SaaS apps", "Create AI product demos"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Friday"],
        "available_slots": ["Evening"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Noah Patel",
        "email": "noah.patel@studysync.edu",
        "college": "University of Texas at Austin",
        "degree": "B.S. Computer Science",
        "academic_year": "Freshman",
        "bio": "Starting out with Python and Web Development; excited to learn alongside friendly peers.",
        "skills": ["HTML", "CSS", "Python"],
        "subjects": ["Python", "Web Development"],
        "learning_goals": ["Learn Python fundamentals", "Build first portfolio website"],
        "skill_level": "Beginner",
        "available_days": ["Tuesday", "Thursday", "Saturday"],
        "available_slots": ["Afternoon", "Evening"],
        "preferred_group_size": 5,
        "learning_mode": "group",
        "collaboration_style": "discussion",
    },
    {
        "full_name": "Chloe Bennett",
        "email": "chloe.bennett@studysync.edu",
        "college": "Cornell University",
        "degree": "M.S. Data Science",
        "academic_year": "Graduate",
        "bio": "Graduate researcher diving deep into NLP, Generative AI evals, and Python tooling.",
        "skills": ["Python", "PyTorch", "SQL", "R"],
        "subjects": ["Generative AI", "Machine Learning", "Data Science"],
        "learning_goals": ["Master RAG architectures", "Design LLM evaluation harnesses", "Publish a research note"],
        "skill_level": "Advanced",
        "available_days": ["Monday", "Wednesday", "Saturday"],
        "available_slots": ["Evening", "Night"],
        "preferred_group_size": 3,
        "learning_mode": "group",
        "collaboration_style": "peer_review",
    },
    {
        "full_name": "Liam O'Connor",
        "email": "liam.oconnor@studysync.edu",
        "college": "University of Michigan",
        "degree": "B.S. Computer Engineering",
        "academic_year": "Junior",
        "bio": "Java and SQL backend developer exploring cloud fundamentals and system design.",
        "skills": ["Java", "SQL", "Git", "Linux"],
        "subjects": ["Java", "SQL", "AWS"],
        "learning_goals": ["Build resilient Java APIs", "Master SQL window functions", "Learn cloud networking"],
        "skill_level": "Intermediate",
        "available_days": ["Tuesday", "Thursday", "Sunday"],
        "available_slots": ["Morning", "Afternoon"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "structured",
    },
    {
        "full_name": "Zara Hassan",
        "email": "zara.hassan@studysync.edu",
        "college": "UCLA",
        "degree": "B.S. Statistics & Data Science",
        "academic_year": "Sophomore",
        "bio": "Love turning messy datasets into clear insights using Python, SQL, and visualization.",
        "skills": ["Python", "Pandas", "SQL", "Matplotlib"],
        "subjects": ["Data Science", "Python", "SQL"],
        "learning_goals": ["Ace data science interviews", "Master SQL window functions", "Build analytics dashboards"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Thursday"],
        "available_slots": ["Afternoon", "Evening"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "discussion",
    },
    {
        "full_name": "Daniel Kim",
        "email": "daniel.kim@studysync.edu",
        "college": "Caltech",
        "degree": "B.S. Computer Science",
        "academic_year": "Senior",
        "bio": "Competitive programmer and ML engineer interested in deep learning and algorithms.",
        "skills": ["Python", "C++", "PyTorch", "Java"],
        "subjects": ["Machine Learning", "Python", "Java"],
        "learning_goals": ["Build end-to-end ML models", "Optimize inference latency", "Prepare for AI internships"],
        "skill_level": "Advanced",
        "available_days": ["Monday", "Wednesday", "Friday", "Sunday"],
        "available_slots": ["Night", "Evening"],
        "preferred_group_size": 3,
        "learning_mode": "hybrid",
        "collaboration_style": "peer_review",
    },
    {
        "full_name": "Hannah Wright",
        "email": "hannah.wright@studysync.edu",
        "college": "NYU",
        "degree": "B.A. Computer Science",
        "academic_year": "Sophomore",
        "bio": "Building clean React interfaces and learning backend APIs with Python and SQL.",
        "skills": ["JavaScript", "React", "CSS", "Python"],
        "subjects": ["Web Development", "Python"],
        "learning_goals": ["Build full-stack SaaS apps", "Master TypeScript & React hooks"],
        "skill_level": "Beginner",
        "available_days": ["Tuesday", "Friday", "Saturday"],
        "available_slots": ["Afternoon", "Evening"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Arjun Mehta",
        "email": "arjun.mehta@studysync.edu",
        "college": "UIUC",
        "degree": "B.S. Computer Science",
        "academic_year": "Junior",
        "bio": "Interested in cloud architecture, Python automation, and scalable data pipelines.",
        "skills": ["Python", "AWS", "SQL", "Docker"],
        "subjects": ["AWS", "Python", "Data Science"],
        "learning_goals": ["Earn Solutions Architect knowledge", "Build ETL data pipelines", "Prepare for AI internships"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Saturday"],
        "available_slots": ["Evening", "Morning"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "structured",
    },
    {
        "full_name": "Elena Rostova",
        "email": "elena.rostova@studysync.edu",
        "college": "Columbia University",
        "degree": "M.S. Computer Science",
        "academic_year": "Graduate",
        "bio": "Focusing on Generative AI agents, RAG evaluation, and production Python systems.",
        "skills": ["Python", "FastAPI", "LangChain", "SQL"],
        "subjects": ["Generative AI", "Python", "Machine Learning"],
        "learning_goals": ["Master RAG architectures", "Design LLM evaluation harnesses", "Build multi-agent apps"],
        "skill_level": "Advanced",
        "available_days": ["Monday", "Wednesday", "Friday"],
        "available_slots": ["Evening"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Marcus Johnson",
        "email": "marcus.johnson@studysync.edu",
        "college": "Duke University",
        "degree": "B.S. Electrical & Computer Eng.",
        "academic_year": "Junior",
        "bio": "Java backend & cloud enthusiast preparing for software engineering roles.",
        "skills": ["Java", "Spring", "SQL", "REST APIs"],
        "subjects": ["Java", "SQL", "Web Development"],
        "learning_goals": ["Build resilient Java APIs", "Master database indexing", "Crack backend interviews"],
        "skill_level": "Intermediate",
        "available_days": ["Tuesday", "Thursday", "Saturday"],
        "available_slots": ["Evening", "Night"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "structured",
    },
    {
        "full_name": "Isabella Rossi",
        "email": "isabella.rossi@studysync.edu",
        "college": "University of Southern California",
        "degree": "B.S. Applied Data Science",
        "academic_year": "Sophomore",
        "bio": "Learning Machine Learning and Data Science through Kaggle competitions and study groups.",
        "skills": ["Python", "NumPy", "Pandas", "SQL"],
        "subjects": ["Data Science", "Machine Learning", "Python"],
        "learning_goals": ["Build end-to-end ML models", "Ace data science interviews"],
        "skill_level": "Beginner",
        "available_days": ["Monday", "Thursday", "Saturday"],
        "available_slots": ["Afternoon", "Evening"],
        "preferred_group_size": 5,
        "learning_mode": "group",
        "collaboration_style": "discussion",
    },
    {
        "full_name": "Owen Gallagher",
        "email": "owen.gallagher@studysync.edu",
        "college": "University of Wisconsin-Madison",
        "degree": "B.S. Computer Science",
        "academic_year": "Senior",
        "bio": "Cloud-native developer studying AWS architecture patterns and TypeScript full-stack.",
        "skills": ["TypeScript", "Node.js", "AWS", "SQL"],
        "subjects": ["AWS", "Web Development", "SQL"],
        "learning_goals": ["Earn Solutions Architect knowledge", "Build full-stack SaaS apps"],
        "skill_level": "Advanced",
        "available_days": ["Wednesday", "Friday", "Sunday"],
        "available_slots": ["Morning", "Evening"],
        "preferred_group_size": 3,
        "learning_mode": "hybrid",
        "collaboration_style": "peer_review",
    },
    {
        "full_name": "Nadia Kouri",
        "email": "nadia.kouri@studysync.edu",
        "college": "Boston University",
        "degree": "B.S. Computer Science",
        "academic_year": "Junior",
        "bio": "Passionate about ethical AI, Machine Learning interpretability, and Python.",
        "skills": ["Python", "Scikit-learn", "SHAP", "Jupyter"],
        "subjects": ["Machine Learning", "Data Science", "Python"],
        "learning_goals": ["Build end-to-end ML models", "Publish a research note", "Prepare for AI internships"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Friday"],
        "available_slots": ["Afternoon", "Evening"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "discussion",
    },
    {
        "full_name": "Ryan Cooper",
        "email": "ryan.cooper@studysync.edu",
        "college": "Purdue University",
        "degree": "B.S. Software Engineering",
        "academic_year": "Freshman",
        "bio": "First-year CS student learning Java OOP and SQL databases.",
        "skills": ["Java", "Git"],
        "subjects": ["Java", "SQL"],
        "learning_goals": ["Master OOP in Java", "Build console and web projects"],
        "skill_level": "Beginner",
        "available_days": ["Tuesday", "Thursday", "Sunday"],
        "available_slots": ["Evening"],
        "preferred_group_size": 5,
        "learning_mode": "group",
        "collaboration_style": "structured",
    },
    {
        "full_name": "Sana Takahashi",
        "email": "sana.takahashi@studysync.edu",
        "college": "UC San Diego",
        "degree": "B.S. Cognitive Science & ML",
        "academic_year": "Junior",
        "bio": "Exploring Generative AI, human-AI interaction, and modern frontend engineering.",
        "skills": ["Python", "React", "TypeScript", "PyTorch"],
        "subjects": ["Generative AI", "Web Development", "Machine Learning"],
        "learning_goals": ["Master RAG architectures", "Create AI product demos", "Prepare for AI internships"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Wednesday", "Saturday"],
        "available_slots": ["Evening", "Afternoon"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Victor Morales",
        "email": "victor.morales@studysync.edu",
        "college": "Arizona State University",
        "degree": "B.S. Data Analytics",
        "academic_year": "Senior",
        "bio": "SQL and Python analyst transitioning into Data Science and ML engineering.",
        "skills": ["SQL", "Python", "PowerBI", "Pandas"],
        "subjects": ["SQL", "Data Science", "Python"],
        "learning_goals": ["Master SQL window functions", "Ace data science interviews"],
        "skill_level": "Intermediate",
        "available_days": ["Tuesday", "Thursday", "Saturday"],
        "available_slots": ["Morning", "Afternoon"],
        "preferred_group_size": 4,
        "learning_mode": "individual",
        "collaboration_style": "peer_review",
    },
    {
        "full_name": "Grace Liu",
        "email": "grace.liu@studysync.edu",
        "college": "Johns Hopkins University",
        "degree": "B.S. Biomedical Data Science",
        "academic_year": "Junior",
        "bio": "Applying Machine Learning and Python to healthcare datasets.",
        "skills": ["Python", "Pandas", "Scikit-learn", "SQL"],
        "subjects": ["Machine Learning", "Data Science", "Python"],
        "learning_goals": ["Build end-to-end ML models", "Publish a research note"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Tuesday", "Friday"],
        "available_slots": ["Evening"],
        "preferred_group_size": 3,
        "learning_mode": "group",
        "collaboration_style": "discussion",
    },
    {
        "full_name": "Tyler Jenkins",
        "email": "tyler.jenkins@studysync.edu",
        "college": "Virginia Tech",
        "degree": "B.S. Computer Science",
        "academic_year": "Sophomore",
        "bio": "Web dev & cloud learner building full-stack TypeScript apps.",
        "skills": ["React", "TypeScript", "Tailwind CSS", "SQL"],
        "subjects": ["Web Development", "AWS", "SQL"],
        "learning_goals": ["Build full-stack SaaS apps", "Learn cloud networking"],
        "skill_level": "Intermediate",
        "available_days": ["Wednesday", "Friday", "Saturday"],
        "available_slots": ["Afternoon", "Night"],
        "preferred_group_size": 4,
        "learning_mode": "group",
        "collaboration_style": "project_based",
    },
    {
        "full_name": "Aisha Siddiqui",
        "email": "aisha.siddiqui@studysync.edu",
        "college": "University of Illinois Chicago",
        "degree": "M.S. Business Analytics",
        "academic_year": "Graduate",
        "bio": "Focused on SQL performance, Python analytics, and cloud data warehousing.",
        "skills": ["SQL", "Python", "Tableau", "AWS"],
        "subjects": ["SQL", "Data Science", "AWS"],
        "learning_goals": ["Master SQL window functions", "Build analytics dashboards", "Earn Solutions Architect knowledge"],
        "skill_level": "Intermediate",
        "available_days": ["Monday", "Thursday", "Sunday"],
        "available_slots": ["Evening", "Morning"],
        "preferred_group_size": 4,
        "learning_mode": "hybrid",
        "collaboration_style": "structured",
    },
    {
        "full_name": "Benjamin Foster",
        "email": "benjamin.foster@studysync.edu",
        "college": "Penn State University",
        "degree": "B.S. Computer Science",
        "academic_year": "Senior",
        "bio": "Java microservices and Python scripting enthusiast.",
        "skills": ["Java", "Python", "Docker", "SQL"],
        "subjects": ["Java", "Python", "AWS"],
        "learning_goals": ["Build resilient Java APIs", "Crack backend interviews"],
        "skill_level": "Advanced",
        "available_days": ["Tuesday", "Wednesday", "Sunday"],
        "available_slots": ["Evening", "Night"],
        "preferred_group_size": 3,
        "learning_mode": "group",
        "collaboration_style": "peer_review",
    },
]


def seed_database(force: bool = False) -> None:
    init_db()
    db = SessionLocal()
    try:
        existing_count = db.query(User).count()
        if existing_count > 0 and not force:
            print(f"Database already contains {existing_count} users. Skipping seed.")
            return

        if force and existing_count > 0:
            db.query(Notification).delete()
            db.query(CollaborationRequest).delete()
            db.query(ProgressRecord).delete()
            db.query(StudySession).delete()
            db.query(GroupMembership).delete()
            db.query(StudyGroup).delete()
            db.query(StudentPreference).delete()
            db.query(StudentProfile).delete()
            db.query(User).delete()
            db.commit()

        default_hash = hash_password("StudySync123!")
        users: list[User] = []

        for idx, data in enumerate(DEMO_STUDENTS):
            user = User(
                email=data["email"],
                hashed_password=default_hash,
                full_name=data["full_name"],
                is_active=True,
            )
            db.add(user)
            db.flush()

            profile = StudentProfile(
                user_id=user.id,
                college=data["college"],
                degree=data["degree"],
                academic_year=data["academic_year"],
                bio=data["bio"],
                avatar_url=f"https://api.dicebear.com/9.x/initials/svg?seed={data['full_name'].replace(' ', '%20')}",
                skills=data["skills"],
                subjects=data["subjects"],
                learning_goals=data["learning_goals"],
                skill_level=data["skill_level"],
            )
            pref = StudentPreference(
                user_id=user.id,
                subjects=data["subjects"],
                learning_goals=data["learning_goals"],
                skill_level=data["skill_level"],
                available_days=data["available_days"],
                available_slots=data["available_slots"],
                preferred_group_size=data["preferred_group_size"],
                learning_mode=data["learning_mode"],
                collaboration_style=data["collaboration_style"],
            )
            db.add_all([profile, pref])
            users.append(user)

        db.flush()

        # Create realistic study groups
        groups_data = [
            {
                "name": "Applied Generative AI & RAG Builders",
                "subject": "Generative AI",
                "description": "Weekly hands-on squad building local RAG pipelines, prompt evals, and AI agents.",
                "learning_goal": "Master RAG architectures and ship a working AI prototype",
                "skill_level": "Intermediate",
                "max_members": 6,
                "progress_percent": 68.0,
                "creator": users[0],
                "members": [users[1], users[5], users[7], users[13]],
            },
            {
                "name": "Machine Learning Foundations & Kaggle",
                "subject": "Machine Learning",
                "description": "Collaborative group practicing feature engineering, XGBoost, and model evaluation.",
                "learning_goal": "Build 3 end-to-end ML models with reproducible pipelines",
                "skill_level": "Intermediate",
                "max_members": 5,
                "progress_percent": 52.0,
                "creator": users[1],
                "members": [users[0], users[2], users[17], users[21]],
            },
            {
                "name": "Full-Stack TypeScript & Python Guild",
                "subject": "Web Development",
                "description": "Peer code reviews and sprint sessions for React, TypeScript, and FastAPI.",
                "learning_goal": "Launch a complete SaaS portfolio project",
                "skill_level": "Intermediate",
                "max_members": 5,
                "progress_percent": 75.0,
                "creator": users[3],
                "members": [users[0], users[5], users[11], users[22]],
            },
            {
                "name": "SQL Mastery & Data Analytics Lab",
                "subject": "SQL",
                "description": "Deep dives into window functions, query optimization, and analytics case studies.",
                "learning_goal": "Solve 50 advanced SQL interview challenges",
                "skill_level": "Intermediate",
                "max_members": 6,
                "progress_percent": 40.0,
                "creator": users[9],
                "members": [users[2], users[14], users[20], users[23]],
            },
            {
                "name": "Cloud Architecture & Java Systems",
                "subject": "AWS",
                "description": "Studying cloud design patterns, distributed caching, and resilient Java services.",
                "learning_goal": "Design fault-tolerant multi-tier architectures",
                "skill_level": "Advanced",
                "max_members": 4,
                "progress_percent": 60.0,
                "creator": users[4],
                "members": [users[8], users[16], users[24]],
            },
        ]

        created_groups: list[StudyGroup] = []
        for g in groups_data:
            group = StudyGroup(
                name=g["name"],
                subject=g["subject"],
                description=g["description"],
                learning_goal=g["learning_goal"],
                skill_level=g["skill_level"],
                max_members=g["max_members"],
                progress_percent=g["progress_percent"],
                creator_id=g["creator"].id,
            )
            db.add(group)
            db.flush()
            db.add(GroupMembership(group_id=group.id, user_id=g["creator"].id, role="owner"))
            for m_user in g["members"]:
                db.add(GroupMembership(group_id=group.id, user_id=m_user.id, role="member"))
            created_groups.append(group)

        # Create upcoming & completed study sessions for Alex Morgan (users[0]) and others
        now = datetime.now(timezone.utc)
        today = now.date()
        sessions_data = [
            (users[0], created_groups[0].id, "RAG Chunking & Embeddings Workshop", "Generative AI", "Compare semantic chunking vs fixed-size splitting.", (today + timedelta(days=1)).isoformat(), "18:00", "19:30", 1.5, "scheduled"),
            (users[0], created_groups[1].id, "Cross-Validation & Feature Engineering", "Machine Learning", "Review Kaggle baseline notebook and tune hyperparameters.", (today + timedelta(days=2)).isoformat(), "17:00", "18:30", 1.5, "scheduled"),
            (users[0], created_groups[2].id, "FastAPI & React Auth Integration", "Web Development", "Walk through JWT auth and protected routes.", (today + timedelta(days=4)).isoformat(), "19:00", "20:30", 1.5, "scheduled"),
            (users[0], None, "Python Asyncio Deep Dive", "Python", "Solo practice on async generators and task groups.", (today + timedelta(days=5)).isoformat(), "15:00", "16:30", 1.5, "scheduled"),
            (users[0], created_groups[0].id, "Transformer Attention Walkthrough", "Generative AI", "Completed group discussion on self-attention.", (today - timedelta(days=2)).isoformat(), "18:00", "20:00", 2.0, "completed"),
        ]
        for u, gid, title, subj, desc, sdate, st, et, dur, st_status in sessions_data:
            db.add(
                StudySession(
                    user_id=u.id,
                    group_id=gid,
                    title=title,
                    subject=subj,
                    description=desc,
                    session_date=sdate,
                    start_time=st,
                    end_time=et,
                    duration_hours=dur,
                    status=st_status,
                )
            )

        # Create 7-day progress records for Alex Morgan so charts look rich & realistic
        progress_entries = [
            (users[0], "Python", 2.5, 2, 1, "Completed decorators & async exercises", now - timedelta(days=6)),
            (users[0], "Machine Learning", 3.0, 2, 1, "Built Scikit-learn classification pipeline", now - timedelta(days=5)),
            (users[0], "Generative AI", 2.0, 1, 0, "Implemented local TF-IDF + embedding search", now - timedelta(days=4)),
            (users[0], "Python", 1.5, 1, 1, "Wrote pytest unit tests for backend API", now - timedelta(days=3)),
            (users[0], "Generative AI", 3.5, 2, 1, "RAG prompt evaluation & chunk tuning", now - timedelta(days=2)),
            (users[0], "Machine Learning", 2.0, 1, 0, "Feature importance & SHAP analysis", now - timedelta(days=1)),
            (users[0], "Web Development", 1.5, 1, 1, "Built TypeScript dashboard components", now),
        ]
        for u, subj, hrs, sess, goals, notes, rec_at in progress_entries:
            db.add(
                ProgressRecord(
                    user_id=u.id,
                    subject=subj,
                    hours_logged=hrs,
                    sessions_completed=sess,
                    goals_completed=goals,
                    notes=notes,
                    recorded_at=rec_at,
                )
            )

        # Collaboration requests for Alex Morgan
        db.add_all([
            CollaborationRequest(
                sender_id=users[5].id,  # Maya Lin -> Alex
                receiver_id=users[0].id,
                message="Hey Alex! Saw we both focus on Generative AI and Python. Want to pair up for Friday's RAG sprint?",
                status="pending",
                compatibility_score=84.5,
            ),
            CollaborationRequest(
                sender_id=users[17].id,  # Nadia Kouri -> Alex
                receiver_id=users[0].id,
                message="Hi Alex, would love to collaborate on ML interpretability and study together!",
                status="pending",
                compatibility_score=79.2,
            ),
            CollaborationRequest(
                sender_id=users[0].id,  # Alex -> Priya (accepted)
                receiver_id=users[1].id,
                message="Hi Priya! Let's team up on the ML & Generative AI study track.",
                status="accepted",
                compatibility_score=91.8,
            ),
        ])

        # Notifications for Alex Morgan
        db.add_all([
            Notification(
                user_id=users[0].id,
                title="New Study Partner Request",
                message="Maya Lin sent you a collaboration request for Generative AI & Python.",
                type="collaboration",
            ),
            Notification(
                user_id=users[0].id,
                title="Request Accepted",
                message="Priya Nair accepted your study partner request!",
                type="collaboration",
            ),
            Notification(
                user_id=users[0].id,
                title="Upcoming Group Session",
                message="RAG Chunking & Embeddings Workshop is scheduled for tomorrow at 18:00.",
                type="session",
            ),
            Notification(
                user_id=users[0].id,
                title="Weekly Milestone Reached",
                message="You logged 16.0 study hours across 4 subjects this week!",
                type="progress",
            ),
        ])

        db.commit()
        print(f"Successfully seeded {len(users)} students, {len(created_groups)} study groups, sessions, progress records, and requests.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database(force=True)
