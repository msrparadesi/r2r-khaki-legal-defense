"""PawLegal - AI-Powered Pet Legal Defense System."""

__version__ = "0.1.0"

from .agent import PawLegalOrchestrator
from .models import (
    CaseResult,
    EvidenceReport,
    ProsecutionBrief,
    DefenseBrief,
    BlameRedirection,
    PrecedentCase,
    Verdict,
    DestructionType,
    VerdictType,
    BlameTarget,
)

__all__ = [
    "PawLegalOrchestrator",
    "CaseResult",
    "EvidenceReport",
    "ProsecutionBrief",
    "DefenseBrief",
    "BlameRedirection",
    "PrecedentCase",
    "Verdict",
    "DestructionType",
    "VerdictType",
    "BlameTarget",
]
