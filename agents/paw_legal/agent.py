"""PawLegal Orchestrator Agent.

Main orchestrator that coordinates the legal proceedings flow through
evidence analysis, prosecution, defense, and judgment phases.
"""

import base64
from datetime import datetime
from typing import Optional

from strands import Agent
from strands.models import BedrockModel

try:
    from .models import (
        AudioFiles,
        CaseResult,
        EvidenceReport,
        ProsecutionBrief,
        DefenseBrief,
        BlameRedirection,
        PrecedentCase,
        Verdict,
        S3Urls,
    )
    from .tools.audio_generator import AudioGenerator
    from .tools.s3_uploader import S3CertificateUploader
    from .prompts.orchestrator import ORCHESTRATOR_SYSTEM_PROMPT
    from .tools import (
        analyze_evidence,
        prosecutor_agent,
        defense_attorney_agent,
        judge_agent,
        generate_certificate,
    )
    from .tools.certificate import generate_case_number
except ImportError:
    from models import (
        AudioFiles,
        CaseResult,
        EvidenceReport,
        ProsecutionBrief,
        DefenseBrief,
        BlameRedirection,
        PrecedentCase,
        Verdict,
        S3Urls,
    )
    from tools.audio_generator import AudioGenerator
    from tools.s3_uploader import S3CertificateUploader
    from prompts.orchestrator import ORCHESTRATOR_SYSTEM_PROMPT
    from tools import (
        analyze_evidence,
        prosecutor_agent,
        defense_attorney_agent,
        judge_agent,
        generate_certificate,
    )
    from tools.certificate import generate_case_number


class PawLegalOrchestrator:
    """Main orchestrator for PawLegal legal proceedings.
    
    Coordinates the complete legal case flow from evidence analysis
    through verdict and certificate generation.
    """
    
    def __init__(
        self,
        enable_audio: bool = True,
        s3_bucket: Optional[str] = None
    ):
        """Initialize the orchestrator with model and tools.
        
        Args:
            enable_audio: Whether to generate audio narration (default: True).
            s3_bucket: S3 bucket name for uploads. If None, files are not uploaded.
        """
        self.model = BedrockModel(
            model_id="us.anthropic.claude-3-5-haiku-20241022-v1:0",
            region_name="us-east-1",
        )
        self.agent = Agent(
            model=self.model,
            system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
            tools=[
                analyze_evidence,
                prosecutor_agent,
                defense_attorney_agent,
                judge_agent,
                generate_certificate,
            ],
        )
        self.enable_audio = enable_audio
        self.audio_generator = AudioGenerator() if enable_audio else None
        self.s3_bucket = s3_bucket
        self.s3_uploader = S3CertificateUploader(bucket_name=s3_bucket) if s3_bucket else None
    
    def process_case(
        self,
        image_data: bytes,
        pet_name: Optional[str] = None,
        pet_species: Optional[str] = None
    ) -> CaseResult:
        """Process a complete legal case from evidence to verdict.
        
        Args:
            image_data: Raw image bytes of the destruction evidence.
            pet_name: Optional name of the accused pet.
            pet_species: Optional species of the accused pet (cat, dog, etc.).
        
        Returns:
            Complete CaseResult with transcript and optional certificate.
        """
        case_number = generate_case_number()
        timestamp = datetime.now()
        
        # Encode image for analysis
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Phase 1: Evidence Analysis
        evidence_result = analyze_evidence(image_base64, pet_species)
        evidence_report = self._extract_evidence_report(evidence_result)
        
        # Phase 2: Prosecution
        prosecution_result = prosecutor_agent(self._evidence_to_dict(evidence_report))
        prosecution_brief = self._extract_prosecution_brief(prosecution_result)
        
        # Phase 3: Defense
        defense_result = defense_attorney_agent(
            self._evidence_to_dict(evidence_report),
            self._prosecution_to_dict(prosecution_brief)
        )
        defense_brief = self._extract_defense_brief(defense_result)
        
        # Phase 4: Judgment
        verdict_result = judge_agent(
            self._evidence_to_dict(evidence_report),
            self._prosecution_to_dict(prosecution_brief),
            self._defense_to_dict(defense_brief)
        )
        verdict = self._extract_verdict(verdict_result)
        
        # Phase 5: Certificate (if eligible)
        certificate_pdf = None
        if verdict.certificate_eligible:
            cert_result = generate_certificate(
                pet_name or "",
                self._verdict_to_dict(verdict),
                verdict.reasoning
            )
            if cert_result.get("success"):
                cert_base64 = cert_result.get("certificate_pdf")
                if cert_base64:
                    certificate_pdf = base64.b64decode(cert_base64)
                # Update case number from certificate
                if cert_result.get("case_number"):
                    case_number = cert_result["case_number"]
        
        # Phase 6: Audio Generation (if enabled)
        audio_files = None
        if self.enable_audio and self.audio_generator:
            audio_files = self._generate_audio(
                prosecution_brief=prosecution_brief,
                defense_brief=defense_brief,
                verdict=verdict
            )
        
        # Generate transcript
        transcript = self._generate_transcript(
            case_number=case_number,
            timestamp=timestamp,
            pet_name=pet_name,
            pet_species=pet_species,
            evidence_report=evidence_report,
            prosecution_brief=prosecution_brief,
            defense_brief=defense_brief,
            verdict=verdict
        )
        
        # Phase 7: Upload to S3 (if configured)
        s3_urls = None
        if self.s3_uploader:
            s3_urls = self._upload_to_s3(
                case_number=case_number,
                pet_name=pet_name or "unknown",
                certificate_pdf=certificate_pdf,
                audio_files=audio_files
            )
        
        return CaseResult(
            case_number=case_number,
            timestamp=timestamp,
            pet_name=pet_name,
            pet_species=pet_species,
            evidence_report=evidence_report,
            prosecution_brief=prosecution_brief,
            defense_brief=defense_brief,
            verdict=verdict,
            certificate_pdf=certificate_pdf,
            transcript=transcript,
            audio_files=audio_files,
            s3_urls=s3_urls
        )
    
    def _generate_audio(
        self,
        prosecution_brief: ProsecutionBrief,
        defense_brief: DefenseBrief,
        verdict: Verdict
    ) -> Optional[AudioFiles]:
        """Generate audio narration for courtroom proceedings.
        
        Args:
            prosecution_brief: The prosecution's arguments.
            defense_brief: The defense's arguments.
            verdict: The judge's verdict.
        
        Returns:
            AudioFiles with MP3 audio for each role, or None on failure.
        """
        if not self.audio_generator:
            return None
        
        result = self.audio_generator.generate_full_proceedings_audio(
            prosecution_closing=prosecution_brief.closing_statement,
            defense_closing=defense_brief.closing_statement,
            verdict_declaration=verdict.courtroom_declaration
        )
        
        if not result.success:
            # Log but don't fail the case
            return None
        
        return AudioFiles(
            prosecution_audio=result.prosecution_audio.audio_data if result.prosecution_audio and result.prosecution_audio.success else None,
            defense_audio=result.defense_audio.audio_data if result.defense_audio and result.defense_audio.success else None,
            verdict_audio=result.verdict_audio.audio_data if result.verdict_audio and result.verdict_audio.success else None
        )
    
    def _upload_to_s3(
        self,
        case_number: str,
        pet_name: str,
        certificate_pdf: Optional[bytes],
        audio_files: Optional[AudioFiles]
    ) -> S3Urls:
        """Upload case artifacts to S3 and get presigned URLs.
        
        Args:
            case_number: Case number for S3 keys.
            pet_name: Pet name for certificate key.
            certificate_pdf: Certificate PDF bytes (if eligible).
            audio_files: Audio files (if generated).
        
        Returns:
            S3Urls with presigned URLs for uploaded files.
        """
        urls = S3Urls()
        
        if not self.s3_uploader:
            return urls
        
        # Upload certificate
        if certificate_pdf:
            result = self.s3_uploader.upload_certificate(
                certificate_pdf=certificate_pdf,
                case_number=case_number,
                pet_name=pet_name
            )
            if result.success:
                urls.certificate_url = result.presigned_url
        
        # Upload audio files
        if audio_files:
            if audio_files.prosecution_audio:
                result = self.s3_uploader.upload_audio(
                    audio_data=audio_files.prosecution_audio,
                    case_number=case_number,
                    audio_type="prosecution"
                )
                if result.success:
                    urls.prosecution_audio_url = result.presigned_url
            
            if audio_files.defense_audio:
                result = self.s3_uploader.upload_audio(
                    audio_data=audio_files.defense_audio,
                    case_number=case_number,
                    audio_type="defense"
                )
                if result.success:
                    urls.defense_audio_url = result.presigned_url
            
            if audio_files.verdict_audio:
                result = self.s3_uploader.upload_audio(
                    audio_data=audio_files.verdict_audio,
                    case_number=case_number,
                    audio_type="verdict"
                )
                if result.success:
                    urls.verdict_audio_url = result.presigned_url
        
        return urls

    
    def _extract_evidence_report(self, result: dict) -> EvidenceReport:
        """Extract EvidenceReport from tool result."""
        if result.get("status") == "error":
            # Return fallback report on error
            return EvidenceReport(
                destruction_type="other",
                objects_involved=["unknown object"],
                estimated_damage="moderate",
                pet_presence=False,
                scene_description="Unable to analyze evidence.",
                aggravating_factors=[],
                mitigating_factors=[]
            )
        
        content = result.get("content", [{}])[0]
        data = content.get("json", {})
        
        return EvidenceReport(
            destruction_type=data.get("destruction_type", "other"),
            objects_involved=data.get("objects_involved", ["unknown object"]),
            estimated_damage=data.get("estimated_damage", "moderate"),
            pet_presence=data.get("pet_presence", False),
            scene_description=data.get("scene_description", "Scene analysis unavailable"),
            aggravating_factors=data.get("aggravating_factors", []),
            mitigating_factors=data.get("mitigating_factors", [])
        )
    
    def _extract_prosecution_brief(self, result: dict) -> ProsecutionBrief:
        """Extract ProsecutionBrief from tool result."""
        if result.get("status") == "error":
            return ProsecutionBrief(
                charges=["Destruction of property"],
                opportunity_argument="The accused had access to the scene.",
                motive_argument="Natural instincts drove the accused.",
                means_argument="The accused had physical capability.",
                evidence_citations=["Evidence present at scene"],
                recommended_verdict="guilty_mitigated",
                closing_statement="The evidence speaks for itself!"
            )
        
        content = result.get("content", [{}])[0]
        data = content.get("json", {})
        
        return ProsecutionBrief(
            charges=data.get("charges", ["Destruction of property"]),
            opportunity_argument=data.get("opportunity_argument", ""),
            motive_argument=data.get("motive_argument", ""),
            means_argument=data.get("means_argument", ""),
            evidence_citations=data.get("evidence_citations", []),
            recommended_verdict=data.get("recommended_verdict", "guilty_mitigated"),
            closing_statement=data.get("closing_statement", "")
        )
    
    def _extract_defense_brief(self, result: dict) -> DefenseBrief:
        """Extract DefenseBrief from tool result."""
        if result.get("status") == "error":
            return DefenseBrief(
                counter_arguments=["The defense denies all charges."],
                blame_redirections=[BlameRedirection(
                    target="gravity",
                    argument="Physics is the true culprit!",
                    confidence="high"
                )],
                precedent_citations=[],
                character_witnesses=["The pet is a good companion."],
                mitigating_circumstances=["No malicious intent."],
                recommended_verdict="innocent",
                closing_statement="My client is INNOCENT!"
            )
        
        content = result.get("content", [{}])[0]
        data = content.get("json", {})
        
        # Parse blame redirections
        blame_redirections = []
        for redir in data.get("blame_redirections", []):
            if isinstance(redir, dict):
                blame_redirections.append(BlameRedirection(
                    target=redir.get("target", "gravity"),
                    argument=redir.get("argument", ""),
                    confidence=redir.get("confidence", "medium")
                ))
        
        if not blame_redirections:
            blame_redirections.append(BlameRedirection(
                target="gravity",
                argument="Physics is the true culprit!",
                confidence="high"
            ))
        
        # Parse precedent citations
        precedent_citations = []
        for prec in data.get("precedent_citations", []):
            if isinstance(prec, dict):
                precedent_citations.append(PrecedentCase(
                    case_name=prec.get("case_name", "Unknown Case"),
                    year=prec.get("year", 2020),
                    species=prec.get("species", "unknown"),
                    destruction_type=prec.get("destruction_type", "unknown"),
                    verdict=prec.get("verdict", "innocent"),
                    summary=prec.get("summary", ""),
                    key_argument=prec.get("key_argument", "")
                ))
        
        return DefenseBrief(
            counter_arguments=data.get("counter_arguments", []),
            blame_redirections=blame_redirections,
            precedent_citations=precedent_citations,
            character_witnesses=data.get("character_witnesses", []),
            mitigating_circumstances=data.get("mitigating_circumstances", []),
            recommended_verdict=data.get("recommended_verdict", "innocent"),
            closing_statement=data.get("closing_statement", "")
        )
    
    def _extract_verdict(self, result: dict) -> Verdict:
        """Extract Verdict from tool result."""
        if result.get("status") == "error":
            return Verdict(
                ruling="justified",
                reasoning="The court finds in favor of the pet.",
                winning_arguments=["Defense arguments were compelling."],
                sentence=None,
                courtroom_declaration="The pet is VINDICATED!",
                certificate_eligible=True
            )
        
        content = result.get("content", [{}])[0]
        data = content.get("json", {})
        
        return Verdict(
            ruling=data.get("ruling", "justified"),
            reasoning=data.get("reasoning", ""),
            winning_arguments=data.get("winning_arguments", []),
            sentence=data.get("sentence"),
            courtroom_declaration=data.get("courtroom_declaration", ""),
            certificate_eligible=data.get("certificate_eligible", True)
        )

    
    def _evidence_to_dict(self, report: EvidenceReport) -> dict:
        """Convert EvidenceReport to dictionary."""
        return {
            "destruction_type": report.destruction_type,
            "objects_involved": report.objects_involved,
            "estimated_damage": report.estimated_damage,
            "pet_presence": report.pet_presence,
            "scene_description": report.scene_description,
            "aggravating_factors": report.aggravating_factors,
            "mitigating_factors": report.mitigating_factors
        }
    
    def _prosecution_to_dict(self, brief: ProsecutionBrief) -> dict:
        """Convert ProsecutionBrief to dictionary."""
        return {
            "charges": brief.charges,
            "opportunity_argument": brief.opportunity_argument,
            "motive_argument": brief.motive_argument,
            "means_argument": brief.means_argument,
            "evidence_citations": brief.evidence_citations,
            "recommended_verdict": brief.recommended_verdict,
            "closing_statement": brief.closing_statement
        }
    
    def _defense_to_dict(self, brief: DefenseBrief) -> dict:
        """Convert DefenseBrief to dictionary."""
        return {
            "counter_arguments": brief.counter_arguments,
            "blame_redirections": [
                {
                    "target": br.target,
                    "argument": br.argument,
                    "confidence": br.confidence
                }
                for br in brief.blame_redirections
            ],
            "precedent_citations": [
                {
                    "case_name": pc.case_name,
                    "year": pc.year,
                    "species": pc.species,
                    "destruction_type": pc.destruction_type,
                    "verdict": pc.verdict,
                    "summary": pc.summary,
                    "key_argument": pc.key_argument
                }
                for pc in brief.precedent_citations
            ],
            "character_witnesses": brief.character_witnesses,
            "mitigating_circumstances": brief.mitigating_circumstances,
            "recommended_verdict": brief.recommended_verdict,
            "closing_statement": brief.closing_statement
        }
    
    def _verdict_to_dict(self, verdict: Verdict) -> dict:
        """Convert Verdict to dictionary."""
        return {
            "ruling": verdict.ruling,
            "reasoning": verdict.reasoning,
            "winning_arguments": verdict.winning_arguments,
            "sentence": verdict.sentence,
            "courtroom_declaration": verdict.courtroom_declaration,
            "certificate_eligible": verdict.certificate_eligible
        }
    
    def _generate_transcript(
        self,
        case_number: str,
        timestamp: datetime,
        pet_name: Optional[str],
        pet_species: Optional[str],
        evidence_report: EvidenceReport,
        prosecution_brief: ProsecutionBrief,
        defense_brief: DefenseBrief,
        verdict: Verdict
    ) -> str:
        """Generate the complete case transcript.
        
        Args:
            case_number: Unique case identifier.
            timestamp: Case timestamp.
            pet_name: Name of the accused pet.
            pet_species: Species of the accused pet.
            evidence_report: The evidence analysis report.
            prosecution_brief: The prosecution's arguments.
            defense_brief: The defense's arguments.
            verdict: The judge's verdict.
        
        Returns:
            Formatted case transcript string.
        """
        accused = pet_name or "The Accused"
        if pet_species:
            accused = f"{accused} the {pet_species.title()}"
        
        transcript = f"""
═══════════════════════════════════════════════════════════════
                    PAWLEGAL PET COURT
                   OFFICIAL CASE TRANSCRIPT
═══════════════════════════════════════════════════════════════

CASE NUMBER: {case_number}
DATE: {timestamp.strftime('%B %d, %Y at %I:%M %p')}
ACCUSED: {accused}

═══════════════════════════════════════════════════════════════
                    EVIDENCE ANALYSIS
═══════════════════════════════════════════════════════════════

Destruction Type: {evidence_report.destruction_type.replace('_', ' ').title()}
Objects Involved: {', '.join(evidence_report.objects_involved)}
Estimated Damage: {evidence_report.estimated_damage.title()}
Pet Present at Scene: {'Yes' if evidence_report.pet_presence else 'No'}

Scene Description:
{evidence_report.scene_description}

Aggravating Factors:
{self._format_list(evidence_report.aggravating_factors)}

Mitigating Factors:
{self._format_list(evidence_report.mitigating_factors)}

═══════════════════════════════════════════════════════════════
                    PROSECUTION ARGUMENTS
═══════════════════════════════════════════════════════════════

CHARGES:
{self._format_list(prosecution_brief.charges)}

OPPORTUNITY: {prosecution_brief.opportunity_argument}

MOTIVE: {prosecution_brief.motive_argument}

MEANS: {prosecution_brief.means_argument}

EVIDENCE CITATIONS:
{self._format_list(prosecution_brief.evidence_citations)}

PROSECUTION CLOSING STATEMENT:
"{prosecution_brief.closing_statement}"

═══════════════════════════════════════════════════════════════
                    DEFENSE ARGUMENTS
═══════════════════════════════════════════════════════════════

COUNTER-ARGUMENTS:
{self._format_list(defense_brief.counter_arguments)}

BLAME REDIRECTIONS:
{self._format_blame_redirections(defense_brief.blame_redirections)}

PRECEDENT CITATIONS:
{self._format_precedents(defense_brief.precedent_citations)}

CHARACTER WITNESSES:
{self._format_list(defense_brief.character_witnesses)}

MITIGATING CIRCUMSTANCES:
{self._format_list(defense_brief.mitigating_circumstances)}

DEFENSE CLOSING STATEMENT:
"{defense_brief.closing_statement}"

═══════════════════════════════════════════════════════════════
                    VERDICT
═══════════════════════════════════════════════════════════════

RULING: {verdict.ruling.replace('_', ' ').upper()}

REASONING:
{verdict.reasoning}

WINNING ARGUMENTS:
{self._format_list(verdict.winning_arguments)}
"""
        
        if verdict.sentence:
            transcript += f"""
SENTENCE:
{verdict.sentence}
"""
        
        transcript += f"""
COURTROOM DECLARATION:
"{verdict.courtroom_declaration}"

═══════════════════════════════════════════════════════════════
                    CASE CLOSED
═══════════════════════════════════════════════════════════════
"""
        
        return transcript
    
    def _format_list(self, items: list) -> str:
        """Format a list as bullet points."""
        if not items:
            return "  • None recorded"
        return '\n'.join(f"  • {item}" for item in items)
    
    def _format_blame_redirections(self, redirections: list[BlameRedirection]) -> str:
        """Format blame redirections for transcript."""
        if not redirections:
            return "  • None presented"
        
        lines = []
        for redir in redirections:
            target = redir.target.replace('_', ' ').title()
            lines.append(f"  • [{target}] ({redir.confidence} confidence)")
            lines.append(f"    {redir.argument}")
        return '\n'.join(lines)
    
    def _format_precedents(self, precedents: list[PrecedentCase]) -> str:
        """Format precedent citations for transcript."""
        if not precedents:
            return "  • None cited"
        
        lines = []
        for prec in precedents:
            lines.append(f"  • {prec.case_name} ({prec.year})")
            lines.append(f"    Verdict: {prec.verdict.title()}")
            if prec.key_argument:
                lines.append(f"    Key Argument: {prec.key_argument}")
        return '\n'.join(lines)
