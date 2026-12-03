"""Interview question bank.

Each question has a rubric: a list of key points. A key point is covered when
the answer contains ANY of its keywords (matched after light stemming).
This is simple keyword analysis, not an LLM judgement.
"""
from __future__ import annotations

_QUESTIONS: list[dict] = []


def _q(cat: str, diff: str, skill: str, question: str, *points: tuple[str, str]) -> None:
    qid = f"q{len(_QUESTIONS) + 1:03d}"
    _QUESTIONS.append(dict(
        id=qid, category=cat, difficulty=diff, skill=skill, question=question, source="bank",
        points=[dict(label=lbl, keywords=[k.strip() for k in kws.split("|") if k.strip()]) for lbl, kws in points]))


# ------------------------------------------------------------------ Python
_q("Python", "Beginner", "Python", "What is the difference between a list and a tuple in Python?",
   ("Lists are mutable", "mutable|can be changed|modify|modified|append"),
   ("Tuples are immutable", "immutable|cannot be changed|can't be changed|fixed"),
   ("Use cases / performance", "faster|hashable|dictionary key|fixed data|read-only|memory"))
_q("Python", "Beginner", "Python", "What is a dictionary and when would you use one?",
   ("Key-value pairs", "key|value|pair|mapping"),
   ("Fast lookup", "fast|lookup|hash|constant|o(1)"),
   ("Example use", "count|frequency|store|cache|configuration|json|record"))
_q("Python", "Beginner", "Python", "Explain how a for loop differs from a while loop.",
   ("For iterates over a sequence", "iterate|sequence|range|collection|items"),
   ("While repeats on a condition", "condition|until|true|false"),
   ("Infinite loop / break", "infinite|break|continue|stop"))
_q("Python", "Intermediate", "Python", "What are list comprehensions and why are they useful?",
   ("Concise syntax for building lists", "concise|short|one line|single line|syntax|compact"),
   ("Expression with loop and optional condition", "for|if|condition|filter|expression"),
   ("Readability / performance", "readable|readability|faster|performance|pythonic"))
_q("Python", "Intermediate", "Python", "What is a decorator in Python?",
   ("Function that wraps another function", "wrap|wraps|function that takes a function|higher-order|takes a function"),
   ("Adds behaviour without changing code", "without modifying|add behavior|add behaviour|extend|modify behavior|modify behaviour"),
   ("Examples", "logging|timing|authentication|cache|@|login|staticmethod|property"))
_q("Python", "Intermediate", "Python", "Explain the difference between a shallow copy and a deep copy.",
   ("Shallow copies references of nested objects", "reference|references|same object|shared|nested"),
   ("Deep copy duplicates nested objects", "independent|duplicate|recursive|new copy|separate"),
   ("copy module", "copy.copy|copy.deepcopy|deepcopy|copy module"))
_q("Python", "Intermediate", "Python", "How does exception handling work in Python?",
   ("try / except blocks", "try|except|catch"),
   ("finally / else", "finally|else|cleanup"),
   ("Raise / specific exceptions", "raise|specific|valueerror|custom exception|exception type"))
_q("Python", "Advanced", "Python", "What is the Global Interpreter Lock (GIL) and how does it affect multithreading?",
   ("Only one thread runs Python bytecode at a time", "one thread|single thread|mutex|lock|bytecode"),
   ("Limits CPU-bound threading", "cpu-bound|cpu bound|parallel|no true parallel|performance"),
   ("Workarounds", "multiprocessing|asyncio|process|c extension|numpy|io-bound|io bound"))
_q("Python", "Advanced", "Python", "What are generators and when would you prefer them over lists?",
   ("Lazy evaluation using yield", "yield|lazy|iterator|on demand|one at a time"),
   ("Memory efficiency", "memory|large|stream|efficient"),
   ("Single-pass limitation", "once|exhaust|single pass|next|iterate only once"))

# ----------------------------------------------------------------- AI / ML
_q("AI/ML", "Beginner", "Machine Learning", "What is the difference between supervised and unsupervised learning?",
   ("Supervised uses labelled data", "label|labeled|labelled|target|ground truth"),
   ("Unsupervised finds structure without labels", "unlabeled|unlabelled|without label|cluster|pattern|structure"),
   ("Examples", "classification|regression|k-means|kmeans|clustering|pca|dimensionality"))
_q("AI/ML", "Beginner", "Machine Learning", "What is overfitting and how can you reduce it?",
   ("Model memorises training data, fails on new data", "memoriz|memoris|training data|generaliz|generalis|unseen|new data"),
   ("Regularisation", "regulariz|regularis|l1|l2|dropout|penalty"),
   ("More data / simpler model / early stopping", "more data|simpler|early stopping|cross-validation|cross validation|pruning|augmentation"))
_q("AI/ML", "Beginner", "Machine Learning", "Why do we split data into training, validation and test sets?",
   ("Training fits the model", "train|fit|learn"),
   ("Validation tunes hyperparameters", "validation|tune|hyperparameter|select model"),
   ("Test gives an unbiased final estimate", "test|unbiased|final|unseen|leak"))
_q("AI/ML", "Beginner", "Scikit-learn", "Describe the typical steps of a machine learning project.",
   ("Data collection and cleaning", "collect|clean|preprocess|missing"),
   ("Feature engineering / model training", "feature|train|fit|model"),
   ("Evaluation and deployment", "evaluat|metric|deploy|monitor|test"))
_q("AI/ML", "Intermediate", "Model Evaluation", "Explain precision, recall and F1-score. When is accuracy misleading?",
   ("Precision = correct positives among predicted positives", "precision|predicted positive|false positive"),
   ("Recall = found positives among actual positives", "recall|actual positive|false negative|sensitivity"),
   ("Accuracy misleading on imbalanced data", "imbalanc|skewed|rare|majority class|f1"))
_q("AI/ML", "Intermediate", "Machine Learning", "What is the bias-variance trade-off?",
   ("Bias = error from overly simple assumptions", "bias|underfit|simple"),
   ("Variance = sensitivity to training data", "variance|overfit|sensitive|complex"),
   ("Balance via tuning", "balance|trade-off|tradeoff|regulariz|regularis|cross-validation|more data"))
_q("AI/ML", "Intermediate", "Machine Learning", "How does cross-validation work and why is it used?",
   ("Split data into k folds", "fold|k-fold|split|partition"),
   ("Rotate training and validation folds", "each fold|rotate|average|repeat|train on"),
   ("More reliable performance estimate", "reliable|robust|variance|small dataset|estimate|generaliz|generalis"))
_q("AI/ML", "Intermediate", "Feature Engineering", "What is data leakage and how do you avoid it?",
   ("Information from outside training leaks in", "leak|future|test data|target|outside"),
   ("Fit preprocessing on training data only", "fit on train|training only|pipeline|before splitting|split first|training set only"),
   ("Examples", "scaling|normaliz|time series|duplicate|target leakage"))
_q("AI/ML", "Intermediate", "NLP", "Explain TF-IDF and what problem it solves.",
   ("Term frequency", "term frequency|tf|how often|count"),
   ("Inverse document frequency down-weights common words", "inverse|idf|common words|rare|stop word|down-weight|downweight"),
   ("Used for text similarity / features", "cosine|similarity|vector|feature|search|classification"))
_q("AI/ML", "Intermediate", "Deep Learning", "How does gradient descent train a neural network?",
   ("Minimises a loss function", "loss|cost|minimi[sz]e|error"),
   ("Updates weights using gradients", "gradient|derivative|weights|parameters|backpropagation|backprop"),
   ("Learning rate", "learning rate|step size|epoch|batch"))
_q("AI/ML", "Advanced", "Deep Learning", "What is the vanishing gradient problem and how is it addressed?",
   ("Gradients become tiny in deep networks", "small|tiny|vanish|shrink|zero"),
   ("Early layers learn slowly", "early layers|slow|stop learning|not learn"),
   ("Solutions", "relu|residual|skip connection|batch norm|normalization|lstm|initialization|initialisation"))
_q("AI/ML", "Advanced", "LLMs", "What is the transformer architecture and why did it replace RNNs for many tasks?",
   ("Self-attention", "attention|self-attention"),
   ("Parallel processing of tokens", "parallel|parallelis|paralleliz|all tokens|faster training"),
   ("Long-range dependencies / scaling", "long-range|long range|context|dependenc|scale|positional"))
_q("AI/ML", "Advanced", "RAG", "How does retrieval-augmented generation (RAG) work and why use it?",
   ("Retrieve relevant documents", "retriev|search|embedding|vector|chunk"),
   ("Add context to the prompt", "context|prompt|augment|ground"),
   ("Reduces hallucination / fresh data", "hallucinat|up-to-date|up to date|private data|citation|source|fresh"))
_q("AI/ML", "Advanced", "MLOps", "What does it take to deploy and monitor a model in production?",
   ("Packaging / serving", "api|docker|container|serve|endpoint|package"),
   ("Monitoring drift and performance", "monitor|drift|latency|performance|alert"),
   ("Reproducibility / retraining", "version|reproducib|retrain|pipeline|ci/cd|tracking|mlflow"))
_q("AI/ML", "Beginner", "Neural Networks", "What is a neural network in simple terms?",
   ("Layers of connected neurons", "layer|neuron|node|connected"),
   ("Weights and activation functions", "weight|activation|bias|relu|sigmoid"),
   ("Learns from data", "learn|train|data|pattern"))

# -------------------------------------------------------------- Data & SQL
_q("Data & SQL", "Beginner", "SQL", "What is the difference between INNER JOIN and LEFT JOIN?",
   ("Inner join keeps only matching rows", "matching|both tables|only rows|intersection|match"),
   ("Left join keeps all rows from the left table", "all rows|left table|every row|all records"),
   ("NULLs for missing matches", "null|no match|missing"))
_q("Data & SQL", "Beginner", "SQL", "What does GROUP BY do, and how is it different from ORDER BY?",
   ("Group rows to aggregate", "group|aggregate|sum|count|avg|average"),
   ("Order sorts the result", "sort|order|ascending|descending"),
   ("Having vs where", "having|where|filter"))
_q("Data & SQL", "Intermediate", "SQL", "What are window functions in SQL?",
   ("Calculations across related rows without collapsing them", "without collaps|each row|across rows|over|partition"),
   ("Examples", "row_number|rank|lag|lead|running total|sum over|dense_rank"),
   ("Difference from GROUP BY", "group by|aggregate|keep rows|detail"))
_q("Data & SQL", "Intermediate", "Database Design", "What is database normalisation and why does it matter?",
   ("Reduce redundancy", "redundan|duplicate|repeat"),
   ("Normal forms", "1nf|2nf|3nf|normal form|first normal|third normal"),
   ("Data integrity / trade-offs", "integrity|anomal|consistent|join|denormaliz|denormalis"))
_q("Data & SQL", "Beginner", "Pandas", "How would you handle missing values in a dataset?",
   ("Detect them first", "isnull|isna|detect|identify|count missing|check"),
   ("Drop or impute", "drop|remove|impute|fill|mean|median|mode"),
   ("Depends on context", "context|depends|why missing|pattern|domain"))
_q("Data & SQL", "Intermediate", "Statistics", "What is a p-value and how should it be interpreted?",
   ("Probability of data at least this extreme if null is true", "null|extreme|assuming|if the null|under the null"),
   ("Compared with a significance level", "0.05|alpha|significance|threshold|reject"),
   ("Not the probability the hypothesis is true / effect size", "not the probability|effect size|practical|misinterpret|confidence interval"))
_q("Data & SQL", "Beginner", "Data Visualization", "What makes a good data visualisation?",
   ("Right chart for the question", "right chart|appropriate chart|bar|line|scatter|chart type"),
   ("Clear labels and simplicity", "label|title|clean|simple|clutter|legend|axis"),
   ("Audience and message", "audience|message|story|insight|takeaway|colour|color"))
_q("Data & SQL", "Intermediate", "A/B Testing", "How would you design and analyse an A/B test?",
   ("Define hypothesis and metric", "hypothesis|metric|goal|kpi"),
   ("Random split and sample size", "random|sample size|control|treatment|power"),
   ("Significance and interpretation", "significan|p-value|confidence|duration|decision"))
_q("Data & SQL", "Beginner", "Excel", "Which Excel features do you use most for analysis, and why?",
   ("Pivot tables", "pivot"),
   ("Lookups / formulas", "vlookup|xlookup|index|match|formula|sumif|countif"),
   ("Charts / cleaning", "chart|clean|conditional formatting|filter|remove duplicates"))

# ---------------------------------------------------------- Web & Backend
_q("Web & Backend", "Beginner", "REST APIs", "What is a REST API and which HTTP methods does it commonly use?",
   ("Resources accessed via URLs", "resource|url|endpoint"),
   ("HTTP verbs", "get|post|put|delete|patch"),
   ("Stateless / JSON / status codes", "stateless|json|status code|200|404"))
_q("Web & Backend", "Beginner", "JavaScript", "What is the difference between let, const and var in JavaScript?",
   ("var is function scoped", "function scope|function-scoped|hoist"),
   ("let and const are block scoped", "block|block scope|block-scoped"),
   ("const cannot be reassigned", "reassign|constant|cannot be changed|immutable binding"))
_q("Web & Backend", "Intermediate", "JavaScript", "Explain promises and async/await in JavaScript.",
   ("Handle asynchronous operations", "asynchronous|async|non-blocking|later"),
   ("Promise states", "pending|resolved|fulfilled|rejected|then|catch"),
   ("Await makes async code look synchronous", "await|synchronous|readable|try"))
_q("Web & Backend", "Beginner", "CSS", "How do Flexbox and CSS Grid differ?",
   ("Flexbox is one-dimensional", "one-dimensional|one dimension|row or column|single axis|one direction"),
   ("Grid is two-dimensional", "two-dimensional|two dimension|rows and columns|2d"),
   ("Use cases", "layout|align|navigation|page layout|responsive"))
_q("Web & Backend", "Intermediate", "React", "What are state and props in React?",
   ("Props passed from parent, read-only", "parent|read-only|read only|passed|immutable"),
   ("State managed inside a component", "state|usestate|internal|local|changes"),
   ("State changes trigger re-render", "re-render|rerender|update|render"))
_q("Web & Backend", "Intermediate", "Authentication", "How would you implement authentication in a web API?",
   ("Hash passwords", "hash|bcrypt|salt|argon"),
   ("Tokens or sessions", "jwt|token|session|cookie|oauth"),
   ("HTTPS / expiry / authorisation", "https|expire|expiry|refresh|authoriz|authoris|role|permission"))
_q("Web & Backend", "Advanced", "Docker", "Why use Docker and how does a container differ from a virtual machine?",
   ("Consistent environments", "consistent|reproducib|works on my machine|portable|same environment"),
   ("Containers share the host kernel", "kernel|lightweight|share|shares the host|os"),
   ("Images / Dockerfile", "image|dockerfile|layer|registry|compose"))
_q("Web & Backend", "Advanced", "Microservices", "What are the trade-offs between a monolith and microservices?",
   ("Monolith is simpler to start", "simple|single|one codebase|easier"),
   ("Microservices scale and deploy independently", "independent|scale|deploy|team|isolat"),
   ("Complexity cost", "complex|network|latency|distributed|monitoring|consistency|overhead"))
_q("Web & Backend", "Intermediate", "SQL", "What is an index in a database and what is the trade-off of adding one?",
   ("Speeds up reads", "faster|speed|lookup|search|read|query"),
   ("Extra storage and slower writes", "storage|slower write|writes|insert|update|overhead|space"),
   ("Choose columns wisely", "where|join|frequently|selective|columns|b-tree|btree"))

# ---------------------------------------------------------------- Security
_q("Security", "Beginner", "Security Fundamentals", "What is the CIA triad?",
   ("Confidentiality", "confidential"),
   ("Integrity", "integrity"),
   ("Availability", "availability|available"))
_q("Security", "Beginner", "Networking", "Explain the difference between TCP and UDP.",
   ("TCP is connection-oriented and reliable", "reliable|connection-oriented|connection oriented|handshake|ordered"),
   ("UDP is connectionless and faster", "connectionless|fast|no guarantee|low latency|lightweight"),
   ("Examples", "http|streaming|dns|video|gaming|file transfer|voip"))
_q("Security", "Intermediate", "OWASP", "What is SQL injection and how do you prevent it?",
   ("Untrusted input changes the query", "input|malicious|untrusted|query|inject"),
   ("Parameterised queries", "parameteriz|parameteris|prepared statement|placeholder|bind"),
   ("Validation / least privilege / ORM", "validat|sanitiz|sanitis|least privilege|orm|escape"))
_q("Security", "Intermediate", "Cryptography", "What is the difference between symmetric and asymmetric encryption?",
   ("Symmetric uses one shared key", "one key|same key|shared key|single key"),
   ("Asymmetric uses a public/private key pair", "public|private|key pair"),
   ("Examples / combined use", "aes|rsa|tls|https|key exchange|speed"))
_q("Security", "Intermediate", "Incident Response", "Walk through the main phases of incident response.",
   ("Preparation and detection", "prepar|detect|identif|monitor"),
   ("Containment and eradication", "contain|isolat|eradicat|remove"),
   ("Recovery and lessons learned", "recover|restore|lesson|post-incident|review|report"))
_q("Security", "Intermediate", "Vulnerability Assessment", "What is the difference between a vulnerability assessment and a penetration test?",
   ("Assessment finds and lists weaknesses", "identify|find|scan|list|prioriti"),
   ("Pen test actively exploits them", "exploit|simulate|attack|manual"),
   ("Authorisation and reporting", "permission|authoriz|authoris|scope|report|remediat"))
_q("Security", "Advanced", "SIEM", "What does a SIEM do and how would you reduce false positives?",
   ("Collects and correlates logs", "log|collect|correlat|aggregat|centraliz|centralis"),
   ("Alerts on suspicious patterns", "alert|rule|detect|use case"),
   ("Tuning rules", "tune|tuning|threshold|whitelist|allowlist|baseline|context"))

# ------------------------------------------------------ Software engineering
_q("Software Engineering", "Beginner", "OOP", "Explain the four pillars of object-oriented programming.",
   ("Encapsulation", "encapsulat"),
   ("Inheritance", "inherit"),
   ("Polymorphism and abstraction", "polymorph|abstract"))
_q("Software Engineering", "Beginner", "Git", "What is the difference between git merge and git rebase?",
   ("Merge creates a merge commit", "merge commit|combine|preserve"),
   ("Rebase rewrites history linearly", "linear|rewrite|replay|history"),
   ("When to avoid rebase", "shared|public|force push|team"))
_q("Software Engineering", "Intermediate", "Data Structures & Algorithms", "Explain Big-O notation with an example.",
   ("Describes growth of time or space", "growth|scale|input size|worst case|time complexity|space"),
   ("Common classes", "o(n)|o(1)|o(log n)|o(n^2)|linear|constant|logarithmic|quadratic"),
   ("Concrete example", "binary search|loop|nested|sort|hash"))
_q("Software Engineering", "Intermediate", "Data Structures & Algorithms", "When would you use a hash map versus an array?",
   ("Hash map gives fast key lookup", "key|lookup|o(1)|constant|hash"),
   ("Arrays give ordered index access", "index|order|contiguous|sequential|position"),
   ("Trade-offs", "memory|collision|ordering|iterate|duplicate"))
_q("Software Engineering", "Intermediate", "Testing", "What is the difference between unit tests and integration tests?",
   ("Unit tests check small pieces in isolation", "isolation|single function|small|unit|mock"),
   ("Integration tests check components together", "together|interaction|database|api|combined|end-to-end"),
   ("Benefits", "regression|confidence|catch bugs|refactor|ci"))
_q("Software Engineering", "Advanced", "System Design", "How would you design a URL shortener?",
   ("Generate unique short codes", "hash|base62|unique|id|counter|code"),
   ("Store mapping in a database", "database|key-value|store|mapping|redis"),
   ("Scale and reliability", "cache|scale|load balanc|replica|expire|rate limit|analytics"))
_q("Software Engineering", "Beginner", "Agile", "What is Agile and how does Scrum work?",
   ("Iterative delivery", "iterat|incremental|sprint|short cycle"),
   ("Roles and ceremonies", "product owner|scrum master|standup|stand-up|retrospective|planning|backlog"),
   ("Feedback and adaptability", "feedback|adapt|change|customer|collaborat"))

# -------------------------------------------------------------- Behavioural
_STAR = (("Situation / context", "situation|context|when i|during|at my|in my|last semester|our team|we were|project"),
         ("Task or goal", "task|goal|responsib|objective|needed to|had to|asked to|aim"),
         ("Specific actions you took", "i built|i created|i wrote|i decided|i led|i organi|i proposed|i implemented|i started|i asked|i analy|i designed|i worked|i learned|i focused|i divided"),
         ("Result or lesson", "result|outcome|improved|reduced|increased|achieved|learned|lesson|completed|delivered|successful|%"))


def _beh(diff: str, question: str, extra: tuple[str, str] | None = None) -> None:
    pts = list(_STAR)
    if extra:
        pts.append(extra)
    _q("Behavioral", diff, "Communication", question, *pts)


_beh("Beginner", "Tell me about a time you worked in a team to finish a project.", ("Your role and collaboration", "collaborat|communicat|teammate|role|shared|together|split"))
_beh("Beginner", "Describe a time you had to learn something new quickly.", ("How you learned", "course|tutorial|documentation|practice|mentor|youtube|book|experiment"))
_beh("Intermediate", "Tell me about a technical challenge you faced and how you solved it.", ("Debugging approach", "debug|test|research|isolate|log|search|documentation|tried"))
_beh("Intermediate", "Describe a time you disagreed with a teammate. How did you handle it?", ("Respectful resolution", "listen|respect|compromise|discuss|understand|agree|feedback"))
_beh("Intermediate", "Tell me about a mistake you made and what you learned from it.", ("Ownership", "mistake|my fault|responsib|ownership|apolog|fix|prevent"))
_beh("Advanced", "Describe a time you led others or took initiative without being asked.", ("Initiative / leadership", "initiative|lead|organi|volunteer|proposed|motivat|delegat"))
_beh("Beginner", "Why do you want to work in this career, and what are your strengths?", ("Motivation", "passion|interest|motivat|enjoy|curious|excited|inspired"))

QUESTION_BANK: list[dict] = _QUESTIONS
CATEGORIES = sorted({q["category"] for q in QUESTION_BANK})
