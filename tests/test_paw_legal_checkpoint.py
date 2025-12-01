"""Checkpoint tests for PawLegal system.

These tests verify that the end-to-end flow components are properly
integrated and can work together.
"""

import pytest
from datetime import datetime

# Test imports work correctly
from agents.paw_legal.models import (
    DestructionType,
    VerdictType,
    BlameTarget,
    EvidenceReport,
    ProsecutionBrief,
    DefenseBrief,
    BlameRedirection,
    PrecedentCase,
    Verdict,
    CaseResult,
)
from agents.paw_legal.precedents import (
    query_precedents,
    get_all_precedents,
    PRECEDENT_DATABASE,
)
from agents.paw_legal.tools import (
    validate_image,
    detect_image_format,
    InvalidImageFormatError,
    ImageTooLargeError,
    EmptyImageError,
    SUPPORTED_FORMATS,
    generate_case_number,
    create_certificate_pdf,
)


class TestModelsIntegration:
    """Test that all data models work correctly together."""
    
    def test_evidence_report_creation_and_validation(self):
        """Test EvidenceReport can be created and validated."""
        report = EvidenceReport(
            destruction_type="knocked_over",
            objects_involved=["vase", "flowers"],
            estimated_damage="moderate",
            pet_presence=True,
            scene_description="A vase was knocked over on the floor.",
            aggravating_factors=["Pet was seen near the scene"],
            mitigating_factors=["Vase was precariously placed"],
        )
        assert report.validate() is True
        assert report.destruction_type == "knocked_over"
        assert len(report.objects_involved) == 2
    
    def test_prosecution_brief_creation_and_validation(self):
        """Test ProsecutionBrief can be created and validated."""
        brief = ProsecutionBrief(
            charges=["Willful destruction of property"],
            opportunity_argument="The pet had access to the room.",
            motive_argument="Natural curiosity drove the pet.",
            means_argument="The pet has the physical capability.",
            evidence_citations=["Vase fragments found at scene"],
            recommended_verdict="guilty_mitigated",
            closing_statement="Justice demands accountability!",
        )
        assert brief.validate() is True
        assert len(brief.charges) == 1
    
    def test_defense_brief_creation_and_validation(self):
        """Test DefenseBrief can be created and validated."""
        blame_redir = BlameRedirection(
            target="gravity",
            argument="Physics is the true culprit!",
            confidence="high",
        )
        assert blame_redir.validate() is True
        
        brief = DefenseBrief(
            counter_arguments=["The pet is innocent!"],
            blame_redirections=[blame_redir],
            precedent_citations=[],
            character_witnesses=["The pet is well-behaved."],
            mitigating_circumstances=["No malicious intent."],
            recommended_verdict="innocent",
            closing_statement="My client is INNOCENT!",
        )
        assert brief.validate() is True
    
    def test_verdict_creation_and_validation(self):
        """Test Verdict can be created and validated."""
        verdict = Verdict(
            ruling="innocent",
            reasoning="The defense arguments were compelling.",
            winning_arguments=["Gravity defense was convincing."],
            sentence=None,
            courtroom_declaration="The pet is VINDICATED!",
            certificate_eligible=True,
        )
        assert verdict.validate() is True
        assert verdict.ruling == "innocent"
    
    def test_case_result_creation(self):
        """Test CaseResult can be created with all components."""
        evidence = EvidenceReport(
            destruction_type="knocked_over",
            objects_involved=["vase"],
            estimated_damage="minor",
            pet_presence=False,
            scene_description="A vase was found on the floor.",
        )
        
        prosecution = ProsecutionBrief(
            charges=["Property destruction"],
            opportunity_argument="Access was available.",
            motive_argument="Curiosity.",
            means_argument="Physical capability.",
            evidence_citations=["Scene evidence"],
            recommended_verdict="guilty_mitigated",
            closing_statement="Justice!",
        )
        
        defense = DefenseBrief(
            counter_arguments=["Innocent!"],
            blame_redirections=[BlameRedirection(
                target="gravity",
                argument="Physics!",
                confidence="high",
            )],
            precedent_citations=[],
            character_witnesses=["Good pet."],
            mitigating_circumstances=["No intent."],
            recommended_verdict="innocent",
            closing_statement="Innocent!",
        )
        
        verdict = Verdict(
            ruling="innocent",
            reasoning="Defense won.",
            winning_arguments=["Gravity defense."],
            sentence=None,
            courtroom_declaration="Vindicated!",
            certificate_eligible=True,
        )
        
        result = CaseResult(
            case_number="PAW-2025-TEST1234",
            timestamp=datetime.now(),
            pet_name="Whiskers",
            pet_species="cat",
            evidence_report=evidence,
            prosecution_brief=prosecution,
            defense_brief=defense,
            verdict=verdict,
            certificate_pdf=None,
            transcript="Test transcript",
        )
        
        assert result.validate() is True
        assert result.case_number == "PAW-2025-TEST1234"
        assert result.pet_name == "Whiskers"


class TestPrecedentDatabase:
    """Test the precedent database functionality."""
    
    def test_precedent_database_has_cases(self):
        """Test that the precedent database is populated."""
        all_precedents = get_all_precedents()
        assert len(all_precedents) >= 10
    
    def test_query_precedents_by_destruction_type(self):
        """Test querying precedents by destruction type."""
        results = query_precedents("knocked_over")
        assert isinstance(results, list)
        for case in results:
            assert case["destruction_type"] == "knocked_over"
    
    def test_query_precedents_by_species(self):
        """Test querying precedents by species."""
        results = query_precedents("chewed", species="dog")
        assert isinstance(results, list)
        for case in results:
            assert case["destruction_type"] == "chewed"
            assert case["species"].lower() == "dog"
    
    def test_precedent_case_schema(self):
        """Test that precedent cases have required fields."""
        all_precedents = get_all_precedents()
        for case in all_precedents:
            assert case.case_name
            assert case.year
            assert case.species
            assert case.destruction_type
            assert case.verdict


class TestImageValidation:
    """Test image validation functionality."""
    
    def test_detect_jpeg_format(self):
        """Test JPEG format detection."""
        # JPEG magic bytes
        jpeg_data = b'\xff\xd8\xff\xe0' + b'\x00' * 100
        assert detect_image_format(jpeg_data) == "jpeg"
    
    def test_detect_png_format(self):
        """Test PNG format detection."""
        # PNG magic bytes
        png_data = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
        assert detect_image_format(png_data) == "png"
    
    def test_detect_gif_format(self):
        """Test GIF format detection."""
        # GIF magic bytes
        gif_data = b'GIF89a' + b'\x00' * 100
        assert detect_image_format(gif_data) == "gif"
    
    def test_detect_webp_format(self):
        """Test WebP format detection."""
        # WebP magic bytes
        webp_data = b'RIFF\x00\x00\x00\x00WEBP' + b'\x00' * 100
        assert detect_image_format(webp_data) == "webp"
    
    def test_empty_image_raises_error(self):
        """Test that empty image data raises EmptyImageError."""
        with pytest.raises(EmptyImageError):
            validate_image(b'')
    
    def test_invalid_format_raises_error(self):
        """Test that invalid format raises InvalidImageFormatError."""
        with pytest.raises(InvalidImageFormatError):
            validate_image(b'not an image data here')


class TestCertificateGeneration:
    """Test certificate generation functionality."""
    
    def test_generate_case_number_format(self):
        """Test case number generation format."""
        case_number = generate_case_number()
        assert case_number.startswith("PAW-")
        parts = case_number.split("-")
        assert len(parts) == 3
        assert parts[1].isdigit()  # Year
        assert len(parts[2]) == 8  # Hex ID
    
    def test_generate_case_number_uniqueness(self):
        """Test that case numbers are unique."""
        case_numbers = [generate_case_number() for _ in range(100)]
        assert len(set(case_numbers)) == 100
    
    def test_create_certificate_pdf_innocent(self):
        """Test certificate PDF creation for innocent verdict."""
        pdf_bytes = create_certificate_pdf(
            pet_name="Whiskers",
            case_number="PAW-2025-TEST1234",
            verdict_ruling="innocent",
            verdict_summary="The pet was found innocent of all charges.",
        )
        
        # Check PDF magic bytes
        assert pdf_bytes[:4] == b'%PDF'
        assert len(pdf_bytes) > 0
    
    def test_create_certificate_pdf_justified(self):
        """Test certificate PDF creation for justified verdict."""
        pdf_bytes = create_certificate_pdf(
            pet_name="Buddy",
            case_number="PAW-2025-TEST5678",
            verdict_ruling="justified",
            verdict_summary="The pet's actions were justified.",
        )
        
        # Check PDF magic bytes
        assert pdf_bytes[:4] == b'%PDF'
    
    def test_create_certificate_pdf_no_name(self):
        """Test certificate PDF creation without pet name."""
        pdf_bytes = create_certificate_pdf(
            pet_name=None,
            case_number="PAW-2025-NONAME01",
            verdict_ruling="innocent",
            verdict_summary="The accused was found innocent.",
        )
        
        # Check PDF magic bytes
        assert pdf_bytes[:4] == b'%PDF'


class TestEnums:
    """Test enum definitions."""
    
    def test_destruction_types(self):
        """Test DestructionType enum values."""
        assert DestructionType.KNOCKED_OVER.value == "knocked_over"
        assert DestructionType.CHEWED.value == "chewed"
        assert DestructionType.SCRATCHED.value == "scratched"
        assert DestructionType.TORN.value == "torn"
        assert DestructionType.SPILLED.value == "spilled"
        assert DestructionType.DISLODGED.value == "dislodged"
        assert DestructionType.OTHER.value == "other"
    
    def test_verdict_types(self):
        """Test VerdictType enum values."""
        assert VerdictType.INNOCENT.value == "innocent"
        assert VerdictType.JUSTIFIED.value == "justified"
        assert VerdictType.GUILTY_MITIGATED.value == "guilty_mitigated"
    
    def test_blame_targets(self):
        """Test BlameTarget enum values."""
        assert BlameTarget.GRAVITY.value == "gravity"
        assert BlameTarget.OWNER_NEGLIGENCE.value == "owner_negligence"
        assert BlameTarget.ENVIRONMENTAL_TRIGGER.value == "environmental_trigger"
        assert BlameTarget.INSTINCT.value == "instinct"
        assert BlameTarget.OBJECT_INSTABILITY.value == "object_instability"
        assert BlameTarget.THIRD_PARTY.value == "third_party"
