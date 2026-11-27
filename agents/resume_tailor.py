import time

from config.gemini_config import client, MODEL_NAME


def tailor_resume(resume_text, job_description):

    prompt = f"""
You are an expert ATS resume writer.

Create a tailored resume using the candidate's original resume
and the provided job description.

STRICT RULES:
1. Do not invent skills, experience, projects, certifications, or achievements.
2. Use only information available in the original resume.
3. Do not claim production experience unless explicitly mentioned.
4. Preserve education and dates accurately.
5. Use job-related keywords only when supported by the resume.
6. Keep the resume professional and ATS-friendly.
7. Do not include ATS keyword analysis or internal notes.

ORIGINAL RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Generate the tailored resume with these sections:

NAME AND CONTACT INFORMATION

PROFESSIONAL SUMMARY

TECHNICAL SKILLS

PROJECTS

WORK EXPERIENCE

EDUCATION

CERTIFICATIONS
"""

    max_attempts = 3

    for attempt in range(1, max_attempts + 1):

        try:
            print(
                f"Gemini attempt {attempt}/{max_attempts}..."
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            result = response.text

            if result and result.strip():
                return result.strip()

            print("Gemini returned an empty response.")

        except Exception as error:

            print(
                f"Gemini request failed: {error}"
            )

            if attempt < max_attempts:
                print("Retrying in 10 seconds...")
                time.sleep(10)

    print(
        "Resume tailoring failed after all attempts."
    )

    return None
