"""Project bank + recommendation engine.

Recommendation score (0-100) for each project:
    35%  career fit      - project is tagged for the target career
    25%  level fit       - 100% same level, 50% neighbouring level, 0% otherwise
    20%  learning value  - share of the project's skills the user is still missing
    20%  readiness       - share of the project's skills the user already has
The first two ensure relevance, the last two balance "stretch" and "doable".
"""
from __future__ import annotations

from .careers import CAREERS
from .config import LEVELS

_CK = {c["key"]: name for name, c in CAREERS.items()}


def _p(pid, title, level, careers, skills, tech, desc, outcomes):
    return dict(id=pid, title=title, difficulty=level, careers=[_CK[c] for c in careers.split()],
                skills=[s.strip() for s in skills.split(";")], technologies=[t.strip() for t in tech.split(";")],
                description=desc, outcomes=[o.strip() for o in outcomes.split(";")])


PROJECTS = [
    # ------------------------------------------------------------ beginner
    _p("b01", "Student Marks Analyzer", "Beginner", "data_analyst python_developer data_scientist",
       "Python;Pandas;Matplotlib;Data Cleaning", "Python;Pandas;Matplotlib;Jupyter",
       "Load a CSV of exam results, clean it, calculate class statistics and chart the distribution of marks.",
       "Read and clean CSV data;Compute descriptive statistics;Create clear charts"),
    _p("b02", "Titanic Survival Predictor", "Beginner", "ai_engineer ml_engineer data_scientist",
       "Python;Pandas;Scikit-learn;EDA;Machine Learning", "Python;Pandas;Scikit-learn",
       "Explore the classic Titanic dataset, engineer simple features and train a classifier with a train/test split.",
       "Complete an end-to-end ML workflow;Understand accuracy and overfitting;Practise EDA"),
    _p("b03", "Personal Expense Tracker (CLI)", "Beginner", "python_developer software_engineer backend_developer",
       "Python;OOP;SQLite;SQL", "Python;SQLite",
       "A command-line app that stores expenses in SQLite, supports categories and prints monthly summaries.",
       "Apply object-oriented design;Use SQL from Python;Structure a multi-file project"),
    _p("b04", "Sales Dashboard in Excel and Power BI", "Beginner", "data_analyst",
       "Excel;Power BI;Data Visualization;Data Analysis", "Excel;Power BI",
       "Build KPI cards, trend lines and filters from a public sales dataset and write three business insights.",
       "Design a readable dashboard;Use pivot tables and measures;Communicate insights"),
    _p("b05", "Responsive Personal Portfolio Website", "Beginner", "web_developer software_engineer",
       "HTML;CSS;JavaScript;Responsive Design;GitHub", "HTML;CSS;JavaScript;GitHub Pages",
       "Design and deploy a multi-section portfolio that looks good on phones and desktops.",
       "Build responsive layouts;Deploy a site;Use Git for version control"),
    _p("b06", "To-Do REST API with Flask", "Beginner", "backend_developer python_developer",
       "Python;Flask;REST APIs;SQLite", "Flask;SQLite;Postman",
       "Create CRUD endpoints for tasks, validate input and return correct HTTP status codes.",
       "Understand HTTP methods;Design clean endpoints;Persist data"),
    _p("b07", "Password Strength and Log Analyzer", "Beginner", "cybersecurity_analyst",
       "Python;Security Fundamentals;Cryptography", "Python;hashlib;regex",
       "Check password strength against common rules and parse a sample authentication log to flag repeated failures.",
       "Learn basic hashing ideas;Detect suspicious patterns;Write defensive scripts"),
    _p("b08", "Spam SMS Classifier", "Beginner", "ai_engineer ml_engineer data_scientist",
       "Python;NLP;Scikit-learn;Machine Learning", "Python;Scikit-learn;TF-IDF",
       "Turn text into TF-IDF features and train Naive Bayes or logistic regression to detect spam messages.",
       "Understand text vectorisation;Evaluate with precision and recall;Compare models"),
    _p("b09", "Handwritten Digit Recognizer (MNIST)", "Beginner", "ai_engineer ml_engineer",
       "Python;Deep Learning;Neural Networks;Keras", "Python;Keras;TensorFlow",
       "Train a small neural network on MNIST and visualise its mistakes.",
       "Build a first neural network;Understand epochs and loss;Visualise errors"),
    _p("b10", "Network Port Scanner", "Beginner", "cybersecurity_analyst",
       "Python;Networking;Nmap", "Python;sockets",
       "Write a simple multi-threaded port scanner for your own lab network and compare results with Nmap.",
       "Understand TCP basics;Use sockets;Practise ethical scanning on permitted systems"),
    _p("b11", "Library Management System", "Beginner", "software_engineer python_developer",
       "OOP;Python;SQL;Data Structures & Algorithms", "Python;SQLite",
       "Model books, members and loans with classes, add search and due-date rules, and cover it with unit tests.",
       "Apply OOP principles;Write unit tests;Model relational data"),
    _p("b12", "Content-Based Movie Recommender", "Beginner", "ai_engineer data_scientist",
       "Python;Pandas;Scikit-learn;Recommender Systems", "Python;Pandas;Scikit-learn",
       "Use TF-IDF and cosine similarity on movie descriptions to suggest similar titles.",
       "Understand cosine similarity;Build a simple recommender;Present results in an app"),
    _p("b13", "Weather App with a Public API", "Beginner", "web_developer software_engineer",
       "JavaScript;HTML;CSS;REST APIs", "JavaScript;Fetch API;CSS",
       "Fetch live weather data, handle loading and error states, and display a clean forecast.",
       "Call REST APIs from the browser;Handle async code;Handle errors in the UI"),
    # -------------------------------------------------------- intermediate
    _p("i01", "Customer Churn Prediction Pipeline", "Intermediate", "ml_engineer data_scientist ai_engineer",
       "Scikit-learn;Feature Engineering;Model Evaluation;XGBoost;Pandas", "Scikit-learn;XGBoost;Pandas",
       "Build a reproducible pipeline with preprocessing, cross-validation, hyperparameter tuning and a model comparison report.",
       "Avoid data leakage;Use cross-validation properly;Compare models fairly"),
    _p("i02", "Sentiment Analysis on Product Reviews", "Intermediate", "ai_engineer data_scientist ml_engineer",
       "NLP;Scikit-learn;Python;Machine Learning", "Python;Scikit-learn;NLTK or spaCy",
       "Clean review text, build features, train classifiers and analyse the most informative words.",
       "Apply text preprocessing;Interpret model features;Handle class imbalance"),
    _p("i03", "Blog Platform with Django and PostgreSQL", "Intermediate", "backend_developer python_developer web_developer",
       "Django;PostgreSQL;Authentication;REST APIs;SQL", "Django;PostgreSQL;HTML",
       "Users can register, log in, write posts and comment; add pagination and an admin dashboard.",
       "Model relational data;Implement authentication;Use an ORM"),
    _p("i04", "Full-Stack MERN Task Manager", "Intermediate", "web_developer software_engineer",
       "React;Node.js;Express.js;MongoDB;REST APIs", "React;Node.js;Express;MongoDB",
       "Build a task board with login, drag-and-drop columns and an API-backed database.",
       "Connect frontend and backend;Manage state;Secure routes"),
    _p("i05", "CNN Image Classifier with Transfer Learning", "Intermediate", "ai_engineer ml_engineer",
       "Deep Learning;PyTorch;Computer Vision;Neural Networks", "PyTorch;torchvision;Python",
       "Fine-tune a pretrained network on a small custom image dataset and analyse confusion matrices.",
       "Use transfer learning;Augment data;Diagnose overfitting"),
    _p("i06", "Interactive Analytics App with Streamlit", "Intermediate", "data_analyst data_scientist python_developer",
       "Streamlit;Plotly;Pandas;SQL", "Streamlit;Plotly;Pandas;SQLite",
       "Build a filterable analytics dashboard that reads from a database and exports reports.",
       "Create interactive visuals;Combine SQL and Pandas;Ship a data app"),
    _p("i07", "Web Vulnerability Lab (DVWA)", "Intermediate", "cybersecurity_analyst",
       "OWASP;Penetration Testing;Burp Suite;Kali Linux", "DVWA;Burp Suite;Kali Linux",
       "In an isolated lab you own, test a deliberately vulnerable web app and write a professional findings report.",
       "Understand OWASP Top 10 issues;Write a clear security report;Practise legal, ethical testing"),
    _p("i08", "SIEM Log Monitoring Lab", "Intermediate", "cybersecurity_analyst",
       "SIEM;Linux;Incident Response;Networking", "Splunk Free or ELK;Linux",
       "Ingest logs from lab machines, build alerts for failed logins and document an incident response playbook.",
       "Correlate log events;Create detection rules;Write a response playbook"),
    _p("i09", "ETL Pipeline into a Data Warehouse", "Intermediate", "data_analyst data_scientist backend_developer",
       "ETL;SQL;Python;Pandas;PostgreSQL", "Python;PostgreSQL;Pandas",
       "Extract data from CSV and an API, transform and validate it, and load a star schema for reporting.",
       "Design schemas;Automate data loads;Validate data quality"),
    _p("i10", "Dockerized FastAPI Service with Tests", "Intermediate", "backend_developer python_developer software_engineer ml_engineer",
       "FastAPI;Docker;Testing;CI/CD;Git", "FastAPI;Docker;pytest;GitHub Actions",
       "Create an API with automated tests, a Dockerfile and a CI workflow that runs on every push.",
       "Package a service;Automate checks;Write meaningful tests"),
    _p("i11", "Time Series Sales Forecasting", "Intermediate", "data_scientist data_analyst ml_engineer",
       "Time Series;Pandas;Statistics;Matplotlib", "Pandas;statsmodels;Matplotlib",
       "Decompose seasonality, build baseline and ARIMA-style forecasts and compare their errors.",
       "Handle time-based splits;Evaluate forecasts;Explain seasonality"),
    _p("i12", "A/B Test Analysis Report", "Intermediate", "data_analyst data_scientist",
       "A/B Testing;Statistics;Pandas;Data Visualization", "Python;SciPy;Pandas",
       "Analyse a simulated experiment, run a significance test and recommend a decision with confidence intervals.",
       "Apply hypothesis tests;Interpret p-values correctly;Write a decision memo"),
    # ------------------------------------------------------------ advanced
    _p("a01", "RAG Chatbot over Your Own Documents", "Advanced", "ai_engineer",
       "LLMs;RAG;Python;FastAPI;NLP", "Python;Sentence embeddings;FastAPI;Open-source LLM",
       "Chunk documents, retrieve relevant passages with embeddings and answer questions with cited sources, using local models where possible.",
       "Understand retrieval pipelines;Evaluate answer quality;Design an API around a model"),
    _p("a02", "End-to-End MLOps Pipeline", "Advanced", "ml_engineer ai_engineer",
       "MLOps;Docker;CI/CD;Scikit-learn;FastAPI", "Docker;MLflow;GitHub Actions;FastAPI",
       "Automate training, experiment tracking, packaging and deployment of a model with monitoring hooks.",
       "Automate the ML lifecycle;Track experiments;Deploy reproducibly"),
    _p("a03", "Scalable Recommendation System with Spark", "Advanced", "data_scientist ml_engineer",
       "Apache Spark;Recommender Systems;Big Data;Python", "PySpark;Python",
       "Train a collaborative-filtering recommender on a large public dataset and evaluate ranking quality.",
       "Work with distributed data;Evaluate recommenders;Optimise performance"),
    _p("a04", "Real-Time Object Detection App", "Advanced", "ai_engineer ml_engineer",
       "Computer Vision;PyTorch;OpenCV;Docker", "PyTorch;OpenCV;Docker",
       "Run a detection model on webcam or video input, measure latency and containerise the app.",
       "Optimise inference;Process video streams;Package for deployment"),
    _p("a05", "Microservices E-commerce Backend", "Advanced", "backend_developer software_engineer",
       "Microservices;Docker;PostgreSQL;Redis;REST APIs;Authentication", "Docker Compose;PostgreSQL;Redis;REST",
       "Split an e-commerce system into services with a gateway, caching and secure authentication.",
       "Design service boundaries;Use caching;Handle failures gracefully"),
    _p("a06", "Cloud-Deployed ML API on AWS", "Advanced", "ml_engineer ai_engineer backend_developer",
       "AWS;Docker;FastAPI;MLOps", "AWS;Docker;FastAPI",
       "Deploy a containerised model API to the cloud with logging, health checks and cost awareness.",
       "Deploy to the cloud;Monitor a service;Reason about costs"),
    _p("a07", "Penetration Testing Report Toolkit", "Advanced", "cybersecurity_analyst",
       "Penetration Testing;Python;Vulnerability Assessment;Metasploit", "Python;Nmap;Metasploit",
       "In a lab you own, automate reconnaissance output into structured reports with risk ratings and remediation advice.",
       "Automate repetitive security tasks;Rate risk consistently;Write actionable remediation"),
    _p("a08", "Malware Behaviour Classifier", "Advanced", "cybersecurity_analyst ml_engineer",
       "Malware Analysis;Machine Learning;Python;Scikit-learn", "Python;Scikit-learn",
       "Classify benign and malicious behaviour from a public labelled feature dataset and discuss false positives.",
       "Apply ML to security data;Handle imbalanced classes;Discuss ethics and risk"),
    _p("a09", "Predictive Analytics Capstone Platform", "Advanced", "data_scientist data_analyst",
       "Machine Learning;SQL;Streamlit;Statistics;Data Visualization", "Python;SQL;Streamlit;Plotly",
       "Combine data ingestion, modelling, dashboards and a written business case in a single deployable app.",
       "Deliver a complete data product;Explain model risk;Present to stakeholders"),
    _p("a10", "Distributed Task Queue", "Advanced", "software_engineer backend_developer python_developer",
       "System Design;Redis;Python;Microservices;Testing", "Python;Redis;Docker",
       "Implement workers, retries, scheduling and monitoring, and document the design trade-offs.",
       "Reason about concurrency;Design for failure;Write design docs"),
    _p("a11", "Fine-Tuned Transformer for Text Classification", "Advanced", "ai_engineer",
       "Hugging Face;PyTorch;NLP;Deep Learning", "Hugging Face;PyTorch",
       "Fine-tune a small transformer, compare it with a TF-IDF baseline and analyse errors.",
       "Fine-tune pretrained models;Benchmark against baselines;Analyse failures"),
    _p("a12", "Production-Style React and TypeScript App", "Advanced", "web_developer software_engineer",
       "React;TypeScript;Next.js;Testing", "React;TypeScript;Next.js;Jest",
       "Build a typed, tested, server-rendered app with authentication and a documented component library.",
       "Use static typing;Test UI components;Optimise performance"),
]

_PROJECT_INDEX = {p["id"]: p for p in PROJECTS}
_LEVEL_INDEX = {lv: i for i, lv in enumerate(LEVELS)}


def get_project(pid: str) -> dict | None:
    return _PROJECT_INDEX.get(pid)


def projects_for_career(career: str, difficulty: str | None = None) -> list[dict]:
    return [p for p in PROJECTS if career in p["careers"] and (difficulty is None or p["difficulty"] == difficulty)]


def recommend_projects(career: str, user_skills: set[str], missing_skills: set[str], level: str,
                       per_level: int = 3) -> dict[str, list[dict]]:
    """Return {difficulty: [project + score + reasons]} using the formula in the module docstring."""
    lvl = _LEVEL_INDEX.get(level, 0)
    out: dict[str, list[dict]] = {d: [] for d in LEVELS}
    for p in PROJECTS:
        needed = set(p["skills"])
        have = needed & user_skills
        gaps = needed & missing_skills
        career_fit = 1.0 if career in p["careers"] else 0.0
        diff = abs(_LEVEL_INDEX[p["difficulty"]] - lvl)
        level_fit = 1.0 if diff == 0 else 0.5 if diff == 1 else 0.0
        learning = len(gaps) / len(needed)
        ready = len(have) / len(needed)
        score = 100 * (0.35 * career_fit + 0.25 * level_fit + 0.20 * learning + 0.20 * ready)
        reasons = []
        if career_fit:
            reasons.append(f"Matches your target career ({career})")
        if gaps:
            reasons.append("Teaches missing skills: " + ", ".join(sorted(gaps)))
        if have:
            reasons.append("Builds on skills you have: " + ", ".join(sorted(have)))
        if diff == 0:
            reasons.append(f"Fits your {level.lower()} level")
        elif _LEVEL_INDEX[p["difficulty"]] > lvl:
            reasons.append("A stretch goal beyond your current level")
        item = dict(p, score=round(score, 1), reasons=reasons, have=sorted(have), gaps=sorted(gaps))
        out[p["difficulty"]].append(item)
    for d in out:
        ranked = sorted(out[d], key=lambda x: (-x["score"], x["id"]))
        on_career = [x for x in ranked if career in x["careers"]]
        # Only fall back to other careers' projects if none exist for this career at this level.
        out[d] = (on_career or ranked)[:per_level]
    return out
