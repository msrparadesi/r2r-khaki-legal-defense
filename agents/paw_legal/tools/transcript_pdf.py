"""Formal PDF Transcript Generator for PawLegal system.

Generates professional legal document PDFs with proper styling,
letterhead, and court formatting.
"""

import io
from datetime import datetime
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Frame, Spacer

try:
    from ..models import (
        CaseResult,
        EvidenceReport,
        ProsecutionBrief,
        DefenseBrief,
        BlameRedirection,
        PrecedentCase,
        Verdict,
    )
except ImportError:
    from models import (
        CaseResult,
        EvidenceReport,
        ProsecutionBrief,
        DefenseBrief,
        BlameRedirection,
        PrecedentCase,
        Verdict,
    )


# Legal document styling constants
COURT_NAME = "PAWLEGAL PET COURT OF JUSTICE"
COURT_ADDRESS = "123 Furry Lane, Pet City, PC 12345"
COURT_PHONE = "(555) PAW-LEGAL"

# Colors
HEADER_COLOR = colors.HexColor("#1a365d")  # Dark blue
SEAL_COLOR = colors.HexColor("#8B4513")  # Saddle brown
RULE_COLOR = colors.HexColor("#2c5282")  # Medium blue
TEXT_COLOR = colors.black

# Font sizes
TITLE_SIZE = 16
SECTION_HEADER_SIZE = 12
BODY_SIZE = 10
FOOTER_SIZE = 8

# Margins
TOP_MARGIN = 0.75 * inch
BOTTOM_MARGIN = 0.75 * inch
LEFT_MARGIN = 1 * inch
RIGHT_MARGIN = 1 * inch


class TranscriptPDFGenerator:
    """Generates formal PDF transcripts of court proceedings."""
    
    def __init__(self):
        """Initialize the PDF generator with styles."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.paragraph_counter = 0
    
    def _setup_custom_styles(self) -> None:
        """Set up custom paragraph styles for legal documents."""
        # Section header style
        self.styles.add(ParagraphStyle(
            'SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=SECTION_HEADER_SIZE,
            fontName='Times-Bold',
            textColor=HEADER_COLOR,
            spaceAfter=6,
            spaceBefore=12,
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            'LegalBody',
            parent=self.styles['Normal'],
            fontSize=BODY_SIZE,
            fontName='Times-Roman',
            alignment=TA_JUSTIFY,
            leading=14,
            spaceAfter=6,
        ))
        
        # Numbered paragraph style
        self.styles.add(ParagraphStyle(
            'NumberedParagraph',
            parent=self.styles['Normal'],
            fontSize=BODY_SIZE,
            fontName='Times-Roman',
            alignment=TA_JUSTIFY,
            leading=14,
            leftIndent=0.5 * inch,
            spaceAfter=6,
        ))
        
        # Quote/statement style
        self.styles.add(ParagraphStyle(
            'Quote',
            parent=self.styles['Normal'],
            fontSize=BODY_SIZE,
            fontName='Times-Italic',
            alignment=TA_JUSTIFY,
            leading=14,
            leftIndent=0.5 * inch,
            rightIndent=0.5 * inch,
            spaceAfter=6,
        ))

    def generate_transcript_pdf(
        self,
        case_result: CaseResult,
        include_certificate: bool = True
    ) -> bytes:
        """Generate a formal PDF transcript of court proceedings.
        
        Args:
            case_result: Complete case result with all proceedings data.
            include_certificate: Whether to append certificate for eligible verdicts.
        
        Returns:
            PDF file as bytes.
        """
        self.paragraph_counter = 0
        
        # Create PDF buffer
        buffer = io.BytesIO()
        width, height = letter
        c = canvas.Canvas(buffer, pagesize=letter)
        
        # Track current Y position
        self.current_y = height - TOP_MARGIN
        self.page_width = width
        self.page_height = height
        self.canvas = c
        
        # Page 1: Letterhead and case header
        self._add_letterhead(c, width, height)
        self._add_case_header(c, case_result)
        
        # Evidence section
        self._add_section_header("I. EVIDENCE ANALYSIS")
        self._add_evidence_section(case_result.evidence_report)
        
        # Check if we need a new page
        if self.current_y < 3 * inch:
            self._new_page(c)
        
        # Prosecution section
        self._add_section_header("II. PROSECUTION ARGUMENTS")
        self._add_prosecution_section(case_result.prosecution_brief)
        
        # Check if we need a new page
        if self.current_y < 3 * inch:
            self._new_page(c)
        
        # Defense section
        self._add_section_header("III. DEFENSE ARGUMENTS")
        self._add_defense_section(case_result.defense_brief)
        
        # Check if we need a new page
        if self.current_y < 3 * inch:
            self._new_page(c)
        
        # Verdict section
        self._add_section_header("IV. VERDICT AND JUDGMENT")
        self._add_verdict_section(case_result.verdict)
        
        # Signature block
        self._add_signature_block(c, case_result.timestamp)
        
        # Add footer to current page
        self._add_footer(c, case_result.case_number)
        
        # Conditionally append certificate
        if include_certificate and case_result.verdict.certificate_eligible:
            ruling = case_result.verdict.ruling
            if ruling in ("innocent", "justified"):
                self._append_certificate(c, case_result)
        
        # Finalize PDF
        c.save()
        buffer.seek(0)
        return buffer.read()
    
    def _new_page(self, c: canvas.Canvas) -> None:
        """Start a new page with header."""
        c.showPage()
        self.current_y = self.page_height - TOP_MARGIN
        # Add minimal header on continuation pages
        c.setFont("Times-Bold", 10)
        c.setFillColor(HEADER_COLOR)
        c.drawString(LEFT_MARGIN, self.current_y, COURT_NAME)
        c.drawRightString(self.page_width - RIGHT_MARGIN, self.current_y, "TRANSCRIPT (CONTINUED)")
        self.current_y -= 0.3 * inch
        c.setStrokeColor(RULE_COLOR)
        c.setLineWidth(0.5)
        c.line(LEFT_MARGIN, self.current_y, self.page_width - RIGHT_MARGIN, self.current_y)
        self.current_y -= 0.3 * inch

    def _add_letterhead(self, c: canvas.Canvas, width: float, height: float) -> None:
        """Add court letterhead and seal to the document.
        
        Args:
            c: The ReportLab canvas.
            width: Page width in points.
            height: Page height in points.
        """
        # Draw court seal (circular emblem)
        seal_x = LEFT_MARGIN + 0.5 * inch
        seal_y = height - TOP_MARGIN - 0.3 * inch
        self._draw_court_seal(c, seal_x, seal_y, 0.4 * inch)
        
        # Court name header
        c.setFont("Times-Bold", 14)
        c.setFillColor(HEADER_COLOR)
        c.drawCentredString(width / 2, height - TOP_MARGIN, COURT_NAME)
        
        # Court address
        c.setFont("Times-Roman", 9)
        c.setFillColor(TEXT_COLOR)
        c.drawCentredString(width / 2, height - TOP_MARGIN - 0.2 * inch, COURT_ADDRESS)
        c.drawCentredString(width / 2, height - TOP_MARGIN - 0.35 * inch, COURT_PHONE)
        
        # Horizontal rule separator
        self.current_y = height - TOP_MARGIN - 0.6 * inch
        c.setStrokeColor(RULE_COLOR)
        c.setLineWidth(2)
        c.line(LEFT_MARGIN, self.current_y, width - RIGHT_MARGIN, self.current_y)
        
        # Double line effect
        c.setLineWidth(0.5)
        c.line(LEFT_MARGIN, self.current_y - 3, width - RIGHT_MARGIN, self.current_y - 3)
        
        self.current_y -= 0.4 * inch
    
    def _draw_court_seal(self, c: canvas.Canvas, x: float, y: float, radius: float) -> None:
        """Draw the PawLegal court seal graphic.
        
        Args:
            c: The ReportLab canvas.
            x: Center X coordinate.
            y: Center Y coordinate.
            radius: Seal radius.
        """
        # Outer circle
        c.setStrokeColor(SEAL_COLOR)
        c.setLineWidth(2)
        c.circle(x, y, radius, fill=0)
        
        # Inner circle
        c.setLineWidth(1)
        c.circle(x, y, radius * 0.8, fill=0)
        
        # Paw print symbol (simplified)
        c.setFillColor(SEAL_COLOR)
        # Main pad
        c.circle(x, y - radius * 0.1, radius * 0.2, fill=1)
        # Toe pads
        toe_positions = [
            (x - radius * 0.25, y + radius * 0.2),
            (x - radius * 0.1, y + radius * 0.35),
            (x + radius * 0.1, y + radius * 0.35),
            (x + radius * 0.25, y + radius * 0.2),
        ]
        for tx, ty in toe_positions:
            c.circle(tx, ty, radius * 0.1, fill=1)
        
        # Text around seal
        c.setFont("Times-Bold", 5)
        c.setFillColor(SEAL_COLOR)
        c.drawCentredString(x, y - radius * 0.5, "OFFICIAL")

    def _add_case_header(self, c: canvas.Canvas, case_result: CaseResult) -> None:
        """Add case header with case number, date, and accused info.
        
        Args:
            c: The ReportLab canvas.
            case_result: The complete case result.
        """
        # Document title
        c.setFont("Times-Bold", TITLE_SIZE)
        c.setFillColor(HEADER_COLOR)
        c.drawCentredString(self.page_width / 2, self.current_y, "OFFICIAL COURT TRANSCRIPT")
        self.current_y -= 0.4 * inch
        
        # Case information box
        box_height = 0.9 * inch
        box_width = self.page_width - LEFT_MARGIN - RIGHT_MARGIN
        
        c.setStrokeColor(RULE_COLOR)
        c.setLineWidth(1)
        c.rect(LEFT_MARGIN, self.current_y - box_height, box_width, box_height)
        
        # Case details inside box
        c.setFont("Times-Bold", BODY_SIZE)
        c.setFillColor(TEXT_COLOR)
        
        inner_y = self.current_y - 0.2 * inch
        c.drawString(LEFT_MARGIN + 0.2 * inch, inner_y, f"Case Number: {case_result.case_number}")
        
        inner_y -= 0.2 * inch
        date_str = case_result.timestamp.strftime("%B %d, %Y at %I:%M %p")
        c.drawString(LEFT_MARGIN + 0.2 * inch, inner_y, f"Date: {date_str}")
        
        inner_y -= 0.2 * inch
        accused = case_result.pet_name or "Unknown"
        if case_result.pet_species:
            accused = f"{accused} ({case_result.pet_species.title()})"
        c.drawString(LEFT_MARGIN + 0.2 * inch, inner_y, f"Accused: {accused}")
        
        inner_y -= 0.2 * inch
        c.setFont("Times-Roman", BODY_SIZE)
        c.drawString(LEFT_MARGIN + 0.2 * inch, inner_y, f"Presiding: The Honorable Judge Pawsworth")
        
        self.current_y = self.current_y - box_height - 0.3 * inch
    
    def _add_section_header(self, title: str) -> None:
        """Add a section header to the document.
        
        Args:
            title: Section title text.
        """
        c = self.canvas
        c.setFont("Times-Bold", SECTION_HEADER_SIZE)
        c.setFillColor(HEADER_COLOR)
        c.drawString(LEFT_MARGIN, self.current_y, title)
        
        # Underline
        c.setStrokeColor(RULE_COLOR)
        c.setLineWidth(0.5)
        self.current_y -= 3
        c.line(LEFT_MARGIN, self.current_y, self.page_width - RIGHT_MARGIN, self.current_y)
        self.current_y -= 0.25 * inch
    
    def _next_paragraph_number(self) -> int:
        """Get the next paragraph number."""
        self.paragraph_counter += 1
        return self.paragraph_counter
    
    def _add_numbered_paragraph(self, text: str) -> None:
        """Add a numbered paragraph to the document.
        
        Args:
            text: Paragraph text.
        """
        c = self.canvas
        num = self._next_paragraph_number()
        
        c.setFont("Times-Bold", BODY_SIZE)
        c.setFillColor(TEXT_COLOR)
        c.drawString(LEFT_MARGIN, self.current_y, f"{num}.")
        
        # Draw wrapped text
        c.setFont("Times-Roman", BODY_SIZE)
        text_width = self.page_width - LEFT_MARGIN - RIGHT_MARGIN - 0.4 * inch
        
        # Simple text wrapping
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if c.stringWidth(test_line, "Times-Roman", BODY_SIZE) < text_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        
        x_offset = LEFT_MARGIN + 0.4 * inch
        for line in lines:
            c.drawString(x_offset, self.current_y, line)
            self.current_y -= 14  # Line height
        
        self.current_y -= 6  # Paragraph spacing

    def _add_evidence_section(self, evidence: EvidenceReport) -> None:
        """Add the evidence analysis section.
        
        Args:
            evidence: The evidence report from analysis.
        """
        c = self.canvas
        
        # Destruction type
        destruction = evidence.destruction_type.replace('_', ' ').title()
        self._add_numbered_paragraph(
            f"Type of Destruction: {destruction}"
        )
        
        # Objects involved
        objects = ', '.join(evidence.objects_involved)
        self._add_numbered_paragraph(
            f"Objects Involved: {objects}"
        )
        
        # Estimated damage
        self._add_numbered_paragraph(
            f"Estimated Damage Level: {evidence.estimated_damage.title()}"
        )
        
        # Pet presence
        presence = "Yes" if evidence.pet_presence else "No"
        self._add_numbered_paragraph(
            f"Pet Present at Scene: {presence}"
        )
        
        # Scene description
        self._add_numbered_paragraph(
            f"Scene Description: {evidence.scene_description}"
        )
        
        # Aggravating factors
        if evidence.aggravating_factors:
            factors = '; '.join(evidence.aggravating_factors)
            self._add_numbered_paragraph(
                f"Aggravating Factors: {factors}"
            )
        
        # Mitigating factors
        if evidence.mitigating_factors:
            factors = '; '.join(evidence.mitigating_factors)
            self._add_numbered_paragraph(
                f"Mitigating Factors: {factors}"
            )
    
    def _add_prosecution_section(self, prosecution: ProsecutionBrief) -> None:
        """Add the prosecution arguments section.
        
        Args:
            prosecution: The prosecution brief.
        """
        # Charges
        charges = '; '.join(prosecution.charges)
        self._add_numbered_paragraph(
            f"Charges Filed: {charges}"
        )
        
        # Arguments
        self._add_numbered_paragraph(
            f"Opportunity Argument: {prosecution.opportunity_argument}"
        )
        
        self._add_numbered_paragraph(
            f"Motive Argument: {prosecution.motive_argument}"
        )
        
        self._add_numbered_paragraph(
            f"Means Argument: {prosecution.means_argument}"
        )
        
        # Evidence citations
        if prosecution.evidence_citations:
            citations = '; '.join(prosecution.evidence_citations)
            self._add_numbered_paragraph(
                f"Evidence Citations: {citations}"
            )
        
        # Closing statement
        self._add_numbered_paragraph(
            f"Prosecution Closing Statement: \"{prosecution.closing_statement}\""
        )
        
        # Recommended verdict
        verdict = prosecution.recommended_verdict.replace('_', ' ').title()
        self._add_numbered_paragraph(
            f"Prosecution Recommended Verdict: {verdict}"
        )
    
    def _add_defense_section(self, defense: DefenseBrief) -> None:
        """Add the defense arguments section.
        
        Args:
            defense: The defense brief.
        """
        # Counter arguments
        if defense.counter_arguments:
            args = '; '.join(defense.counter_arguments)
            self._add_numbered_paragraph(
                f"Counter-Arguments: {args}"
            )
        
        # Blame redirections
        if defense.blame_redirections:
            redirections = []
            for br in defense.blame_redirections:
                target = br.target.replace('_', ' ').title()
                redirections.append(f"{target} ({br.confidence} confidence): {br.argument}")
            self._add_numbered_paragraph(
                f"Blame Redirections: {'; '.join(redirections)}"
            )
        
        # Precedent citations
        if defense.precedent_citations:
            precedents = []
            for pc in defense.precedent_citations:
                precedents.append(f"{pc.case_name} ({pc.year}) - {pc.verdict}")
            self._add_numbered_paragraph(
                f"Precedent Citations: {'; '.join(precedents)}"
            )
        
        # Character witnesses
        if defense.character_witnesses:
            witnesses = '; '.join(defense.character_witnesses)
            self._add_numbered_paragraph(
                f"Character Witnesses: {witnesses}"
            )
        
        # Mitigating circumstances
        if defense.mitigating_circumstances:
            circumstances = '; '.join(defense.mitigating_circumstances)
            self._add_numbered_paragraph(
                f"Mitigating Circumstances: {circumstances}"
            )
        
        # Closing statement
        self._add_numbered_paragraph(
            f"Defense Closing Statement: \"{defense.closing_statement}\""
        )
        
        # Recommended verdict
        verdict = defense.recommended_verdict.replace('_', ' ').title()
        self._add_numbered_paragraph(
            f"Defense Recommended Verdict: {verdict}"
        )

    def _add_verdict_section(self, verdict: Verdict) -> None:
        """Add the verdict and judgment section.
        
        Args:
            verdict: The judge's verdict.
        """
        # Ruling
        ruling = verdict.ruling.replace('_', ' ').title()
        self._add_numbered_paragraph(
            f"Verdict: {ruling}"
        )
        
        # Reasoning
        self._add_numbered_paragraph(
            f"Reasoning: {verdict.reasoning}"
        )
        
        # Winning arguments
        if verdict.winning_arguments:
            args = '; '.join(verdict.winning_arguments)
            self._add_numbered_paragraph(
                f"Winning Arguments: {args}"
            )
        
        # Sentence (if applicable)
        if verdict.sentence:
            self._add_numbered_paragraph(
                f"Sentence: {verdict.sentence}"
            )
        
        # Courtroom declaration
        self._add_numbered_paragraph(
            f"Courtroom Declaration: \"{verdict.courtroom_declaration}\""
        )

    def _add_signature_block(self, c: canvas.Canvas, case_date: datetime) -> None:
        """Add judge signature block with date line.
        
        Args:
            c: The ReportLab canvas.
            case_date: Date of the case for the signature block.
        """
        # Placeholder - to be implemented in task 3.5
        pass

    def _add_footer(self, c: canvas.Canvas, case_number: str) -> None:
        """Add footer with case number and page info.
        
        Args:
            c: The ReportLab canvas.
            case_number: The case number for the footer.
        """
        # Placeholder - to be implemented in task 3.5
        pass

    def _append_certificate(self, c: canvas.Canvas, case_result: CaseResult) -> None:
        """Append certificate of innocence for eligible verdicts.
        
        Args:
            c: The ReportLab canvas.
            case_result: The complete case result.
        """
        # Placeholder - to be implemented in task 3.5
        pass
