# PrepIQ

An AI-powered, centralized platform for campus placement preparation. Students practise aptitude,
coding and interviews, get their resume analysed and matched against job descriptions, and see
everything consolidated into one Placement Readiness Score.

## Features

| # | Feature | Where |
|---|---------|-------|
| 1 | Student registration & login | `/register`, `/login` |
| 2 | Student profile & dashboard | `/profile`, `/dashboard` |
| 3 | Aptitude practice (timed tests, server-side grading, explanations) | `/aptitude` |
| 4 | Coding practice (in-browser editor, run samples, judged submissions) | `/coding` |
| 5 | Resume analysis (PDF upload, score, skills, strengths, weaknesses, suggestions) | `/resume` |
| 6 | Resume-to-job matching (match %, matching/missing skills, skill-gap advice) | `/job-match` |
| 7 | AI mock interview (scored on clarity, relevance, specificity) | `/interview` |
| 8 | Placement Readiness Score (weighted, fully explained, trend over time) | `/readiness` |
| 9 | Personalized AI placement assistant (answers from the student's real data) | `/assistant` |

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python run.py
```

Open <http://127.0.0.1:5000> and register an account. On first run the app creates the SQLite
database in `instance/` and seeds the aptitude, coding and interview question banks.

No configuration is required. To change anything, copy `.env.example` to `.env`.

## AI engine

Every AI feature (resume analysis, job matching, interview evaluation, assistant) has two engines
that return the same result shape:

- **Built-in analyzer** (default): deterministic, rule-based, works offline.
- **Google Gemini**: used when `GEMINI_API_KEY` is set in `.env`. If a request fails or returns
  invalid output, that request falls back to the built-in analyzer.

Each result shows which engine produced it.

## Readiness score

`score = Σ (component score × weight) / 100`, each component normalised to 0–100. A component the
student has not attempted contributes 0. Weights live in `config.py` (`READINESS_WEIGHTS`):

| Aptitude | Coding | Resume | Interview | Job match | CGPA | Projects | Certifications |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 20 | 20 | 15 | 15 | 10 | 10 | 5 | 5 |

## Code execution — security note

`CODE_RUNNER=local` runs each submission in a separate process with a hard timeout, an isolated
interpreter, a throw-away working directory and a stripped environment. That limits accidents; it
is **not** a security sandbox: submitted code runs with the server's OS permissions and can read
files or open network connections. Use it on your own machine or a trusted lab network only.

Before exposing PrepIQ publicly, set `CODE_RUNNER=judge0` with a `JUDGE0_URL` (Judge0 runs code in
isolated containers), or `CODE_RUNNER=disabled`. JavaScript is offered locally only when `node` is
on the PATH.

## Tests

```bash
python -m pytest tests
```

The suite uses an in-memory database and covers all nine features, ownership checks between
students, and verifies every coding problem's test cases against its reference solution.

## Styling

The compiled stylesheet `app/static/css/app.css` is included, so Node is not needed to run the
app. After changing templates, JS class names or `app/static/css/src/app.css`, rebuild it:

```bash
npm install
npm run build:css
```

## Project layout

```
config.py            configuration (reads .env)
run.py               development entry point
app/
  __init__.py        application factory, error handlers, CLI (flask seed, flask init-db)
  models/            SQLAlchemy models
  routes/            one blueprint per feature (pages + JSON API)
  services/          analyzers, readiness engine, code runner, Gemini client
  seeds/             question banks
  templates/         Jinja layouts, components and pages
  static/            CSS, JS modules, vendored libraries
tests/               pytest suite
```

## Deployment notes

`python run.py` starts Flask's development server. For anything beyond local use, run the app
behind a production WSGI server (`create_app()` in `app/__init__.py` is the factory), set
`SECRET_KEY` and `SESSION_COOKIE_SECURE=true`, serve over HTTPS, and switch the code runner as
described above.
