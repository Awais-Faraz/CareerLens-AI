# CareerLens AI

**Intelligent career intelligence and skill gap analyzer.** Upload a resume, compare it with job descriptions using TF-IDF and cosine similarity, find skill gaps, get a personalised learning roadmap, practise interviews and track applications, all locally, free, with no API keys.

> Built as a portfolio project for a BS Artificial Intelligence course. Every score is computed by transparent, deterministic logic you can read in the source and explain in a viva.

## Screenshots

| Dashboard | Resume Analyzer |
|---|---|
| ![Dashboard](docs/screenshots/01-dashboard.png) | ![Resume Analyzer](docs/screenshots/02-resume-analyzer.png) |
| **Job Matching (transparent scoring)** | **Skill Gap and Readiness** |
| ![Job Matching](docs/screenshots/03-job-matching.png) | ![Skill Gap](docs/screenshots/04-skill-gap.png) |
| **Career Roadmap** | **ATS-style Checker** |
| ![Roadmap](docs/screenshots/05-roadmap.png) | ![ATS](docs/screenshots/06-ats-checker.png) |
| **Interview Prep** | **Job Tracker** |
| ![Interview](docs/screenshots/07-interview.png) | ![Tracker](docs/screenshots/08-job-tracker.png) |

All screenshots use the built-in **DEMO** data (fictional people and sample jobs). See `docs/SCREENSHOTS.md` to take your own.

## Features

| Page | What it does |
|---|---|
| **Dashboard** | Real statistics from your database (demo records are labelled), readiness score, skill distribution, roadmap progress, recent activity, quick actions |
| **Resume Analyzer** | PDF upload (PyMuPDF), paste text or sample resumes. Detects skills by category, education, GPA, experience, projects, certifications, contact info, missing sections. Completeness and quality scores with a visible breakdown |
| **Job Analyzer** | Paste a job post. Skills are extracted and split into required and preferred; keywords, experience and education are detected. Nine sample jobs included |
| **Job Matching** | TF-IDF + cosine similarity + skill overlap + keyword coverage. Overall, technical and keyword percentages, matching/missing/additional skills, strengths, weaknesses, explanation, ranking across all jobs |
| **Skill Gap** | High/Medium/Low priority gaps, importance, learning order that respects prerequisites, estimated hours and weeks, radar and bar charts, career readiness score |
| **Career Roadmap** | Six phases (Foundations to Interview Prep) personalised by skills, career, level and weekly hours. Tick tasks; progress is saved in SQLite |
| **ATS Checker** | Structure, contact, sections, keywords, readability, recommendations. Clearly labelled as an educational ATS-style tool |
| **Interview Prep** | 63 curated questions + questions generated from your projects, skills, gaps and target job. Quiz mode with honest rule-based keyword feedback, progress tracking, weak topics, readiness |
| **Career Explorer** | Nine career profiles: overview, core skills, topics, beginner/advanced projects, persistent checklist. No salary claims |
| **Project Ideas** | 37 projects recommended by logic from your career, level, skills and gaps |
| **Job Tracker** | Status pipeline (Interested to Offer), editable table, filters, charts |
| **Reports** | Download PDF (ReportLab) and CSV with analysis, skills, readiness, match, gaps and roadmap |
| **Settings** | Profile, weekly hours, level, demo mode, JSON export, confirmed database reset |

## Technology stack

Python 3.10+ (developed on 3.12) - Streamlit - Pandas / NumPy - scikit-learn (TF-IDF, cosine similarity) - PyMuPDF - SQLite - Plotly - ReportLab.
No NLTK/spaCy (a small built-in stemmer and stop-word list are enough), no paid APIs, no internet needed at run time (only a web font from Google Fonts, with a system-font fallback).

## Project architecture

```
CareerLens_AI/
|-- app.py                     Streamlit entry point: theme, sidebar navigation
|-- setup.bat / run.bat        Windows one-click setup and launcher
|-- requirements.txt
|-- careerlens/
|   |-- config.py              All weights, thresholds and limits (single source of truth)
|   |-- skills_data.py         Skill taxonomy: aliases, categories, study hours, prerequisites
|   |-- nlp_utils.py           Text cleaning, tokenizer, light stemmer, keyword extraction
|   |-- skill_extractor.py     Regex-based skill detection, required vs optional splitting
|   |-- resume_parser.py       PDF extraction, section detection, entities, resume scores
|   |-- matching_engine.py     TF-IDF + cosine + skill overlap scoring
|   |-- skill_gap.py           Gap analysis, learning order, career readiness
|   |-- roadmap.py             Six-phase roadmap generator
|   |-- ats_checker.py         ATS-style checklist and score
|   |-- careers.py             Career profiles
|   |-- projects.py            Project bank + recommender
|   |-- interview_data.py      Question bank with rubrics
|   |-- interview.py           Question selection + rule-based answer evaluation
|   |-- database.py            SQLite schema and all queries (parameterised)
|   |-- sample_data.py         Demo-data loader (records flagged is_demo)
|   |-- reports.py             PDF and CSV generation
|   `-- ui/                    theme.py, charts.py, common.py, navigation.py, pages/*.py
|-- data/                      sample_jobs.json, sample_profiles.json, sample_resumes/ (txt + pdf)
|-- tests/                     73 automated tests (logic, database, UI interaction)
|-- docs/                      Troubleshooting, screenshot guide, screenshots
`-- scripts/generate_sample_pdfs.py
```

The logic modules never import Streamlit, so they can be tested and explained on their own. The UI pages are thin: they collect input, call the logic and draw results.

## Installation (Windows)

1. **Install Python 3.12** from <https://www.python.org/downloads/> and tick **"Add python.exe to PATH"** in the installer.
2. **Extract** `CareerLens_AI.zip` (right-click, Extract All).
3. **Open the folder in VS Code**: *File > Open Folder > CareerLens_AI*.
4. **Double-click `setup.bat`** (or in the VS Code terminal run `setup.bat`). It creates a virtual environment in `.venv` and installs everything. It takes 2-5 minutes and needs internet once.
5. **Double-click `run.bat`**. The browser opens at <http://localhost:8501>. Keep the black window open while you use the app; press `Ctrl+C` in it to stop.

First time? Open **Settings > Load demo data**, or the **Resume Analyzer > Sample resumes** tab, to try everything without uploading a personal resume.

### Manual installation (any OS)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate        macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### VS Code tips
- Select the interpreter: `Ctrl+Shift+P` > *Python: Select Interpreter* > `.venv`.
- Press `F5` and choose **CareerLens AI (Streamlit)** to run with the debugger.
- Run tests: `pip install -r requirements-dev.txt` then `python -m pytest tests`.

Problems? See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## How the machine learning works

**Skill extraction.** `skills_data.py` holds 130 skills with aliases ("sklearn" = Scikit-learn). Each alias becomes a regular expression with word boundaries, so "SQL" does not match inside "MySQL". Spaces and hyphens match flexible whitespace, which handles PDF line wrapping. Ambiguous words such as "AI" or "React" are matched case-sensitively.

**TF-IDF.** Each text becomes a vector with one number per term. *Term frequency* counts how often a word appears; *inverse document frequency* down-weights words that appear in many documents (so "team" matters little and "PyTorch" matters a lot). We use stemmed unigrams and bigrams plus one special token per detected skill, and fit the vectoriser on the resume, the job and a fixed background corpus (the sample job descriptions) so that IDF values are stable.

**Cosine similarity.** The cosine of the angle between the resume vector and the job vector: 1 means identical direction, 0 means no shared terms. A resume and a job post rarely exceed about 0.45, so the score is rescaled: `min(cosine / 0.45, 1) x 100`.

**Why not an LLM?** The project must be free and run offline, and rule-based scoring is explainable: you can always see *why* a number is what it is. Interview feedback uses keyword rubrics and says so; it never pretends a language model graded your answer.

## Scoring formulas

**Job match (0-100)**

| Component | Weight |
|---|---|
| Required skill coverage | 35% |
| Optional skill coverage | 10% |
| Technical skill coverage (all tech skills in the job text) | 15% |
| TF-IDF text similarity (rescaled cosine) | 20% |
| Keyword coverage (job's top 25 keywords found in resume) | 20% |

If a job has no optional skills, that weight is shared proportionally. Labels: 75+ Strong, 60+ Good, 40+ Partial, below 40 Low. Deterministic: the same inputs always give the same output.

**Career readiness (0-100)** = 70% importance-weighted skill coverage + 15% projects (cap 3) + 10% resume completeness + 5% certifications (cap 2). Skill importance 4-5 = High, 3 = Medium, 1-2 = Low priority.

**Resume completeness** = contact 15 + summary 5 + education 20 + skills 20 + experience 15 + projects 15 + certifications 5 + achievements 5.
**Resume quality** = length 15 + skill richness 20 + skill breadth 10 + action verbs 15 + quantified results 15 + readability 10 + contact/links 10 + completeness 5.
**ATS-style score** = headings 20 + contact 10 + education 10 + skills 15 + experience 10 + projects 10 + certifications 5 + keywords 15 + readability/length 5.
**Interview answer** = 80% key-point coverage + 20% answer depth; keyword-list answers are capped at 60%.
**Project recommendation** = 35% career fit + 25% level fit + 20% learning value (skills you are missing) + 20% readiness (skills you have).

Every breakdown is shown in the app, not just the final number.

## Sample usage

1. *Settings > Load demo data* (or analyze a sample resume).
2. *Job Matching > Run match* on "AI Engineer": see 37% overall, which required skills are missing (PyTorch, Deep Learning, NLP...) and why.
3. *Skill Gap*: readiness 51 for AI Engineer, with a learning order starting from prerequisites.
4. *Career Roadmap > Generate*: tick tasks, close the app, reopen it: progress is still there.
5. *Interview Prep > Start session*, answer, read the keyword feedback.
6. *Reports > Download PDF report*.

## Testing

`python -m pytest tests` runs 73 tests: skill extraction edge cases, deterministic matching, learning-order prerequisites, roadmap structure for all 9 careers, database round-trips, validation and SQL-injection text, PDF error handling (empty, fake, corrupt, encrypted, scanned), PDF and PDF-report generation, and UI tests that click real buttons and fill forms in Streamlit's headless harness. Real file upload was also verified in a real browser (Chromium via Playwright) during development.

**Not tested:** Windows itself (development and testing were on Linux, so `setup.bat` and `run.bat` were reviewed line by line but never executed); Python 3.10/3.11 and other library versions than those in `requirements.txt` comments; Safari/Firefox; very large PDFs; OCR (not included).

## Limitations

- Skill detection is dictionary-based: skills not in the taxonomy are not found automatically (you can add custom skills to a job manually).
- Section and name detection depends on conventional headings; heavily designed multi-column resumes may be parsed imperfectly.
- Scanned or image-only PDFs are rejected with a clear message (no OCR).
- Experience years are estimated from date ranges inside the Experience section.
- Study-hour estimates are rough planning figures for a beginner reaching entry-level competence, not promises.
- Interview feedback checks for key ideas, not correctness; a fluent but wrong answer can score well, and a correct answer in unusual words can score low.
- The ATS checker is an educational approximation and cannot guarantee passing any real system.
- Single-user, local app: there is no login.

## Future improvements

- Optional local embeddings (sentence-transformers) for semantic matching alongside TF-IDF
- OCR for scanned resumes (Tesseract) and DOCX support
- Optional local LLM (Ollama) for richer interview feedback, clearly labelled
- Editable skill taxonomy from the UI and import of job posts from a URL or file
- Resume rewriting suggestions per bullet point
- Multi-user mode, Docker image, CI pipeline with the existing test suite

## GitHub project description

> Free, offline AI career assistant: resume analyzer, TF-IDF/cosine job matching, skill-gap analysis, personalised roadmaps, interview practice and job tracker. Python, Streamlit, scikit-learn, SQLite.

Suggested topics: `python` `streamlit` `machine-learning` `nlp` `tf-idf` `resume-parser` `career` `scikit-learn` `sqlite` `portfolio-project`

## Disclaimer

CareerLens AI provides educational guidance. Scores and estimates are not hiring decisions or guarantees. Sample resumes and jobs are fictional and labelled DEMO. Use penetration-testing and security projects only on systems you own or have permission to test.

## License

MIT, see `LICENSE`.
