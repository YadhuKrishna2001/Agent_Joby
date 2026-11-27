import time

from config.gemini_config import client, MODEL_NAME


def analyze_job_description(job_description):

    prompt = f"""
You are Agent Joby, an AI job description analyzer.

Analyze the following job description.

Extract:
1. Job title
2. Company name
3. Required technical skills
4. Preferred skills
5. Main responsibilities
6. Education requirements
7. Experience requirements
8. Important keywords
9. Important constraints

Rules:
- Do not invent information.
- If something is missing, write "Not mentioned".
- Use clear and organized headings.

JOB DESCRIPTION:
{job_description}
"""

    for attempt in range(3):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text

        except Exception as error:

            print(f"Attempt {attempt + 1} failed: {error}")

            if attempt < 2:
                print("Retrying in 10 seconds...")
                time.sleep(10)

            else:
                return "Gemini is currently unavailable. Please try again later."
