
import streamlit as st
import os
import re
import tempfile

from utils.pdf_reader import extract_text_from_pdf

from agents.resume_agent import analyze_resume
from agents.job_agent import analyze_job_description
from agents.job_matcher import match_resume_to_job
from agents.resume_tailor import tailor_resume
from agents.resume_reviewer import review_tailored_resume
from agents.resume_corrector import correct_tailored_resume

from agents.resume_exporter import (
    export_resume_to_docx,
    export_resume_to_pdf,
)

from database.db_operations import (
    save_resume,
    save_job,
    save_application,
    get_application_history,
)


# ============================================================
# HELPER FUNCTION: EXTRACT MATCH SCORE
# ============================================================

def extract_match_score(match_result):
    """Extract the overall match percentage from the report."""

    text = str(match_result)

    patterns = [
        r"OVERALL\s+MATCH[\s\S]{0,150}?(\d+(?:\.\d+)?)\s*%",
        r"MATCH\s+SCORE[\s\S]{0,150}?(\d+(?:\.\d+)?)\s*%",
        r"OVERALL\s+SCORE[\s\S]{0,150}?(\d+(?:\.\d+)?)\s*%",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            score = float(match.group(1))

            if 0 <= score <= 100:
                return score

    return None


# ============================================================
# HELPER FUNCTION: APPLICATION HISTORY
# ============================================================

def show_application_history():
    """Display saved applications and allow historical downloads."""

    st.header("📚 Application History")

    try:
        history = get_application_history()

        if not history:
            st.info(
                "No saved applications yet. "
                "Tailor and save your first resume to see it here."
            )
            return

        # Application history table
        history_table = []

        for application in history:
            history_table.append({
                "Application ID": application["application_id"],
                "Resume": application["file_name"],
                "Job Title": application["job_title"] or "Not provided",
                "Company": application["company_name"] or "Not provided",
                "Match Score": (
                    f'{application["match_score"]}%'
                    if application["match_score"] is not None
                    else "N/A"
                ),
                "Review Status": (
                    application["review_status"] or "Not available"
                ),
                "Created At": str(application["created_at"]),
            })

        st.dataframe(
            history_table,
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("View Saved Application")

        application_ids = [
            application["application_id"]
            for application in history
        ]

        selected_id = st.selectbox(
            "Select an application ID",
            application_ids,
            format_func=lambda app_id: f"Application #{app_id}",
            key="history_application_id",
        )

        selected_application = next(
            application
            for application in history
            if application["application_id"] == selected_id
        )

        st.write(f'**Original Resume:** {selected_application["file_name"]}')
        st.write(
            f'**Job Title:** '
            f'{selected_application["job_title"] or "Not provided"}'
        )
        st.write(
            f'**Company:** '
            f'{selected_application["company_name"] or "Not provided"}'
        )
        st.write(
            f'**Match Score:** '
            f'{selected_application["match_score"] if selected_application["match_score"] is not None else "N/A"}'
        )
        st.write(
            f'**Review Status:** '
            f'{selected_application["review_status"] or "Not available"}'
        )
        st.write(f'**Created At:** {selected_application["created_at"]}')

        with st.expander("💼 View Original Job Description"):
            st.text(
                selected_application["job_description"]
                or "No job description saved."
            )

        with st.expander("📄 View Previously Tailored Resume"):
            st.text(
                selected_application["tailored_resume"]
                or "No tailored resume was saved."
            )

        # Download only resumes that were saved and approved.
        saved_resume = selected_application["tailored_resume"]
        review_status = selected_application["review_status"]

        if saved_resume and review_status == "APPROVED":
            st.subheader("⬇️ Download This Saved Resume")

            download_col1, download_col2 = st.columns(2)

            # Use temporary files so historical downloads do not
            # overwrite the current workflow's exported files.
            with tempfile.TemporaryDirectory() as temp_dir:
                docx_path = os.path.join(
                    temp_dir,
                    f"application_{selected_id}.docx",
                )
                pdf_path = os.path.join(
                    temp_dir,
                    f"application_{selected_id}.pdf",
                )

                try:
                    export_resume_to_docx(saved_resume, docx_path)
                    export_resume_to_pdf(saved_resume, pdf_path)

                    with open(docx_path, "rb") as docx_file:
                        docx_data = docx_file.read()

                    with open(pdf_path, "rb") as pdf_file:
                        pdf_data = pdf_file.read()

                except Exception as error:
                    st.error(
                        "Could not prepare historical resume downloads."
                    )
                    st.caption(f"Error details: {error}")
                    return

            with download_col1:
                st.download_button(
                    label="📄 Download DOCX",
                    data=docx_data,
                    file_name=f"agent_joby_application_{selected_id}.docx",
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "wordprocessingml.document"
                    ),
                    key=f"history_docx_{selected_id}",
                    use_container_width=True,
                )

            with download_col2:
                st.download_button(
                    label="📕 Download PDF",
                    data=pdf_data,
                    file_name=f"agent_joby_application_{selected_id}.pdf",
                    mime="application/pdf",
                    key=f"history_pdf_{selected_id}",
                    use_container_width=True,
                )

        else:
            st.info(
                "Downloads are available only when a tailored resume "
                "was saved with APPROVED review status."
            )

    except Exception as error:
        st.error("Could not load application history.")
        st.caption(f"Error details: {error}")


# ============================================================
# STREAMLIT CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Agent Joby",
    page_icon="🤖",
    layout="wide",
)


# ============================================================
# HEADER
# ============================================================

st.title("🤖 Agent Joby")

st.subheader(
    "AI-Powered Resume and Job Matching Assistant"
)

st.write(
    "Upload your resume, enter a job description, "
    "and generate a reviewed and tailored resume."
)


# ============================================================
# APPLICATION HISTORY
# ============================================================

with st.expander("📚 Application History", expanded=False):
    show_application_history()


st.divider()


# ============================================================
# SIDEBAR: UPLOAD RESUME
# ============================================================

st.sidebar.header("📂 Upload Resume")

uploaded_resume = st.sidebar.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"],
)


# ============================================================
# JOB DESCRIPTION
# ============================================================

st.header("💼 Job Description")

job_description = st.text_area(
    "Paste the job description here:",
    height=300,
    placeholder="Paste the complete job description...",
)


# ============================================================
# RUN BUTTON
# ============================================================

if st.button("🚀 Analyze and Tailor Resume"):

    # INPUT VALIDATION
    if uploaded_resume is None:
        st.error("Please upload your resume PDF.")
        st.stop()

    if not job_description.strip():
        st.error("Please enter the job description.")
        st.stop()

    # READ RESUME
    with st.spinner("📄 Reading your resume..."):
        resume_path = "uploaded_resume.pdf"

        with open(resume_path, "wb") as file:
            file.write(uploaded_resume.getbuffer())

        resume_text = extract_text_from_pdf(resume_path)

    if not resume_text or not resume_text.strip():
        st.error("Could not extract text from the PDF.")
        st.stop()

    st.success("✅ Resume successfully read.")

    # RESUME ANALYSIS
    with st.spinner("🔍 Analyzing your resume..."):
        resume_analysis = analyze_resume(resume_text)

    st.success("✅ Resume analysis completed.")

    with st.expander("📄 Resume Analysis"):
        st.write(resume_analysis)

    # JOB DESCRIPTION ANALYSIS
    with st.spinner("💼 Analyzing the job description..."):
        job_analysis = analyze_job_description(job_description)

    st.success("✅ Job description analysis completed.")

    with st.expander("💼 Job Analysis"):
        st.write(job_analysis)

    # RESUME-JOB MATCHING
    with st.spinner("🎯 Matching your resume with the job..."):
        match_result = match_resume_to_job(
            resume_text,
            job_description,
        )

    st.success("✅ Resume matching completed.")

    st.subheader("🎯 Resume–Job Match")
    st.write(match_result)

    match_score = extract_match_score(match_result)

    if match_score is not None:
        st.metric("Overall Match Score", f"{match_score:g}%")
    else:
        st.info(
            "The overall match percentage could not be extracted "
            "automatically. The match report is still available above."
        )

    # INITIAL RESUME TAILORING
    with st.spinner("📝 Creating your tailored resume..."):
        tailored_resume = tailor_resume(
            resume_text,
            job_description,
        )

    if not tailored_resume:
        st.error("❌ Resume tailoring failed.")
        st.stop()

    st.success("✅ Initial tailored resume created.")

    with st.expander("📝 Initial Tailored Resume"):
        st.text(tailored_resume)

    # FIRST REVIEW
    with st.spinner("🔍 Reviewing the tailored resume for accuracy..."):
        review_result = review_tailored_resume(
            resume_text,
            tailored_resume,
            job_description,
        )

    st.subheader("🔍 Resume Review")
    st.json(review_result)

    approved = review_result.get("status") == "APPROVED"

    # AUTOMATIC CORRECTION LOOP
    MAX_CORRECTION_ATTEMPTS = 2
    corrected_resume = tailored_resume
    correction_success = False

    if not approved:
        st.warning(
            "⚠️ The reviewer found issues. "
            "Agent Joby will automatically correct the resume."
        )

        for attempt in range(MAX_CORRECTION_ATTEMPTS):
            st.info(
                f"🔧 Automatic correction attempt "
                f"{attempt + 1}/{MAX_CORRECTION_ATTEMPTS}"
            )

            with st.spinner(
                "🔧 Correcting unsupported or inaccurate claims..."
            ):
                corrected_resume = correct_tailored_resume(
                    resume_text,
                    corrected_resume,
                    review_result,
                    job_description,
                )

            if not corrected_resume:
                st.error("❌ Automatic correction failed.")
                break

            with st.expander(
                f"📝 Corrected Resume Attempt {attempt + 1}"
            ):
                st.text(corrected_resume)

            with st.spinner("🔍 Reviewing the corrected resume..."):
                review_result = review_tailored_resume(
                    resume_text,
                    corrected_resume,
                    job_description,
                )

            st.subheader(
                f"🔍 Review After Correction {attempt + 1}"
            )
            st.json(review_result)

            approved = review_result.get("status") == "APPROVED"

            if approved:
                correction_success = True
                st.success(
                    "✅ Corrected resume passed the accuracy review."
                )
                break

            st.warning("⚠️ The resume still needs correction.")

        if not correction_success:
            st.error(
                "❌ Agent Joby could not safely approve the resume "
                "after automatic correction."
            )
            st.warning(
                "The resume will NOT be exported because "
                "the reviewer could not verify it."
            )
            st.stop()

        tailored_resume = corrected_resume

    else:
        st.success(
            "✅ Resume passed the accuracy review "
            "without requiring correction."
        )

    # FINAL SAFETY CHECK
    if review_result.get("status") != "APPROVED":
        st.error("❌ Final resume was not approved.")
        st.stop()

    # SAVE APPLICATION TO POSTGRESQL
    st.subheader("🗄️ Saving Application")

    try:
        with st.spinner(
            "Saving resume, job description, and application..."
        ):
            resume_id = save_resume(
                uploaded_resume.name,
                resume_text,
            )

            job_id = save_job(
                None,
                None,
                job_description,
            )

            application_id = save_application(
                resume_id=resume_id,
                job_id=job_id,
                match_score=match_score,
                tailored_resume=tailored_resume,
                review_status=review_result.get("status"),
            )

        st.success(
            f"✅ Application saved successfully! "
            f"Application ID: {application_id}"
        )

        st.info(
            "Open Application History near the top of the page "
            "to view saved records. If the history is already open, "
            "collapse and reopen it to refresh the list."
        )

    except Exception:
        st.error(
            "⚠️ The resume passed review, but saving to PostgreSQL "
            "failed. You can still download your approved resume. "
            "Check the PyCharm terminal for details if needed."
        )

        import traceback
        traceback.print_exc()

    # FINAL TAILORED RESUME
    st.subheader("📄 Final Tailored Resume")
    st.text(tailored_resume)

    # EXPORT DOCX AND PDF
    docx_file = "tailored_resume.docx"
    pdf_file = "tailored_resume.pdf"

    try:
        with st.spinner("📄 Generating DOCX and PDF versions..."):
            export_resume_to_docx(
                tailored_resume,
                docx_file,
            )

            export_resume_to_pdf(
                tailored_resume,
                pdf_file,
            )

    except Exception as error:
        st.error(f"❌ Resume export failed: {error}")
        st.stop()

    # CHECK FILES
    docx_exists = os.path.exists(docx_file)
    pdf_exists = os.path.exists(pdf_file)

    if not docx_exists:
        st.error("❌ DOCX generation failed.")

    if not pdf_exists:
        st.error("❌ PDF generation failed.")

    if docx_exists and pdf_exists:
        st.success(
            "🎉 Both DOCX and PDF resumes were generated successfully!"
        )

    # DOWNLOAD BUTTONS
    st.subheader("⬇️ Download Your Resume")
    download_col1, download_col2 = st.columns(2)

    with download_col1:
        if docx_exists:
            with open(docx_file, "rb") as file:
                st.download_button(
                    label="📄 Download DOCX",
                    data=file,
                    file_name="tailored_resume.docx",
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "wordprocessingml.document"
                    ),
                    use_container_width=True,
                )

    with download_col2:
        if pdf_exists:
            with open(pdf_file, "rb") as file:
                st.download_button(
                    label="📕 Download PDF",
                    data=file,
                    file_name="tailored_resume.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

    # FINAL STATUS
    st.success(
        "✅ Agent Joby completed the workflow successfully."
    )
