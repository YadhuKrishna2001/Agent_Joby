import time

from config.gemini_config import client, MODEL_NAME


def match_resume_to_job(resume_text, job_description):

    prompt = f"""
You are Agent Joby, an AI resume-to-job matching agent.

Compare the candidate's resume with the job description.

Analyze ONLY information explicitly present in the resume and job description.
Do not invent skills, experience, projects, or qualifications.

Provide:

1. OVERALL MATCH
Give an estimated match percentage from 0 to 100 based on the requirements.

2. MATCHING SKILLS
List the job requirements that are clearly present in the resume.

3. MISSING SKILLS
List important requirements that are not clearly present in the resume.

4. MATCHING PROJECTS
Identify projects from the resume that are relevant to the job.

5. EXPERIENCE MATCH
Explain how education, projects, internships, and work experience relate to the job.

6. EDUCATION MATCH
Compare the job's education requirements with the candidate's education.

7. KEY STRENGTHS
List the strongest areas of alignment.

8. SKILL GAPS
List important areas that could be improved.

9. APPLICATION SUGGESTIONS
Give practical suggestions for improving the resume or preparing for the role.

Rules:
- Do not invent information.
- If something is unknown, write "Not mentioned".
- Keep the analysis clear and concise.

================ RESUME ================

{resume_text}

================ JOB DESCRIPTION ================

{job_description}
"""

    for attempt in range(3):

        try:

            print(f"\nGemini attempt {attempt + 1}/3...")

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text

        except Exception as error:

            print(f"Gemini request failed: {error}")

            if attempt < 2:
                print("Retrying in 10 seconds...")
                time.sleep(10)

            else:
                return "Gemini is currently unavailable after 3 attempts. Please try again later."
