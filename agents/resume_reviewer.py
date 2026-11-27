import time
import json
import re

from config.gemini_config import client, MODEL_NAME


def _claim_exists_in_resume(claim, resume_text):
    """
    Deterministic check to verify whether a claimed
    technology or skill appears in a resume.
    """

    if not claim or not resume_text:
        return False

    claim = claim.strip()

    pattern = r"\b" + re.escape(claim) + r"\b"

    return bool(
        re.search(
            pattern,
            resume_text,
            flags=re.IGNORECASE
        )
    )


def _find_unsupported_skills(
    original_resume,
    tailored_resume
):
    """
    Finds skills/technologies that appear in the tailored
    resume but do not appear in the original resume.

    This is a deterministic safety check.
    """

    common_skills = [
        "Python",
        "SQL",
        "Java",
        "JavaScript",
        "HTML",
        "CSS",
        "Spring Boot",
        "MySQL",
        "SQLite",
        "scikit-learn",
        "pandas",
        "NumPy",
        "TensorFlow",
        "Keras",
        "OpenCV",
        "PyTorch",
        "CrewAI",
        "Groq",
        "OpenAI",
        "Llama 3.3",
        "sentence-transformers",
        "prompt engineering",
        "FastAPI",
        "Django",
        "React",
        "AWS",
        "Azure",
        "GCP",
        "Docker",
        "Kubernetes",
        "RAG",
        "LangChain",
        "XGBoost",
        "MLflow",
        "Spark",
    ]

    unsupported = []

    for skill in common_skills:

        appears_in_tailored = _claim_exists_in_resume(
            skill,
            tailored_resume
        )

        appears_in_original = _claim_exists_in_resume(
            skill,
            original_resume
        )

        if appears_in_tailored and not appears_in_original:

            unsupported.append(skill)

    return unsupported


def _validate_review(
    review,
    original_resume,
    tailored_resume
):
    """
    Deterministic validation layer.

    Prevents Gemini from approving skills that appear
    in the tailored resume but are not supported by
    the original resume.
    """

    # ==========================================
    # DETERMINISTIC SKILL VALIDATION
    # ==========================================

    unsupported_skills = _find_unsupported_skills(
        original_resume,
        tailored_resume
    )

    if unsupported_skills:

        review["status"] = "NEEDS REVIEW"
        review["factual_accuracy"] = "FAIL"

        existing_claims = review.get(
            "unsupported_claims",
            []
        )

        for skill in unsupported_skills:

            if skill not in existing_claims:

                existing_claims.append(skill)

        review["unsupported_claims"] = existing_claims

        recommended_changes = review.get(
            "recommended_changes",
            []
        )

        for skill in unsupported_skills:

            message = (
                f"Remove unsupported skill: {skill}"
            )

            if message not in recommended_changes:

                recommended_changes.append(message)

        review["recommended_changes"] = (
            recommended_changes
        )

    # ==========================================
    # GEMINI UNSUPPORTED-CLAIM VALIDATION
    # ==========================================

    unsupported_claims = review.get(
        "unsupported_claims",
        []
    )

    verified_unsupported = []

    for claim in unsupported_claims:

        if _claim_exists_in_resume(
            claim,
            tailored_resume
        ):

            verified_unsupported.append(claim)

    review["unsupported_claims"] = verified_unsupported

    # ==========================================
    # FINAL STATUS VALIDATION
    # ==========================================

    if not verified_unsupported:

        # Only automatically approve when the
        # deterministic skill check also found
        # no unsupported skills.

        if not unsupported_skills:

            review["unsupported_claims"] = []

            if review.get("status") == "NEEDS REVIEW":

                # Check whether there are other
                # real problems.

                other_problems = (
                    review.get("needs_verification", [])
                    or review.get("recommended_changes", [])
                )

                if not other_problems:

                    review["status"] = "APPROVED"
                    review["factual_accuracy"] = "PASS"

    return review


def review_tailored_resume(
    original_resume,
    tailored_resume,
    job_description
):
    """
    Reviews a tailored resume and returns structured JSON.

    The original resume is the source of truth.
    """

    prompt = f"""
You are Agent Joby's Resume Reviewer Agent.

Your job is to review a tailored resume before it is given to the user.

IMPORTANT:

The ORIGINAL RESUME is the source of truth.

The entire original resume must be considered as evidence.

CRITICAL RULE:

Only report a claim as UNSUPPORTED if that claim ACTUALLY
APPEARS IN THE TAILORED RESUME.

Do NOT report a job-description requirement merely because it
is missing from the original resume.

For example:

Job description:
RAG, AWS, FastAPI, PyTorch

Tailored resume:
Python, SQL, LLM applications

Then RAG, AWS, FastAPI and PyTorch are NOT unsupported claims.

They are simply missing skills.

They must NOT appear in "unsupported_claims".

Only report them if the tailored resume actually says:
- RAG
- AWS
- FastAPI
- PyTorch

Search the entire tailored resume before reporting a claim.

Check the tailored resume for:

- Unsupported skills
- Unsupported technologies
- Unsupported projects
- Unsupported work experience
- Unsupported certifications
- Unsupported education
- Invented achievements
- Invented metrics
- Invented responsibilities
- Incorrect dates
- Incorrect job titles
- False production/deployment claims

For every unsupported claim:

1. Confirm it actually appears in the tailored resume.
2. Confirm it has no supporting evidence in the original resume.
3. Only then add it to unsupported_claims.

Also evaluate:

- Job alignment
- Relevant experience
- Relevant projects
- ATS keywords
- Evidence-backed keywords

IMPORTANT:

Missing job requirements are NOT errors.

For example, if the job requires:

RAG
AWS
PyTorch

and the candidate does not have them, the resume can still be
APPROVED if the tailored resume does not falsely claim them.

Return ONLY valid JSON.

Do NOT use markdown.
Do NOT use ```json.
Do NOT add explanations outside JSON.

Use exactly:

{{
    "status": "APPROVED",
    "factual_accuracy": "PASS",
    "unsupported_claims": [],
    "needs_verification": [],
    "confirmed_skills": [],
    "project_check": "PASS",
    "experience_check": "PASS",
    "education_certification_check": "PASS",
    "job_alignment": "Good",
    "recommended_changes": []
}}

Use:

"status": "NEEDS REVIEW"

only when an actual problem exists in the tailored resume.

===== ORIGINAL RESUME =====

{original_resume}

===== TAILORED RESUME =====

{tailored_resume}

===== JOB DESCRIPTION =====

{job_description}
"""

    for attempt in range(3):

        try:

            print(
                f"\nGemini reviewer attempt "
                f"{attempt + 1}/3..."
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            raw_response = response.text.strip()

            # ==========================================
            # REMOVE ACCIDENTAL MARKDOWN FENCES
            # ==========================================

            if raw_response.startswith("```json"):

                raw_response = raw_response[7:]

            elif raw_response.startswith("```"):

                raw_response = raw_response[3:]

            if raw_response.endswith("```"):

                raw_response = raw_response[:-3]

            raw_response = raw_response.strip()

            # ==========================================
            # PARSE JSON
            # ==========================================

            review = json.loads(raw_response)

            # ==========================================
            # REQUIRED FIELDS
            # ==========================================

            required_fields = [
                "status",
                "factual_accuracy",
                "unsupported_claims",
                "needs_verification",
                "confirmed_skills",
                "project_check",
                "experience_check",
                "education_certification_check",
                "job_alignment",
                "recommended_changes"
            ]

            for field in required_fields:

                if field not in review:

                    raise ValueError(
                        f"Missing reviewer field: {field}"
                    )

            # ==========================================
            # VALIDATE STATUS
            # ==========================================

            if review["status"] not in [
                "APPROVED",
                "NEEDS REVIEW"
            ]:

                raise ValueError(
                    f"Invalid reviewer status: "
                    f"{review['status']}"
                )

            # ==========================================
            # DETERMINISTIC VALIDATION
            # ==========================================

            review = _validate_review(
                review,
                original_resume,
                tailored_resume
            )

            return review

        except json.JSONDecodeError as error:

            print(
                f"Invalid JSON from reviewer: {error}"
            )

            if attempt < 2:

                print("Retrying in 10 seconds...")
                time.sleep(10)

            else:

                return {
                    "status": "NEEDS REVIEW",
                    "factual_accuracy": "NEEDS REVIEW",
                    "unsupported_claims": [
                        "Reviewer returned invalid JSON."
                    ],
                    "needs_verification": [],
                    "confirmed_skills": [],
                    "project_check": "NEEDS REVIEW",
                    "experience_check": "NEEDS REVIEW",
                    "education_certification_check": "NEEDS REVIEW",
                    "job_alignment": "Unknown",
                    "recommended_changes": [
                        "Run the reviewer again."
                    ]
                }

        except Exception as error:

            print(
                f"Resume reviewer failed: {error}"
            )

            if attempt < 2:

                print("Retrying in 10 seconds...")
                time.sleep(10)

            else:

                return {
                    "status": "NEEDS REVIEW",
                    "factual_accuracy": "NEEDS REVIEW",
                    "unsupported_claims": [
                        "Reviewer failed."
                    ],
                    "needs_verification": [],
                    "confirmed_skills": [],
                    "project_check": "NEEDS REVIEW",
                    "confirmed_skills": [],
                    "project_check": "NEEDS REVIEW",
                    "experience_check": "NEEDS REVIEW",
                    "education_certification_check": "NEEDS REVIEW",
                    "job_alignment": "Unknown",
                    "recommended_changes": [
                        "Run the reviewer again."
                    ]
                }