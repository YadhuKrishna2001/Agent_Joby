from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.colors import blue


LINKEDIN_URL = "https://www.linkedin.com/in/yadhu-krishna-k-/"
GITHUB_URL = "https://github.com/YadhuKrishna2001"
PORTFOLIO_URL = "https://yadhukrishna2001.github.io/Curriculum_vitae/"


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True
    )

    hyperlink = paragraph._element.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}hyperlink",
        {"{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id": r_id}
    )

    new_run = paragraph._element.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r",
        {}
    )

    properties = paragraph._element.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr",
        {}
    )

    color = paragraph._element.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}color",
        {"{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val": "0563C1"}
    )

    underline = paragraph._element.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}u",
        {"{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val": "single"}
    )

    properties.append(color)
    properties.append(underline)
    new_run.append(properties)

    text_element = paragraph._element.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t",
        {}
    )
    text_element.text = text

    new_run.append(text_element)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def export_resume_to_docx(resume_content, output_file):

    document = Document()

    section = document.sections[0]
    section.top_margin = Inches(0.6)
    section.bottom_margin = Inches(0.6)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    document.styles["Normal"].font.name = "Arial"
    document.styles["Normal"].font.size = Pt(10)

    # Name
    name = document.add_paragraph()
    name.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = name.add_run("YADHU KRISHNA K")
    run.bold = True
    run.font.size = Pt(16)

    # Clickable links
    links = document.add_paragraph()
    links.alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_hyperlink(links, "LinkedIn", LINKEDIN_URL)
    links.add_run(" | ")
    add_hyperlink(links, "GitHub", GITHUB_URL)
    links.add_run(" | ")
    add_hyperlink(links, "Portfolio", PORTFOLIO_URL)

    skip_section = False

    for line in resume_content.split("\n"):

        line = line.strip()

        if not line or line == "---":
            continue

        if any(
            section_name in line.upper()
            for section_name in [
                "ATS KEYWORDS USED",
                "KEYWORDS NOT USED",
                "FACTUAL VERIFICATION"
            ]
        ):
            skip_section = True

        if skip_section:
            continue

        line = line.replace("**", "").replace("__", "")

        if line.startswith("#"):
            heading = line.replace("#", "").strip()

            paragraph = document.add_paragraph()
            run = paragraph.add_run(heading)
            run.bold = True
            run.font.size = Pt(12)

        elif line.startswith(("•", "", "*", "-")):
            text = line.lstrip("•*- ").strip()
            document.add_paragraph(text, style="List Bullet")

        else:
            document.add_paragraph(line)

    document.save(output_file)

    print(f"DOCX resume exported successfully: {output_file}")


def export_resume_to_pdf(resume_content, output_file):

    document = SimpleDocTemplate(
        output_file,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    title_style.alignment = TA_CENTER
    title_style.fontSize = 16

    normal_style = styles["BodyText"]
    normal_style.fontSize = 9
    normal_style.leading = 12

    heading_style = styles["Heading2"]
    heading_style.fontSize = 11
    heading_style.spaceBefore = 8
    heading_style.spaceAfter = 4

    story = []

    story.append(Paragraph("YADHU KRISHNA K", title_style))

    links = (
        f'<link href="{LINKEDIN_URL}" color="blue">LinkedIn</link> | '
        f'<link href="{GITHUB_URL}" color="blue">GitHub</link> | '
        f'<link href="{PORTFOLIO_URL}" color="blue">Portfolio</link>'
    )

    story.append(Paragraph(links, normal_style))
    story.append(Spacer(1, 10))

    skip_section = False

    for line in resume_content.split("\n"):

        line = line.strip()

        if not line or line == "---":
            continue

        if any(
            section_name in line.upper()
            for section_name in [
                "ATS KEYWORDS USED",
                "KEYWORDS NOT USED",
                "FACTUAL VERIFICATION"
            ]
        ):
            skip_section = True

        if skip_section:
            continue

        line = line.replace("**", "").replace("__", "")

        if line.startswith("#"):
            heading = line.replace("#", "").strip()
            story.append(Paragraph(heading, heading_style))

        elif line.startswith(("•", "", "*", "-")):
            text = line.lstrip("•*- ").strip()
            story.append(Paragraph(f"• {text}", normal_style))

        else:
            story.append(Paragraph(line, normal_style))

    document.build(story)

    print(f"PDF resume exported successfully: {output_file}")