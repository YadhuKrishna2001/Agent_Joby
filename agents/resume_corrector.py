import time

from config.gemini_config import client, MODEL_NAME


def correct_tailored_resume(
    original_resume,
    tailored_resume,
    review_result,
    job_description
):
    """
    Corrects a tailored resume using structured reviewer feedback.
    """

    prompt = f"""
You are Agent Joby's Resume Correction Agent.

Your job is to correct a tailored resume after the Resume Reviewer
has identified unsupported or inaccurate claims.

IMPORTANT:

The ORIGINAL RESUME is the source of truth.

You must preserve factual accuracy.

Remove unsupported claims identified by the reviewer.

Do NOT invent:
- skills
- technologies
- projects
- work experience
- certifications
- education
- achievements
- metrics
- responsibilities
- dates
- job titles

Do NOT add technologies just because they appear in the job description.

If an unsupported technology is identified by the reviewer,
remove it from the tailored resume.

If useful, replace unsupported information with supported information
from the original resume.

Make the minimum necessary changes.

Preserve the existing resume structure.

Keep the resume ATS-friendly.

Return ONLY the corrected resume text.

Do NOT return JSON.
Do NOT return explanations.
Do NOT mention the correction process.

===== ORIGINAL RESUME =====

{original_resume}

===== CURRENT TAILORED RESUME =====

{tailored_resume}

===== STRUCTURED REVIEW =====

{review_result}

===== JOB DESCRIPTION =====

{job_description}

Now produce the corrected tailored resume.
"""

    for attempt in range(3):

        try:

            print(
                f"\nGemini correction attempt "
                f"{attempt + 1}/3..."
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            corrected_resume = response.text.strip()

            if not corrected_resume:

                raise ValueError(
                    "Gemini returned an empty resume."
                )

            return corrected_resume

        except Exception as error:

            print(
                f"Gemini correction failed: {error}"
            )

            if attempt < 2:

                print("Retrying in 10 seconds...")
                time.sleep(10)

            else:

                return None