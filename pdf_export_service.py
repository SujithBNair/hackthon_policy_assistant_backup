from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)

from datetime import datetime


def export_pdf(
    summary,
    recommendations,
    risks,
    comparison_stats
):

    filename = "policy_report.pdf"

    doc = SimpleDocTemplate(
        filename
    )

    styles = getSampleStyleSheet()

    content = []

    # -----------------------------------
    # Title
    # -----------------------------------

    content.append(
        Paragraph(
            "Policy Analyst AI",
            styles["Title"]
        )
    )

    content.append(
        Paragraph(
            datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            ),
            styles["Normal"]
        )
    )

    content.append(
        Spacer(1, 20)
    )

    # -----------------------------------
    # Executive Summary
    # -----------------------------------

    content.append(
        Paragraph(
            "Executive Summary",
            styles["Heading1"]
        )
    )

    content.append(
        Paragraph(
            summary,
            styles["BodyText"]
        )
    )

    content.append(
        Spacer(1, 15)
    )

    # -----------------------------------
    # Risk Analysis
    # -----------------------------------

    content.append(
        Paragraph(
            "Risk Analysis",
            styles["Heading1"]
        )
    )

    content.append(
        Paragraph(
            f"""
High Risk: {risks['high']}<br/>
Medium Risk: {risks['medium']}<br/>
Low Risk: {risks['low']}
""",
            styles["BodyText"]
        )
    )

    content.append(
        Spacer(1, 15)
    )

    # -----------------------------------
    # Comparison Statistics
    # -----------------------------------

    content.append(
        Paragraph(
            "Comparison Statistics",
            styles["Heading1"]
        )
    )

    content.append(
        Paragraph(
            f"""
Added Clauses: {comparison_stats['added']}<br/>
Modified Clauses: {comparison_stats['modified']}<br/>
Removed Clauses: {comparison_stats['removed']}<br/>
Unchanged Clauses: {comparison_stats['unchanged']}
""",
            styles["BodyText"]
        )
    )

    content.append(
        Spacer(1, 15)
    )

    # -----------------------------------
    # Recommendations
    # -----------------------------------

    content.append(
        PageBreak()
    )

    content.append(
        Paragraph(
            "Recommendations",
            styles["Heading1"]
        )
    )

    content.append(
        Paragraph(
            recommendations,
            styles["BodyText"]
        )
    )

    doc.build(
        content
    )

    return filename