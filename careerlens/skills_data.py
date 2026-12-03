"""Skill taxonomy used by the whole project.

Each skill has:
  * a canonical name (what we display and compare),
  * a category,
  * an estimated number of study hours for a beginner to become job-ready
    at an entry level (a rough planning figure, not a guarantee),
  * aliases that may appear in resumes and job posts.

Alias rules
  * "python" style aliases are matched case-insensitively.
  * An alias starting with "=" is matched case-sensitively (e.g. "=AI", "=React")
    to avoid false positives on ordinary English words.
  * The canonical name is added as an alias automatically unless auto=False.
"""
from __future__ import annotations

PROG = "Programming Languages"
AIML = "AI & Machine Learning"
DATA = "Data & Analytics"
WEB = "Web Development"
BACK = "Backend & Databases"
CLOUD = "Cloud & DevOps"
SEC = "Cybersecurity"
SE = "Software Engineering"
SOFT = "Soft Skills"

CATEGORY_ORDER = [PROG, AIML, DATA, WEB, BACK, CLOUD, SEC, SE, SOFT]
TECHNICAL_CATEGORIES = [c for c in CATEGORY_ORDER if c != SOFT]

# (name, category, hours, "alias|alias", auto_add_name)
_ROWS = [
    # ---- programming languages
    ("Python", PROG, 80, "python3|=Python", True),
    ("Java", PROG, 100, "core java", True),
    ("JavaScript", PROG, 80, "js|ecmascript|es6", True),
    ("TypeScript", PROG, 30, "", True),
    ("C++", PROG, 100, "cpp|c/c++", True),
    ("C#", PROG, 90, "csharp|c sharp", True),
    ("C", PROG, 80, "c programming|c language|c/c++", False),
    ("R", PROG, 50, "r programming|r language|rstudio", False),
    ("Go", PROG, 60, "golang|go programming|go language", False),
    ("Rust", PROG, 100, "", True),
    ("PHP", PROG, 60, "laravel", True),
    ("MATLAB", PROG, 30, "", True),
    ("Bash", PROG, 20, "shell scripting|shell script|bash scripting|powershell", True),
    # ---- AI & ML
    ("Artificial Intelligence", AIML, 30, "=AI|ai engineering", True),
    ("Machine Learning", AIML, 60, "=ML|ml models|supervised learning|unsupervised learning", True),
    ("Deep Learning", AIML, 50, "", True),
    ("Neural Networks", AIML, 25, "neural network|cnn|rnn|lstm|ann", True),
    ("NLP", AIML, 40, "natural language processing|text mining|text classification", True),
    ("Computer Vision", AIML, 40, "image processing|image classification|object detection", True),
    ("Scikit-learn", AIML, 30, "sklearn|scikit learn", True),
    ("TensorFlow", AIML, 35, "tf.keras", True),
    ("PyTorch", AIML, 40, "torch", True),
    ("Keras", AIML, 15, "", True),
    ("OpenCV", AIML, 20, "opencv-python|cv2", True),
    ("Hugging Face", AIML, 25, "huggingface|transformers|bert", True),
    ("LLMs", AIML, 30, "llm|large language models|large language model|gpt|chatgpt|openai", True),
    ("Generative AI", AIML, 20, "genai|gen ai|generative models|diffusion models", True),
    ("Prompt Engineering", AIML, 10, "prompt design|prompting", True),
    ("RAG", AIML, 20, "=RAG|retrieval augmented generation|retrieval-augmented generation|vector database|vector databases|langchain", False),
    ("Reinforcement Learning", AIML, 40, "", True),
    ("Feature Engineering", AIML, 20, "feature selection|feature extraction", True),
    ("Model Evaluation", AIML, 15, "cross-validation|cross validation|hyperparameter tuning|model validation|confusion matrix|precision and recall", True),
    ("MLOps", AIML, 35, "model deployment|model serving|mlflow|model monitoring", True),
    ("XGBoost", AIML, 15, "lightgbm|gradient boosting|random forest|random forests", True),
    ("Time Series", AIML, 25, "forecasting|time-series|arima", True),
    ("Recommender Systems", AIML, 25, "recommendation system|recommendation systems|recommendation engine|recommender system|collaborative filtering", True),
    ("Linear Algebra", AIML, 30, "matrices|matrix operations|eigenvalues", True),
    # ---- data & analytics
    ("Pandas", DATA, 25, "", True),
    ("NumPy", DATA, 15, "numpy arrays", True),
    ("Matplotlib", DATA, 10, "", True),
    ("Seaborn", DATA, 8, "", True),
    ("Plotly", DATA, 8, "", True),
    ("Data Visualization", DATA, 20, "data visualisation|dashboards|dashboard|data storytelling", True),
    ("Excel", DATA, 25, "microsoft excel|ms excel|advanced excel|pivot tables|vlookup", True),
    ("Power BI", DATA, 30, "powerbi|dax", True),
    ("Tableau", DATA, 30, "", True),
    ("Statistics", DATA, 50, "statistical analysis|hypothesis testing|probability|regression analysis|descriptive statistics", True),
    ("Data Cleaning", DATA, 20, "data wrangling|data preprocessing|data preparation|data pre-processing|data munging", True),
    ("EDA", DATA, 15, "exploratory data analysis|=EDA", False),
    ("A/B Testing", DATA, 12, "ab testing|split testing|experiment design", True),
    ("ETL", DATA, 25, "data pipelines|data pipeline|=ETL|data warehousing|data warehouse", False),
    ("Big Data", DATA, 30, "hadoop|big data analytics", True),
    ("Apache Spark", DATA, 35, "spark|pyspark", True),
    ("Data Analysis", DATA, 20, "data analytics|analyzing data|analysing data", True),
    ("Jupyter", DATA, 5, "jupyter notebook|jupyter notebooks|google colab|colab", True),
    ("Streamlit", DATA, 10, "", True),
    # ---- web
    ("HTML", WEB, 20, "html5", True),
    ("CSS", WEB, 25, "css3|scss|sass", True),
    ("React", WEB, 50, "=React|reactjs|react.js|react js", False),
    ("Next.js", WEB, 25, "nextjs|next js", True),
    ("Node.js", WEB, 40, "nodejs|node js", True),
    ("Express.js", WEB, 15, "express.js|expressjs|express js", False),
    ("Angular", WEB, 40, "angularjs", True),
    ("Vue", WEB, 35, "vue.js|vuejs", True),
    ("Tailwind CSS", WEB, 10, "tailwind", True),
    ("Bootstrap", WEB, 10, "", True),
    ("Responsive Design", WEB, 10, "responsive web design|mobile-first|mobile first", True),
    # ---- backend & databases
    ("SQL", BACK, 40, "t-sql|pl/sql|sql server|structured query language", True),
    ("MySQL", BACK, 15, "mariadb", True),
    ("PostgreSQL", BACK, 20, "postgres", True),
    ("SQLite", BACK, 8, "", True),
    ("MongoDB", BACK, 20, "mongo", True),
    ("Redis", BACK, 15, "", True),
    ("NoSQL", BACK, 15, "firebase|dynamodb|cassandra", True),
    ("Django", BACK, 40, "django rest framework|drf", True),
    ("Flask", BACK, 25, "", True),
    ("FastAPI", BACK, 25, "fast api", True),
    ("Spring Boot", BACK, 50, "spring framework|hibernate", True),
    ("REST APIs", BACK, 25, "rest api|restful|restful api|restful apis|api development|api design|web services|rest", False),
    ("GraphQL", BACK, 20, "", True),
    ("Microservices", BACK, 30, "microservice|microservice architecture", True),
    ("Authentication", BACK, 15, "oauth|jwt|authorization|session management", True),
    ("Database Design", BACK, 20, "normalization|data modeling|data modelling|er diagrams|schema design", True),
    ("ORM", BACK, 15, "=ORM|sqlalchemy|object relational mapping", False),
    # ---- cloud & devops
    ("Docker", CLOUD, 20, "dockerfile|docker compose|containerization|containers", True),
    ("Kubernetes", CLOUD, 35, "k8s", True),
    ("AWS", CLOUD, 40, "amazon web services|ec2|s3 bucket", True),
    ("Azure", CLOUD, 40, "microsoft azure", True),
    ("GCP", CLOUD, 40, "google cloud|google cloud platform|=GCP", True),
    ("CI/CD", CLOUD, 20, "ci cd|continuous integration|continuous delivery|continuous deployment|github actions|jenkins|gitlab ci", True),
    ("Terraform", CLOUD, 25, "infrastructure as code", True),
    ("Cloud Computing", CLOUD, 20, "cloud services|cloud platforms|cloud infrastructure", True),
    # ---- cybersecurity
    ("Security Fundamentals", SEC, 25, "information security|cybersecurity|cyber security|infosec|cia triad|security best practices", False),
    ("Networking", SEC, 30, "tcp/ip|computer networks|computer networking|network protocols|dns|dhcp|subnetting|osi model", True),
    ("Network Security", SEC, 30, "network defense|secure networks", True),
    ("Penetration Testing", SEC, 50, "pentesting|pen testing|ethical hacking|red team|red teaming|pentest", True),
    ("Vulnerability Assessment", SEC, 25, "vulnerability scanning|vulnerability management|nessus|openvas", True),
    ("SIEM", SEC, 30, "splunk|qradar|security monitoring|elk stack", True),
    ("Wireshark", SEC, 10, "packet analysis|packet capture", True),
    ("Nmap", SEC, 8, "port scanning", True),
    ("Metasploit", SEC, 15, "", True),
    ("Burp Suite", SEC, 15, "burpsuite", True),
    ("Cryptography", SEC, 25, "encryption|public key|pki|hashing", True),
    ("Incident Response", SEC, 30, "incident handling|digital forensics|forensics|threat hunting", True),
    ("OWASP", SEC, 15, "owasp top 10|web application security|sql injection|xss", True),
    ("Firewalls", SEC, 15, "firewall|iptables|intrusion detection|ids/ips", True),
    ("Malware Analysis", SEC, 40, "reverse engineering|malware", True),
    ("Risk Assessment", SEC, 20, "risk management|threat modeling|threat modelling|compliance|iso 27001|nist", True),
    ("Kali Linux", SEC, 10, "kali", True),
    # ---- software engineering
    ("Git", SE, 15, "version control|git flow|gitlab", True),
    ("GitHub", SE, 5, "", True),
    ("Linux", SE, 30, "ubuntu|unix|command line|terminal commands", True),
    ("OOP", SE, 30, "object-oriented programming|object oriented programming|object oriented|object-oriented", True),
    ("Data Structures & Algorithms", SE, 80, "data structures|algorithms|dsa|data structures and algorithms|leetcode|competitive programming", True),
    ("Testing", SE, 20, "unit testing|pytest|unittest|test-driven development|tdd|junit|integration testing|test automation", True),
    ("Agile", SE, 10, "scrum|kanban|sprint planning", True),
    ("System Design", SE, 40, "software architecture|scalable systems|design patterns", True),
    ("SDLC", SE, 8, "software development life cycle|software development lifecycle|software engineering", True),
    ("Jira", SE, 5, "", True),
    # ---- soft skills
    ("Communication", SOFT, 10, "communication skills|verbal communication|written communication|interpersonal skills|interpersonal", True),
    ("Teamwork", SOFT, 10, "collaboration|team player|collaborative|cross-functional|cross functional|worked in a team", True),
    ("Leadership", SOFT, 12, "team lead|team leadership|led a team|led the team|team leader|president of|mentoring", True),
    ("Problem Solving", SOFT, 10, "problem-solving|analytical thinking|analytical skills|troubleshooting", True),
    ("Critical Thinking", SOFT, 10, "", True),
    ("Time Management", SOFT, 8, "prioritization|meeting deadlines|organizational skills", True),
    ("Adaptability", SOFT, 8, "fast learner|quick learner|adaptable|self-motivated|self motivated|eager to learn", True),
    ("Creativity", SOFT, 8, "creative thinking|innovation", True),
    ("Presentation Skills", SOFT, 8, "public speaking|presenting|presentations|presentation", True),
    ("Attention to Detail", SOFT, 5, "detail-oriented|detail oriented", True),
    ("Project Management", SOFT, 15, "project planning|stakeholder management|stakeholders", True),
]

# name -> info -----------------------------------------------------------
SKILLS: dict[str, dict] = {}
for _name, _cat, _hours, _aliases, _auto in _ROWS:
    _alias_list = [a for a in _aliases.split("|") if a]
    if _auto:
        _alias_list.append(_name.lower())
    SKILLS[_name] = {"category": _cat, "hours": _hours, "aliases": _alias_list}

# Skills that must be learned (or at least understood) before another skill.
PREREQUISITES: dict[str, list[str]] = {
    "Pandas": ["Python"], "NumPy": ["Python"], "Matplotlib": ["Python"],
    "Seaborn": ["Matplotlib"], "Plotly": ["Python"], "Streamlit": ["Python"],
    "Machine Learning": ["Python", "Statistics", "NumPy"],
    "Scikit-learn": ["Machine Learning", "Pandas"],
    "Feature Engineering": ["Pandas", "Machine Learning"],
    "Model Evaluation": ["Machine Learning"],
    "XGBoost": ["Scikit-learn"],
    "Time Series": ["Statistics", "Pandas"],
    "Deep Learning": ["Machine Learning", "Linear Algebra"],
    "Neural Networks": ["Machine Learning"],
    "TensorFlow": ["Deep Learning"], "PyTorch": ["Deep Learning"], "Keras": ["Deep Learning"],
    "NLP": ["Machine Learning"], "Computer Vision": ["Deep Learning"],
    "OpenCV": ["Python"], "Hugging Face": ["Deep Learning", "NLP"],
    "LLMs": ["NLP", "Deep Learning"], "Generative AI": ["LLMs"], "RAG": ["LLMs"],
    "MLOps": ["Machine Learning", "Docker", "Git"],
    "Recommender Systems": ["Machine Learning"], "Reinforcement Learning": ["Machine Learning"],
    "Flask": ["Python"], "Django": ["Python", "SQL"], "FastAPI": ["REST APIs"],
    "Spring Boot": ["Java"], "Node.js": ["JavaScript"], "Express.js": ["Node.js"],
    "React": ["JavaScript", "HTML", "CSS"], "Next.js": ["React"],
    "TypeScript": ["JavaScript"], "Angular": ["TypeScript"], "Vue": ["JavaScript"],
    "Tailwind CSS": ["CSS"], "Bootstrap": ["CSS"], "JavaScript": ["HTML", "CSS"],
    "PostgreSQL": ["SQL"], "MySQL": ["SQL"], "SQLite": ["SQL"], "ORM": ["SQL"],
    "Database Design": ["SQL"], "Microservices": ["REST APIs", "Docker"],
    "Authentication": ["REST APIs"], "MongoDB": ["NoSQL"],
    "Kubernetes": ["Docker"], "Docker": ["Linux"], "CI/CD": ["Git"],
    "AWS": ["Cloud Computing"], "Azure": ["Cloud Computing"], "GCP": ["Cloud Computing"],
    "Terraform": ["Cloud Computing"], "GitHub": ["Git"],
    "Apache Spark": ["Python", "SQL"], "ETL": ["SQL", "Python"],
    "Power BI": ["Excel"], "Tableau": ["Data Visualization"], "A/B Testing": ["Statistics"],
    "EDA": ["Pandas"],
    "Penetration Testing": ["Networking", "Linux", "Security Fundamentals"],
    "Metasploit": ["Penetration Testing"], "Burp Suite": ["OWASP"],
    "Nmap": ["Networking"], "Wireshark": ["Networking"],
    "SIEM": ["Networking", "Security Fundamentals"],
    "Incident Response": ["Security Fundamentals"],
    "Malware Analysis": ["Security Fundamentals", "Linux"],
    "Cryptography": ["Security Fundamentals"],
    "Vulnerability Assessment": ["Networking"], "OWASP": ["Security Fundamentals"],
    "Kali Linux": ["Linux"], "Firewalls": ["Networking"], "Network Security": ["Networking"],
    "Testing": ["Python"] ,
}
PREREQUISITES["Testing"] = []  # testing is language agnostic; keep it free of prerequisites


def category_of(skill: str) -> str:
    """Category of a skill; custom (unknown) skills are treated as technical."""
    info = SKILLS.get(skill)
    return info["category"] if info else "Other Skills"


def hours_for(skill: str) -> int:
    """Estimated beginner-to-job-ready hours (default 20 for custom skills)."""
    info = SKILLS.get(skill)
    return int(info["hours"]) if info else 20


def is_soft(skill: str) -> bool:
    return category_of(skill) == SOFT


def all_skill_names() -> list[str]:
    return sorted(SKILLS)
