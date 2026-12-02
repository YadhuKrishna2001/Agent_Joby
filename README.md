# Agent Joby – AI-Powered Resume and Job Matching Assistant

Agent Joby is an AI-powered application that helps job seekers tailor their resumes to specific job opportunities using Google's Gemini AI.

Users upload their existing resume and provide a job description. Agent Joby analyzes both, evaluates their compatibility, generates a job-specific resume, and verifies that the generated content does not introduce unsupported skills or experience.

The application also supports resume downloads in PDF and DOCX formats and stores application history in PostgreSQL.

## Key Features

- **Resume Analysis:** Extracts and analyzes candidate information, including education, technical skills, projects, experience, and certifications.
- **Job Description Analysis:** Identifies job requirements, responsibilities, technical skills, qualifications, and important keywords.
- **Resume–Job Matching:** Compares the resume with the job description and generates an estimated match score, matching skills, missing skills, and improvement suggestions.
- **AI Resume Tailoring:** Generates a professional, ATS-friendly resume customized for the target job.
- **Resume Review:** Checks the tailored resume for unsupported skills, technologies, projects, experience, and other potentially inaccurate claims.
- **Automatic Resume Correction:** If the reviewer identifies issues, the correction agent attempts to fix them and sends the resume for another review.
- **PDF and DOCX Export:** Allows users to download the approved tailored resume in both formats.
- **Application History:** Stores resumes, job descriptions, match scores, and review results in PostgreSQL.

## How It Works

Agent Joby follows a multi-agent workflow where individual AI agents handle different stages of resume preparation.

### Workflow

1. **Upload Resume:** The user uploads an existing resume in PDF format.
2. **Enter Job Description:** The user pastes the target job description.
3. **Resume Analysis Agent:** Extracts and analyzes candidate qualifications, skills, projects, and experience.
4. **Job Analysis Agent:** Identifies the important requirements and qualifications from the job description.
5. **Job Matching Agent:** Compares the resume with the job requirements and generates a match report with an estimated percentage.
6. **Resume Tailoring Agent:** Creates a customized resume using information from the original resume and relevant job requirements.
7. **Resume Reviewer Agent:** Checks the tailored resume for factual accuracy and unsupported claims.
8. **Resume Correction Agent:** If issues are identified, corrects the resume and sends it back for review. The application allows up to two automatic correction attempts.
9. **Resume Export:** Once approved, the final resume is exported into PDF and DOCX formats.
10. **Application Storage:** Saves the resume, job description, match score, and review status in PostgreSQL.

**Important:** The original resume acts as the source of truth. The system is designed to avoid adding skills, qualifications, experience, or achievements that are not supported by the candidate's original resume.

## Multi-Agent Architecture

| Agent / Component | Responsibility |
|---|---|
| Resume Analysis Agent | Analyzes the candidate's existing resume |
| Job Analysis Agent | Extracts requirements from the job description |
| Job Matching Agent | Evaluates resume and job compatibility |
| Resume Tailoring Agent | Generates a job-specific resume |
| Resume Reviewer Agent | Checks factual accuracy and unsupported claims |
| Resume Correction Agent | Corrects issues identified during review |
| Resume Exporter | Generates PDF and DOCX resumes |

The agents use Google's Gemini API for AI-powered analysis and generation. The reviewer also includes deterministic checks for a predefined list of technical skills.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| Google Gemini API | AI-powered agents |
| PostgreSQL | Application data storage |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX resume generation |
| ReportLab | PDF resume generation |
| Git & GitHub | Version control |

## Project Structure

```text
Agent_Joby/
│
├── agents/
│   ├── job_agent.py
│   ├── job_matcher.py
│   ├── resume_agent.py
│   ├── resume_corrector.py
│   ├── resume_exporter.py
│   ├── resume_reviewer.py
│   └── resume_tailor.py
│
├── config/
│   └── gemini_config.py
│
├── database/
│   ├── db.py
│   └── db_operations.py
│
├── utils/
│   └── pdf_reader.py
│
├── app.py
├── .gitignore
└── test_*.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YadhuKrishna2001/Agent_Joby.git
cd Agent_Joby
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install streamlit google-genai python-dotenv pymupdf python-docx reportlab "psycopg[binary]"
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key

DB_HOST=localhost
DB_PORT=5432
DB_NAME=agent_joby
DB_USER=postgres
DB_PASSWORD=your_database_password
```

Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/).

Make sure `.env` is included in `.gitignore`. Never upload API keys or database credentials to GitHub.

### 5. Set up PostgreSQL

Create a PostgreSQL database named `agent_joby`.

The application expects three tables:

- `resumes`
- `jobs`
- `applications`

The tables should contain the columns used by the database operations in `database/db_operations.py`, including their IDs and the `created_at` timestamp for application history.

### 6. Run the application

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

## Usage

1. Upload your resume in PDF format.
2. Paste the job description.
3. Click **Analyze and Tailor Resume**.
4. Review the resume analysis and job matching report.
5. Allow the AI agents to generate and verify the tailored resume.
6. Download the approved resume as PDF or DOCX.
7. Access previously saved applications through Application History.

## Project Repository

GitHub: https://github.com/YadhuKrishna2001/Agent_Joby

## Author

**Yadhu Krishna**

GitHub: [YadhuKrishna2001](https://github.com/YadhuKrishna2001)

---

**Agent Joby – Making job-specific resume preparation smarter, faster, and more reliable with AI.**
