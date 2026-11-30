from abc import ABC, abstractmethod
from typing import Dict, List
from app.core.config import settings
from app.schemas.schemas import StudyPlanDay, StudyPlanOut, StudyPlanRequest


class StudyPlanProvider(ABC):
    """Modular provider interface so external/local LLM providers can be plugged in later."""

    provider_name: str = "base"

    @abstractmethod
    def generate_plan(self, request: StudyPlanRequest) -> StudyPlanOut:
        raise NotImplementedError


SUBJECT_CURRICULA: Dict[str, Dict[str, List[str]]] = {
    "python": {
        "Beginner": [
            "Variables, data types, and control flow",
            "Functions, scope, and modular code",
            "Lists, dictionaries, sets, and tuples",
            "File I/O, exceptions, and debugging",
            "Object-oriented programming basics",
            "Working with standard library & virtualenvs",
            "Mini CLI project & code review",
        ],
        "Intermediate": [
            "List/dict comprehensions & generators",
            "Decorators, closures, and context managers",
            "OOP design patterns & dataclasses",
            "Asyncio & concurrent execution",
            "REST APIs with FastAPI / httpx",
            "Unit testing with pytest & fixtures",
            "Capstone refactor, typing & benchmarking",
        ],
        "Advanced": [
            "Metaclasses, descriptors & typing protocols",
            "Memory management, GIL & profiling",
            "High-throughput async architectures",
            "C-extensions, Cython & vectorization",
            "Packaging, CI/CD & static analysis",
            "Distributed task queues & caching",
            "Production architecture review & load test",
        ],
    },
    "machine learning": {
        "Beginner": [
            "ML workflow, supervised vs unsupervised",
            "NumPy & Pandas data preprocessing",
            "Linear & logistic regression intuition",
            "Train/test split & evaluation metrics",
            "Decision trees & random forests",
            "K-means clustering & PCA basics",
            "End-to-end scikit-learn mini pipeline",
        ],
        "Intermediate": [
            "Feature engineering & cross-validation",
            "Gradient boosting (XGBoost / LightGBM)",
            "Regularization, bias-variance tradeoff",
            "Hyperparameter tuning & pipelines",
            "Imbalanced datasets & ROC/PR curves",
            "Model interpretability (SHAP / feature importance)",
            "Reproducible experiment tracking & review",
        ],
        "Advanced": [
            "Probabilistic models & Bayesian optimization",
            "Deep learning architectures & backprop",
            "Custom loss functions & optimization",
            "Feature stores & drift detection",
            "Model compression, ONNX & quantization",
            "Serving latency & batch vs online inference",
            "Full ML system design & peer critique",
        ],
    },
    "generative ai": {
        "Beginner": [
            "How LLMs & transformers work conceptually",
            "Prompt engineering & structured outputs",
            "Embeddings & semantic similarity search",
            "Retrieval-Augmented Generation (RAG) basics",
            "Chunking strategies & vector stores",
            "Evaluating LLM responses & hallucinations",
            "Build a local Q&A assistant prototype",
        ],
        "Intermediate": [
            "Attention mechanisms & tokenization deep dive",
            "Hybrid search & reranking pipelines",
            "Tool calling & multi-step agent loops",
            "Fine-tuning concepts (LoRA / PEFT)",
            "Guardrails, safety & prompt injection defense",
            "Automated evals & latency optimization",
            "Group build: collaborative RAG workflow",
        ],
        "Advanced": [
            "Transformer scaling laws & KV caching",
            "RLHF, DPO & preference alignment",
            "Multi-agent orchestration & memory",
            "Quantization (GGUF/AWQ) & local inference",
            "Custom eval harnesses & red-teaming",
            "Production observability & cost control",
            "Architecture defense & benchmark review",
        ],
    },
    "data science": {
        "Beginner": [
            "Exploratory data analysis (EDA) mindset",
            "Data cleaning & handling missing values",
            "Descriptive statistics & distributions",
            "Visual storytelling with charts",
            "Hypothesis testing & p-values",
            "Correlation vs causation & A/B basics",
            "Present an EDA notebook to peers",
        ],
        "Intermediate": [
            "Advanced Pandas aggregations & windowing",
            "Bayesian vs frequentist A/B testing",
            "Time-series decomposition & forecasting",
            "Dimensionality reduction & clustering",
            "SQL + Python analytical pipelines",
            "Communicating uncertainty to stakeholders",
            "Case study presentation & peer feedback",
        ],
        "Advanced": [
            "Causal inference & uplift modeling",
            "Large-scale data processing patterns",
            "Hierarchical & mixed-effects models",
            "Experimentation platforms & variance reduction",
            "Anomaly detection in streaming metrics",
            "Automated reporting & data quality SLAs",
            "Executive data brief & critique",
        ],
    },
    "web development": {
        "Beginner": [
            "Semantic HTML5 & accessible structure",
            "Modern CSS Flexbox & Grid layouts",
            "JavaScript ES6+ & DOM manipulation",
            "React components, props & state",
            "Fetching REST APIs & async state",
            "Routing & form validation",
            "Build & demo a responsive mini app",
        ],
        "Intermediate": [
            "TypeScript types, generics & strictness",
            "Custom React hooks & state architecture",
            "Tailwind design systems & component APIs",
            "Authentication flows (JWT & protected routes)",
            "Performance optimization & code splitting",
            "Integration testing & error boundaries",
            "Full-stack feature sprint & code review",
        ],
        "Advanced": [
            "Rendering strategies, caching & hydration",
            "State machines & optimistic UI updates",
            "Web security (XSS, CSRF, CSP) hardening",
            "Accessibility (WCAG AA) & keyboard flows",
            "Bundle analysis & Core Web Vitals",
            "Micro-frontends & monorepo tooling",
            "Production readiness audit with peers",
        ],
    },
    "java": {
        "Beginner": [
            "JVM basics, types & control structures",
            "Classes, objects, constructors & encapsulation",
            "Inheritance, interfaces & polymorphism",
            "Collections framework (List, Set, Map)",
            "Exception handling & file streams",
            "JUnit basics & debugging",
            "Build a console management system",
        ],
        "Intermediate": [
            "Generics, lambdas & Streams API",
            "Concurrency, threads & ExecutorService",
            "Design patterns (Factory, Strategy, Builder)",
            "Spring Boot REST controllers & DI",
            "JPA/Hibernate & relational mapping",
            "Unit & integration testing with Mockito",
            "Peer code review & refactoring sprint",
        ],
        "Advanced": [
            "JVM internals, GC tuning & memory profiling",
            "Lock-free concurrency & CompletableFuture",
            "Reactive programming & backpressure",
            "Distributed caching & resilient microservices",
            "Observability, tracing & heap dumps",
            "Modular architecture & clean boundaries",
            "System design walkthrough & benchmark",
        ],
    },
    "sql": {
        "Beginner": [
            "Relational tables, keys & SELECT queries",
            "WHERE filtering, sorting & aggregations",
            "GROUP BY, HAVING & summary reports",
            "INNER, LEFT & RIGHT JOIN mastery",
            "Subqueries & basic data modeling",
            "INSERT, UPDATE, DELETE & constraints",
            "Solve 10 real-world query challenges",
        ],
        "Intermediate": [
            "Window functions (ROW_NUMBER, RANK, LAG)",
            "Common Table Expressions (CTEs) & recursion",
            "Normalization (1NF-3NF) & schema design",
            "B-tree indexes & query selectivity",
            "Transactions, ACID & isolation levels",
            "Views, materialized views & procedures",
            "Peer query optimization workshop",
        ],
        "Advanced": [
            "Reading EXPLAIN ANALYZE execution plans",
            "Composite, partial & covering indexes",
            "Partitioning & time-series table design",
            "Locking, deadlocks & concurrency tuning",
            "Analytical star schemas & OLAP patterns",
            "Zero-downtime schema migrations",
            "Database performance audit challenge",
        ],
    },
}


class LocalRuleBasedStudyPlanProvider(StudyPlanProvider):
    """Deterministic, zero-external-API study plan generator."""

    provider_name = "local_rule_based"

    def generate_plan(self, request: StudyPlanRequest) -> StudyPlanOut:
        subject_key = request.subject.strip().lower()
        level = request.skill_level
        goal = request.learning_goal.strip()
        hours = request.daily_hours

        # Match subject curriculum or build a structured generic curriculum
        matched_curriculum = None
        for key, levels in SUBJECT_CURRICULA.items():
            if key in subject_key or subject_key in key:
                matched_curriculum = levels.get(level, levels["Intermediate"])
                break

        if not matched_curriculum:
            matched_curriculum = [
                f"Core foundations & terminology of {request.subject}",
                f"Key principles and mental models in {request.subject}",
                f"Hands-on guided exercises for {request.subject}",
                f"Intermediate patterns & problem solving in {request.subject}",
                f"Applied mini-project aligned with: {goal}",
                f"Testing, debugging & edge cases in {request.subject}",
                f"Synthesis, review & milestone presentation",
            ]

        day_titles = [
            "Foundations & Setup",
            "Core Mechanics",
            "Applied Patterns",
            "Deepening Practice",
            "Project Integration",
            "Testing & Refinement",
            "Review & Milestone Demo",
        ]

        practice_templates = [
            "Complete 3 guided exercises on '{topic}' and document key takeaways in a summary note ({hours}h).",
            "Solve 4 progressive practice problems focusing on '{topic}' without looking at solutions first.",
            "Build a small working code/concept prototype demonstrating '{topic}' toward '{goal}'.",
            "Analyze 2 real-world examples of '{topic}' and refactor one for clarity and edge cases.",
            "Implement a focused mini-deliverable applying '{topic}' directly to '{goal}'.",
            "Write verification checks/self-quiz questions covering '{topic}' and fix weak spots.",
            "Run a timed 45-minute mock assessment on '{topic}' and compile a cheat-sheet.",
        ]

        group_templates = [
            "Kickoff sync: share goals with your study group and align on '{topic}' definitions.",
            "Pair-explain '{topic}' in 10 minutes each using the Feynman technique.",
            "Live collaborative problem-solving session: compare two approaches to '{topic}'.",
            "Peer code/notes review: swap solutions and give constructive feedback.",
            "Group mini-hackathon: divide subtasks around '{goal}' and integrate.",
            "Mock Q&A / peer quiz: test each other on common pitfalls in '{topic}'.",
            "Demo day: present your 7-day progress on '{goal}' and plan next week.",
        ]

        days: List[StudyPlanDay] = []
        milestones: List[str] = []

        for idx in range(7):
            topic = matched_curriculum[idx]
            day_num = idx + 1
            milestone = f"Day {day_num}: Confidently apply {topic.lower()} toward '{goal}'."
            if day_num in (2, 4, 7):
                milestones.append(milestone)

            days.append(
                StudyPlanDay(
                    day=day_num,
                    title=f"Day {day_num}: {day_titles[idx]}",
                    topics=[
                        topic,
                        f"{request.subject} ({level}) — {day_titles[idx]}",
                    ],
                    practice_activity=practice_templates[idx].format(
                        topic=topic, goal=goal, hours=hours
                    ),
                    group_activity=group_templates[idx].format(
                        topic=topic, goal=goal
                    ),
                    milestone=milestone,
                    estimated_hours=hours,
                )
            )

        overview = (
            f"A 7-day {level.lower()}-level {request.subject} roadmap ({hours}h/day, "
            f"{round(hours * 7, 1)}h total) engineered to help you achieve '{goal}' "
            f"through structured solo practice and collaborative group sessions."
        )

        return StudyPlanOut(
            provider=self.provider_name,
            subject=request.subject,
            learning_goal=goal,
            skill_level=level,
            daily_hours=hours,
            overview=overview,
            milestones=milestones,
            days=days,
        )


def get_study_plan_provider() -> StudyPlanProvider:
    """Factory returning the configured study plan provider (local by default)."""
    if settings.STUDY_PLAN_PROVIDER == "local_rule_based":
        return LocalRuleBasedStudyPlanProvider()
    return LocalRuleBasedStudyPlanProvider()
