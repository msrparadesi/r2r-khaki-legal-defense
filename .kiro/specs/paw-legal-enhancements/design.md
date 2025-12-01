# Design Document: PawLegal Enhancements

## Overview

This design extends the existing PawLegal Pet Court system with four major enhancements: courtroom audio narration using Amazon Polly, formal PDF transcript generation, interactive conversation mode for user participation, and case history memory using AgentCore Memory. These features transform PawLegal from a batch processing system into an immersive, stateful courtroom experience.

## Architecture

```mermaid
graph TB
    subgraph "PawLegal Enhanced System"
        Orchestrator[PawLegal Orchestrator]
        
        subgraph "Existing Components"
            Evidence[Evidence Analyzer]
            Prosecutor[Prosecutor Agent]
            Defense[Defense Agent]
            Judge[Judge Agent]
            Certificate[Certificate Generator]
        end
        
        subgraph "New Components"
            AudioGen[Audio Generator]
            TranscriptPDF[Transcript PDF Generator]
            Interactive[Interactive Controller]
            MemoryMgr[Memory Manager]
            S3Uploader[S3 Certificate Uploader]
        end
    end
    
    subgraph "AWS Services"
        Polly[Amazon Polly]
        AgentCoreMemory[AgentCore Memory]
        S3[Amazon S3]
    end
    
    Orchestrator --> Evidence
    Orchestrator --> Prosecutor
    Orchestrator --> Defense
    Orchestrator --> Judge
    Orchestrator --> Certificate
    
    Orchestrator --> AudioGen
    Orchestrator --> TranscriptPDF
    Orchestrator --> Interactive
    Orchestrator --> MemoryMgr
    Orchestrator --> S3Uploader
    
    AudioGen --> Polly
    MemoryMgr --> AgentCoreMemory
    Defense --> MemoryMgr
    S3Uploader --> S3
    Certificate --> S3Uploader
```

## Components and Interfaces

### 1. Audio Generator Component

Generates courtroom audio narration using Amazon Polly with role-specific voices.

```python
class AudioGenerator:
    """Generates courtroom audio using Amazon Polly."""
    
    VOICE_ROLES = {
        "judge": "Matthew",        # Authoritative neural voice
        "prosecutor": "Stephen",   # Assertive neural voice  
        "defense": "Joanna",       # Passionate neural voice
        "narrator": "Ruth",        # Neutral narrator voice
    }
    
    def generate_audio(
        self,
        text: str,
        role: str,
        output_format: str = "mp3"
    ) -> AudioResult:
        """Generate audio for a courtroom role."""
        pass
    
    def generate_full_proceedings_audio(
        self,
        case_result: CaseResult
    ) -> FullAudioResult:
        """Generate complete audio for all proceedings."""
        pass
```

### 2. Transcript PDF Generator Component

Creates formal legal document PDFs with proper styling and structure.

```python
class TranscriptPDFGenerator:
    """Generates formal PDF transcripts of court proceedings."""
    
    def generate_transcript_pdf(
        self,
        case_result: CaseResult,
        include_certificate: bool = True
    ) -> bytes:
        """Generate a formal PDF transcript."""
        pass
    
    def _add_letterhead(self, canvas: Canvas) -> None:
        """Add court letterhead and seal."""
        pass
    
    def _add_signature_block(self, canvas: Canvas) -> None:
        """Add judge signature block."""
        pass
```

### 3. Interactive Controller Component

Manages phased case processing with user interaction points.

```python
class InteractiveController:
    """Controls interactive case processing with user input."""
    
    class CasePhase(Enum):
        EVIDENCE = "evidence"
        PROSECUTION = "prosecution"
        DEFENSE = "defense"
        VERDICT = "verdict"
        APPEAL = "appeal"
    
    def start_interactive_case(
        self,
        image_data: bytes,
        pet_name: Optional[str],
        pet_species: Optional[str]
    ) -> InteractiveSession:
        """Start an interactive case session."""
        pass
    
    def process_user_input(
        self,
        session: InteractiveSession,
        user_input: UserInput
    ) -> PhaseResult:
        """Process user input and advance to next phase."""
        pass
    
    def add_evidence(
        self,
        session: InteractiveSession,
        additional_evidence: str
    ) -> EvidenceReport:
        """Add additional evidence to the case."""
        pass
    
    def appeal_verdict(
        self,
        session: InteractiveSession,
        appeal_arguments: str
    ) -> Verdict:
        """Appeal the verdict with new arguments."""
        pass
```

### 4. Memory Manager Component

Handles case storage and retrieval using AgentCore Memory.

```python
class MemoryManager:
    """Manages case history using AgentCore Memory."""
    
    def __init__(self, memory_id: str, region_name: str = "us-east-1"):
        self.session_manager = MemorySessionManager(
            memory_id=memory_id,
            region_name=region_name
        )
    
    def store_case(self, case_result: CaseResult) -> str:
        """Store a completed case in long-term memory."""
        pass
    
    def query_precedents(
        self,
        destruction_type: str,
        species: Optional[str] = None,
        top_k: int = 5
    ) -> list[PrecedentCase]:
        """Query for relevant precedent cases."""
        pass
    
    def get_pet_history(
        self,
        pet_name: str,
        pet_species: Optional[str] = None
    ) -> list[CaseResult]:
        """Get case history for a specific pet."""
        pass
```

### 5. S3 Certificate Uploader Component

Uploads certificates to S3 and generates presigned URLs for sharing.

```python
class S3CertificateUploader:
    """Uploads certificates to S3 and generates presigned URLs."""
    
    def __init__(
        self,
        bucket_name: str,
        region_name: str = "us-east-1",
        url_expiration_seconds: int = 86400  # 24 hours default
    ):
        self.s3_client = boto3.client('s3', region_name=region_name)
        self.bucket_name = bucket_name
        self.url_expiration = url_expiration_seconds
    
    def upload_certificate(
        self,
        certificate_pdf: bytes,
        case_number: str,
        pet_name: Optional[str] = None
    ) -> S3UploadResult:
        """Upload certificate to S3 and return presigned URL."""
        pass
    
    def _generate_object_key(
        self,
        case_number: str,
        pet_name: Optional[str]
    ) -> str:
        """Generate S3 object key from case details."""
        # Format: certificates/{year}/{case_number}_{pet_name}.pdf
        pass
    
    def generate_presigned_url(
        self,
        object_key: str,
        expiration: Optional[int] = None
    ) -> str:
        """Generate a presigned URL for an existing object."""
        pass
```

## Data Models

### New Data Models

```python
@dataclass
class AudioResult:
    """Result of audio generation."""
    audio_data: bytes
    format: str  # "mp3", "ogg_vorbis", "pcm"
    duration_seconds: float
    voice_id: str
    success: bool
    error: Optional[str] = None

@dataclass
class FullAudioResult:
    """Complete audio for all proceedings."""
    prosecution_audio: AudioResult
    defense_audio: AudioResult
    verdict_audio: AudioResult
    combined_audio: Optional[bytes] = None
    success: bool = True
    error: Optional[str] = None

@dataclass
class InteractiveSession:
    """State for an interactive case session."""
    session_id: str
    case_number: str
    current_phase: str  # CasePhase value
    evidence_report: Optional[EvidenceReport] = None
    prosecution_brief: Optional[ProsecutionBrief] = None
    defense_brief: Optional[DefenseBrief] = None
    verdict: Optional[Verdict] = None
    user_inputs: list[UserInput] = field(default_factory=list)
    appeal_count: int = 0

@dataclass
class UserInput:
    """User input during interactive session."""
    phase: str
    input_type: str  # "proceed", "add_evidence", "question", "witness", "appeal"
    content: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class CaseMemoryRecord:
    """Case record for AgentCore Memory storage."""
    case_number: str
    pet_name: Optional[str]
    pet_species: Optional[str]
    destruction_type: str
    verdict: str
    key_arguments: list[str]
    timestamp: str
    summary: str

@dataclass
class S3UploadResult:
    """Result of S3 certificate upload."""
    success: bool
    object_key: Optional[str] = None
    presigned_url: Optional[str] = None
    expiration_seconds: Optional[int] = None
    error: Optional[str] = None
```

### Extended CaseResult

```python
@dataclass
class EnhancedCaseResult(CaseResult):
    """Extended case result with new capabilities."""
    audio_result: Optional[FullAudioResult] = None
    transcript_pdf: Optional[bytes] = None
    session: Optional[InteractiveSession] = None
    certificate_url: Optional[str] = None  # S3 presigned URL
    certificate_s3_key: Optional[str] = None
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Audio generation produces valid MP3 for all verdicts
*For any* completed case with a verdict, the audio generator SHALL produce output with valid MP3 magic bytes (0xFF 0xFB or ID3 tag).
**Validates: Requirements 1.1**

### Property 2: Voice role mapping consistency
*For any* courtroom role (judge, prosecutor, defense), the audio generator SHALL map to a distinct, configured Polly voice ID, and no two roles SHALL share the same voice.
**Validates: Requirements 1.2, 1.3, 1.4, 1.5**

### Property 3: PDF transcript contains case identifiers
*For any* completed case, the generated PDF transcript text content SHALL contain the case number, timestamp date, and pet name (if provided).
**Validates: Requirements 2.1, 2.4**

### Property 4: Certificate inclusion based on verdict
*For any* case with verdict "innocent" or "justified", the PDF transcript SHALL include certificate content. *For any* case with verdict "guilty_mitigated", the PDF transcript SHALL NOT include certificate content.
**Validates: Requirements 2.6**

### Property 5: Additional evidence incorporation
*For any* interactive session where additional evidence is provided, the resulting evidence report SHALL differ from the original report OR include reference to the additional evidence.
**Validates: Requirements 3.6**

### Property 6: Case storage and retrieval round-trip
*For any* completed case stored in AgentCore Memory, querying by the case's destruction type SHALL return a result set that includes that case.
**Validates: Requirements 4.1, 4.2**

### Property 7: Precedent citation when matches exist
*For any* case where AgentCore Memory contains precedents matching the destruction type, the defense brief SHALL include at least one precedent citation from memory.
**Validates: Requirements 4.4**

### Property 8: Pet history retrieval
*For any* pet with previously stored cases, querying pet history SHALL return all cases associated with that pet name.
**Validates: Requirements 4.5**

### Property 9: S3 upload produces valid presigned URL
*For any* certificate upload to S3, the returned presigned URL SHALL contain the bucket name, object key, and valid signature parameters.
**Validates: Requirements 5.1, 5.3, 5.4**

### Property 10: S3 object key contains case number
*For any* certificate uploaded to S3, the object key SHALL contain the case number as a substring.
**Validates: Requirements 5.2**

## Error Handling

| Component | Error Condition | Handling Strategy |
|-----------|-----------------|-------------------|
| AudioGenerator | Polly service unavailable | Return result with `success=False`, include error message, case proceeds without audio |
| AudioGenerator | Invalid text input | Sanitize text, remove unsupported characters |
| TranscriptPDFGenerator | PDF generation failure | Log error, return None, case result still valid |
| MemoryManager | AgentCore Memory unavailable | Fall back to static PRECEDENT_DATABASE |
| MemoryManager | Query timeout | Return empty results, log warning |
| InteractiveController | Invalid phase transition | Reject input, return current phase state |
| InteractiveController | Session expired | Return error, require new session |
| S3CertificateUploader | S3 upload failure | Return certificate as base64 in response, set error indicator |
| S3CertificateUploader | Presigned URL generation failure | Return S3 object key, allow manual URL generation |

## Testing Strategy

### Property-Based Testing

The system will use **Hypothesis** for property-based testing, as already configured in the project.

Each correctness property will be implemented as a property-based test with:
- Minimum 100 iterations per property
- Custom generators for case data, verdicts, and evidence reports
- Explicit property tags linking to design document

Example test structure:
```python
from hypothesis import given, strategies as st, settings

@settings(max_examples=100)
@given(case_result=case_result_strategy())
def test_audio_produces_valid_mp3(case_result):
    """
    **Feature: paw-legal-enhancements, Property 1: Audio generation produces valid MP3 for all verdicts**
    """
    audio_gen = AudioGenerator()
    result = audio_gen.generate_audio(
        case_result.verdict.courtroom_declaration,
        role="judge"
    )
    if result.success:
        # Check MP3 magic bytes
        assert result.audio_data[:3] == b'ID3' or result.audio_data[:2] == b'\xff\xfb'
```

### Unit Testing

Unit tests will cover:
- Voice role configuration validation
- PDF structure and content verification
- Interactive session state transitions
- Memory record serialization/deserialization

### Integration Testing

Integration tests will verify:
- End-to-end case processing with all enhancements enabled
- Polly API integration (with mocked responses for CI)
- AgentCore Memory integration (with local mock for CI)
- Interactive mode full flow
