# Design Document: PawLegal - AI-Powered Destruction Defense

## Overview

PawLegal is a multi-agent legal defense system that constructs emotionally satisfying arguments for pets accused of household destruction. The system uses the Strands Agents SDK with an "Agents as Tools" pattern, where an Orchestrator agent coordinates three specialized legal agents: Prosecutor, Defense Attorney, and Judge.

The system accepts photographic evidence of destruction, analyzes it using vision-capable models (Nova Premier/Pro), and orchestrates a complete legal proceeding that culminates in a verdict and optional Certificate of Innocence PDF.

## Architecture

```mermaid
flowchart TD
    User[User] -->|Upload Image + Pet Info| Orchestrator[Orchestrator Agent]
    
    Orchestrator -->|1. Analyze Evidence| EvidenceAnalyzer[Evidence Analyzer Tool]
    EvidenceAnalyzer -->|Evidence Report| Orchestrator
    
    Orchestrator -->|2. Build Prosecution| Prosecutor[Prosecutor Agent Tool]
    Prosecutor -->|Prosecution Brief| Orchestrator
    
    Orchestrator -->|3. Build Defense| Defense[Defense Attorney Agent Tool]
    Defense -->|Query Precedents| PrecedentDB[(Precedent Database)]
    PrecedentDB -->|Relevant Cases| Defense
    Defense -->|Defense Brief| Orchestrator
    
    Orchestrator -->|4. Render Verdict| Judge[Judge Agent Tool]
    Judge -->|Verdict| Orchestrator
    
    Orchestrator -->|5. Generate Certificate| CertGen[Certificate Generator Tool]
    CertGen -->|PDF| Orchestrator
    
    Orchestrator -->|Case Transcript + PDF| User
```

## Components and Interfaces

### 1. Orchestrator Agent

The central coordinator that manages the legal proceedings flow.

```python
from strands import Agent
from strands.models import BedrockModel

class PawLegalOrchestrator:
    """Main orchestrator for PawLegal legal proceedings."""
    
    def __init__(self):
        self.model = BedrockModel(
            model_id="us.amazon.nova-pro-v1:0",
            region_name="us-east-1"
        )
        self.agent = Agent(
            model=self.model,
            system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
            tools=[
                analyze_evidence,
                prosecutor_agent,
                defense_attorney_agent,
                judge_agent,
                generate_certificate
            ],
            callback_handler=None  # Suppress intermediate output
        )
    
    def process_case(self, image_data: bytes, pet_name: str = None, pet_species: str = None) -> CaseResult:
        """Process a complete legal case from evidence to verdict."""
        pass
```

### 2. Evidence Analyzer Tool

Analyzes uploaded images using vision-capable models.

```python
from strands import tool

@tool
def analyze_evidence(image_base64: str, pet_species: str = None) -> dict:
    """
    Analyze photographic evidence of alleged pet destruction.
    
    Args:
        image_base64: Base64-encoded image data
        pet_species: Optional species of the accused pet (cat, dog, etc.)
    
    Returns:
        Evidence report with destruction type, damage assessment, and identified subjects
    """
    pass
```

**Output Schema:**
```python
@dataclass
class EvidenceReport:
    destruction_type: str  # e.g., "knocked_over", "chewed", "scratched"
    objects_involved: list[str]  # e.g., ["plant", "pot", "soil"]
    estimated_damage: str  # e.g., "moderate", "severe"
    pet_presence: bool  # Whether pet is visible in image
    scene_description: str  # Detailed description of the scene
    aggravating_factors: list[str]  # Evidence against the pet
    mitigating_factors: list[str]  # Evidence that could help defense
```

### 3. Prosecutor Agent Tool

Builds the case against the pet.

```python
@tool
def prosecutor_agent(evidence_report: dict) -> dict:
    """
    Generate prosecution arguments against the accused pet.
    
    Args:
        evidence_report: The evidence analysis report
    
    Returns:
        Prosecution brief with charges and arguments
    """
    prosecutor = Agent(
        model=BedrockModel(model_id="us.amazon.nova-lite-v1:0"),
        system_prompt=PROSECUTOR_SYSTEM_PROMPT
    )
    # Generate prosecution brief
    pass
```

**Output Schema:**
```python
@dataclass
class ProsecutionBrief:
    charges: list[str]  # e.g., ["Willful destruction of property"]
    opportunity_argument: str  # How pet had access
    motive_argument: str  # Why pet would do this
    means_argument: str  # How pet accomplished the destruction
    evidence_citations: list[str]  # References to evidence report
    recommended_verdict: str  # "guilty" or "guilty with circumstances"
    closing_statement: str  # Dramatic closing argument
```

### 4. Defense Attorney Agent Tool

Constructs the defense with blame redirection.

```python
@tool
def defense_attorney_agent(evidence_report: dict, prosecution_brief: dict) -> dict:
    """
    Generate defense arguments for the accused pet.
    
    Args:
        evidence_report: The evidence analysis report
        prosecution_brief: The prosecution's arguments
    
    Returns:
        Defense brief with counter-arguments and blame redirections
    """
    defense = Agent(
        model=BedrockModel(model_id="us.amazon.nova-pro-v1:0"),
        system_prompt=DEFENSE_ATTORNEY_SYSTEM_PROMPT,
        tools=[query_precedents]
    )
    # Generate defense brief
    pass
```

**Output Schema:**
```python
@dataclass
class DefenseBrief:
    counter_arguments: list[str]  # Responses to each prosecution point
    blame_redirections: list[BlameRedirection]  # Alternative explanations
    precedent_citations: list[PrecedentCase]  # Supporting case law
    character_witnesses: list[str]  # Testimonials about pet's good nature
    mitigating_circumstances: list[str]  # Reasons for leniency
    recommended_verdict: str  # "innocent" or "justified"
    closing_statement: str  # Emotional closing argument

@dataclass
class BlameRedirection:
    target: str  # e.g., "gravity", "owner_negligence"
    argument: str  # The pseudo-legal reasoning
    confidence: str  # "high", "medium", "low"
```

### 5. Precedent Database

In-memory database of famous pet destruction cases.

```python
@dataclass
class PrecedentCase:
    case_name: str  # e.g., "Whiskers v. The Vase (2019)"
    year: int
    species: str  # "cat", "dog", etc.
    destruction_type: str
    verdict: str  # "innocent", "justified", "guilty"
    summary: str  # Brief case description
    key_argument: str  # The winning argument

PRECEDENT_DATABASE: list[PrecedentCase] = [
    PrecedentCase(
        case_name="Whiskers v. The Ming Vase",
        year=2019,
        species="cat",
        destruction_type="knocked_over",
        verdict="innocent",
        summary="Cat acquitted after defense proved vase was precariously placed",
        key_argument="Gravitational inevitability defense"
    ),
    # ... more cases
]

@tool
def query_precedents(destruction_type: str, species: str = None) -> list[dict]:
    """Query the precedent database for relevant cases."""
    pass
```

### 6. Judge Agent Tool

Evaluates arguments and renders verdict.

```python
@tool
def judge_agent(evidence_report: dict, prosecution_brief: dict, defense_brief: dict) -> dict:
    """
    Evaluate both sides and render a verdict.
    
    Args:
        evidence_report: The evidence analysis
        prosecution_brief: Prosecution arguments
        defense_brief: Defense arguments
    
    Returns:
        Verdict with reasoning and any sentences
    """
    judge = Agent(
        model=BedrockModel(model_id="us.amazon.nova-pro-v1:0"),
        system_prompt=JUDGE_SYSTEM_PROMPT
    )
    # Render verdict
    pass
```

**Output Schema:**
```python
@dataclass
class Verdict:
    ruling: str  # "innocent", "justified", "guilty_mitigated"
    reasoning: str  # Summary of decision rationale
    winning_arguments: list[str]  # Most compelling points
    sentence: str | None  # Any "punishment" (always lenient/humorous)
    courtroom_declaration: str  # Dramatic verdict announcement
    certificate_eligible: bool  # Whether to generate certificate
```

### 7. Certificate Generator Tool

Generates official-looking PDF certificates.

```python
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

@tool
def generate_certificate(
    pet_name: str,
    verdict: dict,
    case_summary: str
) -> bytes:
    """
    Generate a Certificate of Innocence PDF.
    
    Args:
        pet_name: Name of the exonerated pet
        verdict: The judge's verdict
        case_summary: Brief summary of the case
    
    Returns:
        PDF file as bytes
    """
    pass
```

## Data Models

```python
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

class DestructionType(Enum):
    KNOCKED_OVER = "knocked_over"
    CHEWED = "chewed"
    SCRATCHED = "scratched"
    TORN = "torn"
    SPILLED = "spilled"
    DISLODGED = "dislodged"
    OTHER = "other"

class VerdictType(Enum):
    INNOCENT = "innocent"
    JUSTIFIED = "justified"
    GUILTY_MITIGATED = "guilty_mitigated"

class BlameTarget(Enum):
    GRAVITY = "gravity"
    OWNER_NEGLIGENCE = "owner_negligence"
    ENVIRONMENTAL_TRIGGER = "environmental_trigger"
    INSTINCT = "instinct"
    OBJECT_INSTABILITY = "object_instability"
    THIRD_PARTY = "third_party"

@dataclass
class CaseResult:
    case_number: str
    timestamp: datetime
    pet_name: str | None
    pet_species: str | None
    evidence_report: EvidenceReport
    prosecution_brief: ProsecutionBrief
    defense_brief: DefenseBrief
    verdict: Verdict
    certificate_pdf: bytes | None
    transcript: str  # Full case transcript
```



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Valid Image Acceptance

*For any* valid image file (JPEG, PNG, GIF, WebP), the evidence analyzer SHALL accept the image without error and return a structured evidence report.

**Validates: Requirements 1.1, 1.3**

### Property 2: Invalid File Rejection

*For any* file that is not a valid image format (e.g., text files, executables, corrupted data), the system SHALL reject the upload and return an error message containing the list of accepted formats.

**Validates: Requirements 1.4**

### Property 3: Evidence Report Schema Completeness

*For any* evidence report generated by the system, the report SHALL contain all required fields: destruction_type, objects_involved, estimated_damage, pet_presence, and scene_description.

**Validates: Requirements 1.3**

### Property 4: Prosecution Brief Completeness

*For any* prosecution brief generated from an evidence report, the brief SHALL contain: charges (non-empty list), opportunity_argument, motive_argument, means_argument, evidence_citations (non-empty list), and recommended_verdict.

**Validates: Requirements 2.1, 2.2, 2.3**

### Property 5: Defense Counter-Argument Coverage

*For any* prosecution brief with N charges, the defense brief SHALL contain at least N counter-arguments addressing those charges.

**Validates: Requirements 3.1**

### Property 6: Defense Blame Redirection Presence

*For any* defense brief, the brief SHALL contain at least one blame redirection with a target from the valid set: gravity, owner_negligence, environmental_trigger, instinct, object_instability, or third_party.

**Validates: Requirements 3.2, 8.1, 8.2**

### Property 7: Defense Brief Schema Completeness

*For any* defense brief generated, the brief SHALL contain: counter_arguments, blame_redirections, mitigating_circumstances, and closing_statement.

**Validates: Requirements 3.3**

### Property 8: Precedent Query Filtering

*For any* query to the precedent database with a specific destruction_type, all returned cases SHALL have a destruction_type matching the query parameter.

**Validates: Requirements 4.2**

### Property 9: Precedent Case Schema Completeness

*For any* precedent case returned from the database, the case SHALL contain: case_name, year, species, destruction_type, and verdict.

**Validates: Requirements 4.3**

### Property 10: Verdict References Both Sides

*For any* verdict rendered by the judge, the reasoning field SHALL reference at least one argument from the prosecution AND at least one argument from the defense.

**Validates: Requirements 5.1**

### Property 11: Verdict Schema Completeness

*For any* verdict generated, the verdict SHALL contain: ruling (from valid enum), reasoning, winning_arguments, and courtroom_declaration.

**Validates: Requirements 5.2**

### Property 12: Verdict Tone Matches Ruling

*For any* verdict with ruling "innocent" or "justified", the courtroom_declaration SHALL contain celebratory language. *For any* verdict with ruling "guilty_mitigated", the courtroom_declaration SHALL contain sympathetic language.

**Validates: Requirements 5.3, 5.4**

### Property 13: Certificate Generation for Favorable Verdicts

*For any* verdict with ruling "innocent" or "justified", the system SHALL generate a certificate that is valid PDF data (starts with PDF magic bytes %PDF).

**Validates: Requirements 6.1, 6.3**

### Property 14: Certificate Content Completeness

*For any* generated certificate PDF, when parsed, the content SHALL include: pet_name (if provided), case_number, date, verdict summary, and a signature line.

**Validates: Requirements 6.2, 6.4**

### Property 15: Case Number Uniqueness

*For any* two cases processed by the system, the case_numbers SHALL be unique.

**Validates: Requirements 6.4**

### Property 16: Case Orchestration Sequence

*For any* completed case, the transcript SHALL contain sections in order: Evidence Analysis, Prosecution, Defense, Verdict.

**Validates: Requirements 7.1, 7.4**

### Property 17: Context Propagation

*For any* completed case, the defense brief SHALL reference content from the prosecution brief, AND the verdict SHALL reference content from both briefs.

**Validates: Requirements 7.2**

### Property 18: Transcript Completeness

*For any* completed case result, the transcript SHALL contain: the evidence report summary, prosecution closing statement, defense closing statement, and the courtroom declaration.

**Validates: Requirements 7.3**

## Error Handling

### Input Validation Errors

| Error Type | Condition | Response |
|------------|-----------|----------|
| `InvalidImageFormat` | File is not JPEG/PNG/GIF/WebP | Return error with accepted formats list |
| `ImageTooLarge` | Image exceeds 10MB | Return error with size limit |
| `EmptyImage` | Image has no data | Return error requesting valid image |

### Agent Errors

| Error Type | Condition | Response |
|------------|-----------|----------|
| `EvidenceAnalysisFailed` | Vision model fails to analyze | Return generic evidence report with "unknown" destruction type |
| `AgentTimeout` | Agent takes >30s | Retry once, then return partial results |
| `ModelError` | Bedrock API error | Log error, return user-friendly message |

### Certificate Generation Errors

| Error Type | Condition | Response |
|------------|-----------|----------|
| `CertificateGenerationFailed` | PDF creation fails | Return case result without certificate, log error |
| `UnfavorableVerdict` | Verdict is guilty_mitigated | Skip certificate generation (expected behavior) |

## Testing Strategy

### Property-Based Testing Framework

The system will use **Hypothesis** for Python property-based testing. Each correctness property will be implemented as a property-based test with a minimum of 100 iterations.

```python
from hypothesis import given, strategies as st, settings

@settings(max_examples=100)
@given(...)
def test_property_name():
    # Property test implementation
    pass
```

### Test Annotation Format

Each property-based test MUST be annotated with:
```python
# **Feature: paw-legal, Property {number}: {property_text}**
```

### Unit Tests

Unit tests will cover:
- Individual tool functions with specific inputs
- Edge cases for image validation
- Precedent database queries with known data
- Certificate PDF structure validation

### Integration Tests

Integration tests will verify:
- End-to-end case processing flow
- Agent coordination and context passing
- Error handling and recovery

### Test Data Generators

```python
# Hypothesis strategies for test data generation
evidence_report_strategy = st.fixed_dictionaries({
    "destruction_type": st.sampled_from(["knocked_over", "chewed", "scratched", "torn"]),
    "objects_involved": st.lists(st.text(min_size=1), min_size=1, max_size=5),
    "estimated_damage": st.sampled_from(["minor", "moderate", "severe"]),
    "pet_presence": st.booleans(),
    "scene_description": st.text(min_size=10),
    "aggravating_factors": st.lists(st.text(min_size=1)),
    "mitigating_factors": st.lists(st.text(min_size=1))
})

blame_target_strategy = st.sampled_from([
    "gravity", "owner_negligence", "environmental_trigger", 
    "instinct", "object_instability", "third_party"
])
```
