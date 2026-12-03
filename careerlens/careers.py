"""Career profiles (general, non-salary information).

`core` maps skill -> importance (1-5). Importance drives skill-gap priority:
    4-5 = High, 3 = Medium, 1-2 = Low.
`phases` assigns skills to roadmap phases 1-3 (foundations, core, advanced).
Projects are stored in projects_data.py and linked through career keys.
"""
from __future__ import annotations


def _core(spec: str) -> dict[str, int]:
    out = {}
    for item in spec.split(";"):
        item = item.strip()
        if item:
            name, imp = item.rsplit(":", 1)
            out[name.strip()] = int(imp)
    return out


def _list(spec: str) -> list[str]:
    return [s.strip() for s in spec.split(";") if s.strip()]


CAREERS: dict[str, dict] = {
    "AI Engineer": dict(
        key="ai_engineer",
        overview="AI Engineers build, fine-tune and deploy intelligent systems such as language models, vision "
                 "systems and recommendation features. The role mixes machine learning knowledge with solid "
                 "software engineering so that models actually reach users.",
        core=_core("Python:5;Machine Learning:5;Deep Learning:5;PyTorch:4;TensorFlow:3;Scikit-learn:4;NLP:4;Computer Vision:3;"
                   "LLMs:4;Generative AI:3;RAG:3;Hugging Face:3;Pandas:4;NumPy:4;Statistics:4;Linear Algebra:4;Git:4;"
                   "REST APIs:3;FastAPI:3;Docker:3;MLOps:3;SQL:3;Data Structures & Algorithms:3;Problem Solving:3;"
                   "Communication:2;Teamwork:2"),
        phases=dict(foundations=_list("Python;Linear Algebra;Statistics;NumPy;Git;Data Structures & Algorithms"),
                    core=_list("Pandas;Machine Learning;Scikit-learn;SQL;Deep Learning;PyTorch;TensorFlow"),
                    advanced=_list("NLP;Computer Vision;LLMs;Hugging Face;RAG;Generative AI;REST APIs;FastAPI;Docker;MLOps")),
        topics=_list("Supervised and unsupervised learning;Neural network training and regularisation;Transformers and language models;"
                     "Model evaluation and error analysis;Serving models through APIs;Responsible and ethical AI"),
        checklist=_list("Finish one end-to-end ML project and publish it on GitHub;Learn one deep learning framework well;"
                        "Deploy a model behind an API;Write a README with results for every project;Complete one recognised ML course;"
                        "Practise explaining model metrics in plain language;Prepare answers for ML fundamentals interview questions"),
        interview=_list("Machine Learning;Deep Learning;NLP;Python"),
        keywords=_list("model;training;inference;dataset;deployment;pipeline;neural;evaluation")),
    "Machine Learning Engineer": dict(
        key="ml_engineer",
        overview="Machine Learning Engineers turn experiments into reliable production systems: they prepare data, "
                 "train and validate models, automate pipelines and monitor performance over time.",
        core=_core("Python:5;Machine Learning:5;Scikit-learn:5;Pandas:5;NumPy:4;Statistics:5;Feature Engineering:4;Model Evaluation:4;"
                   "SQL:4;Deep Learning:3;XGBoost:3;MLOps:4;Docker:4;Git:4;Testing:3;Time Series:2;AWS:2;FastAPI:3;"
                   "Data Structures & Algorithms:3;Problem Solving:3;Communication:2"),
        phases=dict(foundations=_list("Python;Statistics;NumPy;Git;Data Structures & Algorithms"),
                    core=_list("Pandas;SQL;Machine Learning;Scikit-learn;Feature Engineering;Model Evaluation;XGBoost;Testing"),
                    advanced=_list("Deep Learning;Time Series;Docker;FastAPI;MLOps;AWS")),
        topics=_list("Data leakage and validation strategies;Feature pipelines;Hyperparameter tuning;Model monitoring and drift;"
                     "Experiment tracking;Packaging and deploying models"),
        checklist=_list("Build a pipeline with train/validation/test split and cross-validation;Track experiments with a simple log or MLflow;"
                        "Containerise one model with Docker;Write tests for data preprocessing code;Learn SQL joins and window functions;"
                        "Document model assumptions and limitations"),
        interview=_list("Machine Learning;Model Evaluation;Python;SQL"),
        keywords=_list("pipeline;features;validation;deployment;monitoring;production;metrics")),
    "Data Scientist": dict(
        key="data_scientist",
        overview="Data Scientists use statistics, programming and machine learning to answer business questions, "
                 "run experiments and communicate insights clearly to non-technical stakeholders.",
        core=_core("Python:5;Pandas:5;NumPy:4;Matplotlib:4;Statistics:5;Machine Learning:4;Scikit-learn:4;SQL:5;EDA:4;"
                   "Data Visualization:4;A/B Testing:3;Data Cleaning:4;Jupyter:2;Power BI:2;Tableau:2;Time Series:2;"
                   "Apache Spark:2;Communication:4;Problem Solving:3;Presentation Skills:2;Git:3"),
        phases=dict(foundations=_list("Python;Statistics;Excel;SQL;Git"),
                    core=_list("Pandas;NumPy;Data Cleaning;EDA;Matplotlib;Data Visualization;Machine Learning;Scikit-learn"),
                    advanced=_list("A/B Testing;Time Series;Power BI;Tableau;Apache Spark;Big Data")),
        topics=_list("Hypothesis testing and confidence intervals;Regression and classification;Experiment design;"
                     "Data storytelling;Dashboards;Causal thinking basics"),
        checklist=_list("Complete three analysis notebooks with clear conclusions;Learn SQL joins, grouping and window functions;"
                        "Publish a Kaggle or GitHub project with a written summary;Practise presenting findings in 5 minutes;"
                        "Learn one BI tool;Review statistics fundamentals"),
        interview=_list("Statistics;Machine Learning;SQL;Python"),
        keywords=_list("insights;analysis;experiment;hypothesis;stakeholders;visualization;model")),
    "Data Analyst": dict(
        key="data_analyst",
        overview="Data Analysts collect, clean and analyse data to help teams make decisions. They build reports and "
                 "dashboards and explain trends in plain language.",
        core=_core("Excel:5;SQL:5;Power BI:4;Tableau:3;Data Cleaning:4;Data Analysis:4;Data Visualization:4;Statistics:4;"
                   "Python:4;Pandas:4;EDA:3;ETL:2;Matplotlib:2;Communication:4;Attention to Detail:3;Presentation Skills:3;"
                   "Problem Solving:3;Critical Thinking:2"),
        phases=dict(foundations=_list("Excel;Statistics;SQL;Data Cleaning"),
                    core=_list("Data Analysis;Data Visualization;Power BI;Python;Pandas;EDA;Matplotlib"),
                    advanced=_list("Tableau;ETL;A/B Testing")),
        topics=_list("Spreadsheet modelling;Joins and aggregations;KPI design;Dashboard best practices;Data quality checks;Reporting"),
        checklist=_list("Build a dashboard from a public dataset;Write 20 SQL practice queries;Clean a messy dataset and document each step;"
                        "Present one insight to a non-technical friend;Learn Excel pivot tables and lookups;Add two dashboards to your portfolio"),
        interview=_list("SQL;Statistics;Excel;Data Visualization"),
        keywords=_list("dashboard;reporting;kpi;trends;insights;stakeholders;queries")),
    "Python Developer": dict(
        key="python_developer",
        overview="Python Developers write clean, tested Python code for web backends, automation and data tools. "
                 "Strong fundamentals and good engineering habits matter more than knowing every library.",
        core=_core("Python:5;OOP:4;Flask:3;Django:4;FastAPI:3;REST APIs:4;SQL:4;PostgreSQL:3;Git:4;Testing:4;Linux:3;"
                   "Data Structures & Algorithms:4;Docker:3;CI/CD:2;SQLite:2;ORM:2;Problem Solving:3;Teamwork:2;Communication:2"),
        phases=dict(foundations=_list("Python;OOP;Git;Linux;Data Structures & Algorithms"),
                    core=_list("SQL;SQLite;REST APIs;Flask;Testing;PostgreSQL;Django;ORM"),
                    advanced=_list("FastAPI;Docker;CI/CD")),
        topics=_list("Python data model and idioms;Virtual environments and packaging;Writing unit tests;Designing REST APIs;"
                     "Database access and migrations;Code review habits"),
        checklist=_list("Build two small apps with a database;Write unit tests with pytest;Use Git branches and pull requests;"
                        "Deploy one API publicly;Read other people's Python code;Learn type hints and linting"),
        interview=_list("Python;OOP;SQL;REST APIs"),
        keywords=_list("python;api;backend;database;testing;automation;framework")),
    "Software Engineer": dict(
        key="software_engineer",
        overview="Software Engineers design, build and maintain software systems in teams. Core strengths are "
                 "problem solving, data structures, clean design and collaboration.",
        core=_core("Data Structures & Algorithms:5;OOP:5;Java:3;Python:4;C++:3;SQL:4;Database Design:3;Git:5;Testing:4;"
                   "CI/CD:3;System Design:3;REST APIs:3;Linux:3;Agile:3;Docker:2;SDLC:2;Problem Solving:4;Teamwork:4;Communication:3"),
        phases=dict(foundations=_list("Python;Data Structures & Algorithms;OOP;Git;Linux"),
                    core=_list("Java;SQL;Database Design;Testing;REST APIs;Agile;SDLC"),
                    advanced=_list("System Design;CI/CD;Docker;C++")),
        topics=_list("Algorithmic problem solving;Software design principles;Version control workflows;Testing strategies;"
                     "Reading and reviewing code;Basics of scalable systems"),
        checklist=_list("Solve 100 algorithm problems across core topics;Build a multi-file project with tests;"
                        "Contribute to an open-source repository;Practise a system design walkthrough;Learn one build and CI tool;"
                        "Prepare STAR stories for behavioural interviews"),
        interview=_list("Data Structures & Algorithms;OOP;System Design;SQL"),
        keywords=_list("software;design;testing;code review;scalable;agile;algorithms")),
    "Backend Developer": dict(
        key="backend_developer",
        overview="Backend Developers build the servers, databases and APIs behind applications, focusing on "
                 "correctness, security and performance.",
        core=_core("REST APIs:5;Authentication:4;SQL:5;PostgreSQL:4;Database Design:4;Python:4;Node.js:3;Django:3;Flask:3;"
                   "Docker:4;Git:4;Testing:4;CI/CD:3;Linux:3;Redis:2;MongoDB:2;Microservices:2;AWS:2;System Design:2;"
                   "Problem Solving:3;Teamwork:2"),
        phases=dict(foundations=_list("Python;Git;Linux;SQL"),
                    core=_list("REST APIs;PostgreSQL;Database Design;Authentication;Flask;Django;Testing;Node.js"),
                    advanced=_list("Docker;CI/CD;Redis;MongoDB;Microservices;AWS;System Design")),
        topics=_list("HTTP and REST design;Relational modelling and indexing;Authentication and authorisation;"
                     "Caching;Logging and monitoring;Deploying services"),
        checklist=_list("Build an API with authentication and a relational database;Add automated tests and a CI workflow;"
                        "Containerise the service with Docker;Document endpoints clearly;Learn basic indexing and query optimisation;"
                        "Understand common web security risks"),
        interview=_list("REST APIs;SQL;Authentication;Docker"),
        keywords=_list("api;server;database;authentication;scalable;performance;latency")),
    "Web Developer": dict(
        key="web_developer",
        overview="Web Developers create websites and web apps people use in the browser, combining layout and design "
                 "sense with JavaScript logic and API integration.",
        core=_core("HTML:5;CSS:5;JavaScript:5;React:4;Responsive Design:4;Node.js:3;Express.js:3;REST APIs:4;Git:4;GitHub:3;"
                   "TypeScript:3;Next.js:2;Tailwind CSS:2;Bootstrap:2;MongoDB:2;Testing:2;Attention to Detail:3;Communication:3;"
                   "Creativity:2"),
        phases=dict(foundations=_list("HTML;CSS;JavaScript;Git;GitHub;Responsive Design"),
                    core=_list("React;REST APIs;Node.js;Express.js;Bootstrap;Tailwind CSS"),
                    advanced=_list("TypeScript;Next.js;MongoDB;Testing")),
        topics=_list("Semantic HTML and accessibility;Layout with Flexbox and Grid;Asynchronous JavaScript;Component design in React;"
                     "Calling APIs;Performance basics"),
        checklist=_list("Publish a responsive portfolio site;Build one full-stack project with login;Learn browser dev tools;"
                        "Check accessibility basics;Deploy to a free hosting service;Write a clear README with screenshots"),
        interview=_list("JavaScript;REST APIs;Python"),
        keywords=_list("responsive;frontend;components;browser;accessibility;performance;ui")),
    "Cybersecurity Analyst": dict(
        key="cybersecurity_analyst",
        overview="Cybersecurity Analysts protect systems by monitoring for threats, assessing vulnerabilities and responding "
                 "to incidents. The role needs networking knowledge, curiosity and careful, ethical practice.",
        core=_core("Networking:5;Security Fundamentals:5;Network Security:4;Linux:4;SIEM:4;Vulnerability Assessment:4;"
                   "Incident Response:4;Wireshark:3;Nmap:3;Penetration Testing:3;Kali Linux:2;Metasploit:2;Burp Suite:2;OWASP:3;"
                   "Cryptography:3;Firewalls:3;Python:3;Bash:2;Risk Assessment:3;Malware Analysis:2;Communication:3;Problem Solving:3"),
        phases=dict(foundations=_list("Networking;Linux;Security Fundamentals;Cryptography"),
                    core=_list("Network Security;Firewalls;Wireshark;Nmap;Vulnerability Assessment;SIEM;Python;Bash"),
                    advanced=_list("Incident Response;Penetration Testing;Kali Linux;Metasploit;Burp Suite;OWASP;Risk Assessment;Malware Analysis")),
        topics=_list("TCP/IP and common protocols;Threat models and attack chains;Log analysis;Hardening systems;"
                     "Incident handling process;Web application vulnerabilities"),
        checklist=_list("Build a home lab with virtual machines;Complete beginner capture-the-flag challenges;Analyse a packet capture and write up findings;"
                        "Learn how a SIEM ingests logs;Read the OWASP Top 10;Practise only on systems you own or have permission to test"),
        interview=_list("Networking;Security;Linux"),
        keywords=_list("threat;vulnerability;incident;monitoring;network;risk;detection")),
}

CAREER_NAMES = list(CAREERS)
EXPLORER_CAREERS = [c for c in CAREER_NAMES]  # all nine are shown in the explorer


def importance_priority(importance: int) -> str:
    return "High" if importance >= 4 else "Medium" if importance == 3 else "Low"


def get_career(name: str) -> dict:
    return CAREERS[name] if name in CAREERS else CAREERS["AI Engineer"]


def career_from_key(key: str) -> str | None:
    for name, c in CAREERS.items():
        if c["key"] == key:
            return name
    return None


def career_for_job_category(category: str) -> str:
    """Map a sample-job category (e.g. 'Artificial Intelligence Engineer') to a career name."""
    mapping = {"Artificial Intelligence Engineer": "AI Engineer"}
    if category in mapping:
        return mapping[category]
    return category if category in CAREERS else "AI Engineer"
