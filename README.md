# Multi-Agent Career Assistant

An autonomous multi-agent system that acts as your personal career coach. Input your resume and a job description, and it will:

- Analyze your resume and suggest improvements.
- Tailor your resume and cover letter to the job.
- Research the company (latest news, culture, etc.).
- Generate interview preparation questions and mock answers.
- Extract action items (e.g., "Apply by date X") and email you a full package for approval.

## Installation

1. Clone the repository.
2. Create a virtual environment: `python -m venv .venv`
3. Activate: `.venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Set up environment variables in .env file: OPENAI_API_KEY, GOOGLE_API_KEY, GOOGLE_CSE_ID, EMAIL_USER, EMAIL_PASS

## Usage

Run the main script with your resume and job description.

```bash
python src/main.py --resume path/to/resume.pdf --job "job description text or URL" --email your@email.com
```

## Usage

Run the main script with your resume and job description.

```bash
python src/main.py --resume path/to/resume.pdf --job_description "job desc or link"
```

## Features

- Resume Analysis Agent
- Job Tailoring Agent
- Company Research Agent
- Interview Prep Agent
- Action Item Extractor
- Email Notification Agent