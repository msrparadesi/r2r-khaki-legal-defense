"""Data models for PawLegal system."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class DestructionType(Enum):
    """Types of destruction that can be analyzed."""
    KNOCKED_OVER = "knocked_over"
    CHEWED = "chewed"
    SCRATCHED = "scratched"
    TORN = "torn"
    SPILLED = "spilled"
    DISLODGED = "dislodged"
    OTHER = "other"


class VerdictType(Enum):
    """Possible verdict outcomes."""
    INNOCENT = "innocent"
    JUSTIFIED = "justified"
    GUILTY_MITIGATED = "guilty_mitigated"


class BlameTarget(Enum):
    """Valid targets for blame redirection."""
    GRAVITY = "gravity"
    OWNER_NEGLIGENCE = "owner_negligence"
    ENVIRONMENTAL_TRIGGER = "environmental_trigger"
    INSTINCT = "instinct"
    OBJECT_INSTABILITY = "object_instability"
    THIRD_PARTY = "third_party"


@dataclass
class EvidenceReport:
    """Report from evidence analysis."""
    destruction_type: str
    objects_involved: list[str]
    estimated_damage: str
    pet_presence: bool
    scene_description: str
    aggravating_factors: list[str] = field(default_factory=list)
    mitigating_factors: list[str] = field(default_factory=list)

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.destruction_type:
            return False
        if not self.objects_involved:
            return False
        if not self.estimated_damage:
            return False
        if not self.scene_description:
            return False
        return True


@dataclass
class ProsecutionBrief:
    """Brief from the prosecutor agent."""
    charges: list[str]
    opportunity_argument: str
    motive_argument: str
    means_argument: str
    evidence_citations: list[str]
    recommended_verdict: str
    closing_statement: str

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.charges:
            return False
        if not self.opportunity_argument:
            return False
        if not self.motive_argument:
            return False
        if not self.means_argument:
            return False
        if not self.evidence_citations:
            return False
        if not self.recommended_verdict:
            return False
        if not self.closing_statement:
            return False
        return True


@dataclass
class BlameRedirection:
    """A blame redirection argument."""
    target: str
    argument: str
    confidence: str

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.target:
            return False
        if not self.argument:
            return False
        if not self.confidence:
            return False
        # Validate target is a valid BlameTarget
        valid_targets = [t.value for t in BlameTarget]
        if self.target not in valid_targets:
            return False
        return True


@dataclass
class DefenseBrief:
    """Brief from the defense attorney agent."""
    counter_arguments: list[str]
    blame_redirections: list[BlameRedirection]
    precedent_citations: list["PrecedentCase"]
    character_witnesses: list[str]
    mitigating_circumstances: list[str]
    recommended_verdict: str
    closing_statement: str

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.counter_arguments:
            return False
        if not self.blame_redirections:
            return False
        if not self.mitigating_circumstances:
            return False
        if not self.closing_statement:
            return False
        return True


@dataclass
class PrecedentCase:
    """A precedent case from the database."""
    case_name: str
    year: int
    species: str
    destruction_type: str
    verdict: str
    summary: str = ""
    key_argument: str = ""

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.case_name:
            return False
        if not self.year:
            return False
        if not self.species:
            return False
        if not self.destruction_type:
            return False
        if not self.verdict:
            return False
        return True


@dataclass
class Verdict:
    """Verdict from the judge agent."""
    ruling: str
    reasoning: str
    winning_arguments: list[str]
    sentence: Optional[str]
    courtroom_declaration: str
    certificate_eligible: bool

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.ruling:
            return False
        if not self.reasoning:
            return False
        if not self.winning_arguments:
            return False
        if not self.courtroom_declaration:
            return False
        # Validate ruling is a valid VerdictType
        valid_rulings = [v.value for v in VerdictType]
        if self.ruling not in valid_rulings:
            return False
        return True


@dataclass
class AudioFiles:
    """Audio files generated for courtroom proceedings."""
    prosecution_audio: Optional[bytes] = None
    defense_audio: Optional[bytes] = None
    verdict_audio: Optional[bytes] = None
    
    def has_audio(self) -> bool:
        """Check if any audio was generated."""
        return any([self.prosecution_audio, self.defense_audio, self.verdict_audio])


@dataclass
class S3Urls:
    """Presigned S3 URLs for case artifacts."""
    certificate_url: Optional[str] = None
    transcript_url: Optional[str] = None
    prosecution_audio_url: Optional[str] = None
    defense_audio_url: Optional[str] = None
    verdict_audio_url: Optional[str] = None


@dataclass
class CaseResult:
    """Complete result of a legal case."""
    case_number: str
    timestamp: datetime
    pet_name: Optional[str]
    pet_species: Optional[str]
    evidence_report: EvidenceReport
    prosecution_brief: ProsecutionBrief
    defense_brief: DefenseBrief
    verdict: Verdict
    certificate_pdf: Optional[bytes]
    transcript: str
    audio_files: Optional[AudioFiles] = None
    s3_urls: Optional[S3Urls] = None

    def validate(self) -> bool:
        """Validate that all required fields are present and valid."""
        if not self.case_number:
            return False
        if not self.timestamp:
            return False
        if not self.evidence_report or not self.evidence_report.validate():
            return False
        if not self.prosecution_brief or not self.prosecution_brief.validate():
            return False
        if not self.defense_brief or not self.defense_brief.validate():
            return False
        if not self.verdict or not self.verdict.validate():
            return False
        if not self.transcript:
            return False
        return True
