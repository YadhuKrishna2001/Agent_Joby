from config.gemini_config import client, MODEL_NAME


def analyze_resume(resume_text):

    prompt = f"""
You are Agent Joby, an AI resume analyzer.

Analyze the following resume.

Extract and explain:

1. Candidate name
2. Education
3. Technical skills
4. Projects
5. Work experience
6. Certifications
7. Suitable AI/ML job roles

Give the output in a clear and organized format.

Do not invent any information.

RESUME:
{resume_text}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text

