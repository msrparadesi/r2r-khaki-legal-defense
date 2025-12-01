"""Certificate of Innocence PDF generator for PawLegal system."""

import io
import uuid
from datetime import datetime
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Frame

from strands import tool


def generate_case_number() -> str:
    """Generate a unique case number for a legal case.
    
    Format: PAW-YYYY-XXXXXXXX where YYYY is the year and X is a hex string.
    
    Returns:
        A unique case number string.
    """
    year = datetime.now().year
    unique_id = uuid.uuid4().hex[:8].upper()
    return f"PAW-{year}-{unique_id}"


def draw_decorative_border(c: canvas.Canvas, width: float, height: float) -> None:
    """Draw a decorative double-line border on the certificate.
    
    Args:
        c: The ReportLab canvas to draw on.
        width: Page width in points.
        height: Page height in points.
    """
    # Outer border
    c.setStrokeColor(colors.darkgoldenrod)
    c.setLineWidth(3)
    margin = 0.5 * inch
    c.rect(margin, margin, width - 2 * margin, height - 2 * margin)
    
    # Inner border
    c.setLineWidth(1)
    inner_margin = 0.7 * inch
    c.rect(inner_margin, inner_margin, width - 2 * inner_margin, height - 2 * inner_margin)
    
    # Corner decorations (simple flourishes)
    c.setLineWidth(2)
    corner_size = 0.3 * inch
    corners = [
        (margin + 0.1 * inch, margin + 0.1 * inch),  # Bottom-left
        (width - margin - 0.1 * inch, margin + 0.1 * inch),  # Bottom-right
        (margin + 0.1 * inch, height - margin - 0.1 * inch),  # Top-left
        (width - margin - 0.1 * inch, height - margin - 0.1 * inch),  # Top-right
    ]
    
    for x, y in corners:
        # Draw small corner flourish
        c.circle(x, y, corner_size / 4, fill=0)



def create_certificate_pdf(
    pet_name: Optional[str],
    case_number: str,
    verdict_ruling: str,
    verdict_summary: str,
    case_date: Optional[datetime] = None
) -> bytes:
    """Create a Certificate of Innocence PDF.
    
    Args:
        pet_name: Name of the exonerated pet (optional).
        case_number: Unique case identifier.
        verdict_ruling: The verdict ruling (innocent, justified, etc.).
        verdict_summary: Summary of the verdict reasoning.
        case_date: Date of the case (defaults to now).
    
    Returns:
        PDF file as bytes.
    """
    if case_date is None:
        case_date = datetime.now()
    
    # Create PDF buffer
    buffer = io.BytesIO()
    width, height = letter
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Draw decorative border
    draw_decorative_border(c, width, height)
    
    # Header - "Certificate of Innocence" or "Certificate of Justified Action"
    c.setFillColor(colors.darkgoldenrod)
    if verdict_ruling == "justified":
        title = "Certificate of Justified Action"
    else:
        title = "Certificate of Innocence"
    
    c.setFont("Times-Bold", 28)
    c.drawCentredString(width / 2, height - 1.5 * inch, title)
    
    # Decorative line under title
    c.setStrokeColor(colors.darkgoldenrod)
    c.setLineWidth(2)
    c.line(1.5 * inch, height - 1.7 * inch, width - 1.5 * inch, height - 1.7 * inch)
    
    # "This is to certify that" text
    c.setFillColor(colors.black)
    c.setFont("Times-Italic", 14)
    c.drawCentredString(width / 2, height - 2.3 * inch, "This is to certify that")
    
    # Pet name (or "The Accused" if no name provided)
    display_name = pet_name if pet_name else "The Accused"
    c.setFont("Times-Bold", 24)
    c.setFillColor(colors.darkblue)
    c.drawCentredString(width / 2, height - 2.8 * inch, display_name)
    
    # Verdict statement
    c.setFillColor(colors.black)
    c.setFont("Times-Roman", 12)
    
    if verdict_ruling == "innocent":
        verdict_text = "has been found COMPLETELY INNOCENT of all charges"
    elif verdict_ruling == "justified":
        verdict_text = "has been found to have acted with COMPLETE JUSTIFICATION"
    else:
        verdict_text = "has been granted clemency with mitigating circumstances"
    
    c.drawCentredString(width / 2, height - 3.3 * inch, verdict_text)
    c.drawCentredString(width / 2, height - 3.5 * inch, "in the matter of alleged household destruction.")
    
    # Case details box
    c.setStrokeColor(colors.gray)
    c.setLineWidth(0.5)
    box_top = height - 4 * inch
    box_height = 1.5 * inch
    c.rect(1.2 * inch, box_top - box_height, width - 2.4 * inch, box_height)
    
    # Case number and date
    c.setFont("Times-Bold", 10)
    c.drawString(1.4 * inch, box_top - 0.3 * inch, f"Case Number: {case_number}")
    c.drawString(1.4 * inch, box_top - 0.5 * inch, f"Date: {case_date.strftime('%B %d, %Y')}")
    
    # Verdict summary (truncated if too long)
    c.setFont("Times-Italic", 9)
    summary_text = verdict_summary[:200] + "..." if len(verdict_summary) > 200 else verdict_summary
    
    # Wrap summary text
    styles = getSampleStyleSheet()
    summary_style = ParagraphStyle(
        'Summary',
        parent=styles['Normal'],
        fontSize=9,
        fontName='Times-Italic',
        alignment=TA_JUSTIFY,
        leading=11
    )
    summary_para = Paragraph(f"<i>{summary_text}</i>", summary_style)
    frame = Frame(
        1.4 * inch, 
        box_top - box_height + 0.1 * inch, 
        width - 2.8 * inch, 
        box_height - 0.6 * inch,
        showBoundary=0
    )
    frame.addFromList([summary_para], c)
    
    # Official seal placeholder (circle with text)
    seal_x = width / 2
    seal_y = height - 6.5 * inch
    c.setStrokeColor(colors.darkgoldenrod)
    c.setLineWidth(2)
    c.circle(seal_x, seal_y, 0.6 * inch, fill=0)
    c.circle(seal_x, seal_y, 0.5 * inch, fill=0)
    c.setFont("Times-Bold", 8)
    c.setFillColor(colors.darkgoldenrod)
    c.drawCentredString(seal_x, seal_y + 0.15 * inch, "PAWLEGAL")
    c.drawCentredString(seal_x, seal_y, "COURT")
    c.drawCentredString(seal_x, seal_y - 0.15 * inch, "SEAL")
    
    # Signature line
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)
    sig_y = height - 8 * inch
    c.line(1.5 * inch, sig_y, 3.5 * inch, sig_y)
    c.line(width - 3.5 * inch, sig_y, width - 1.5 * inch, sig_y)
    
    c.setFont("Times-Roman", 10)
    c.setFillColor(colors.black)
    c.drawCentredString(2.5 * inch, sig_y - 0.2 * inch, "Presiding Judge")
    c.drawCentredString(width - 2.5 * inch, sig_y - 0.2 * inch, "Court Clerk")
    
    # Footer
    c.setFont("Times-Italic", 8)
    c.setFillColor(colors.gray)
    c.drawCentredString(width / 2, 0.8 * inch, "This certificate is issued by the PawLegal Court of Pet Justice")
    c.drawCentredString(width / 2, 0.6 * inch, "and serves as official documentation of the verdict rendered.")
    
    # Finalize PDF
    c.save()
    buffer.seek(0)
    return buffer.read()


@tool
def generate_certificate(
    pet_name: str,
    verdict: dict,
    case_summary: str
) -> dict:
    """Generate a Certificate of Innocence PDF for an exonerated pet.
    
    This tool creates an official-looking certificate document when a pet
    has been found innocent or justified in their actions.
    
    Args:
        pet_name: Name of the exonerated pet (can be empty string if unknown).
        verdict: The judge's verdict containing ruling, reasoning, etc.
        case_summary: Brief summary of the case for the certificate.
    
    Returns:
        Dictionary with certificate_pdf (base64), case_number, and success status.
    """
    import base64
    
    # Extract verdict details
    ruling = verdict.get("ruling", "innocent")
    reasoning = verdict.get("reasoning", case_summary)
    certificate_eligible = verdict.get("certificate_eligible", True)
    
    # Only generate certificate for favorable verdicts
    if ruling == "guilty_mitigated" and not certificate_eligible:
        return {
            "success": False,
            "error": "Certificate not generated for unfavorable verdict",
            "case_number": None,
            "certificate_pdf": None
        }
    
    # Generate unique case number
    case_number = generate_case_number()
    
    try:
        # Create the PDF
        pdf_bytes = create_certificate_pdf(
            pet_name=pet_name if pet_name else None,
            case_number=case_number,
            verdict_ruling=ruling,
            verdict_summary=reasoning
        )
        
        # Encode as base64 for transport
        pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
        
        return {
            "success": True,
            "case_number": case_number,
            "certificate_pdf": pdf_base64,
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Certificate generation failed: {str(e)}",
            "case_number": case_number,
            "certificate_pdf": None
        }
