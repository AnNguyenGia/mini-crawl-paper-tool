"""STEP 3 (Synthesizer & Long Context Packager) package exports."""

from __future__ import annotations

from ukmcp.synthesis.citations import CitationValidator
from ukmcp.synthesis.context_budget import BudgetAllocation, ContextBudgetManager
from ukmcp.synthesis.deduplication import ContentDeduplicator
from ukmcp.synthesis.integrity import IntegrityGuard, ProtectedTextBundle, validate_integrity
from ukmcp.synthesis.packager import XMLContextPackager, package_context
from ukmcp.synthesis.service import SynthesisService, synthesize

__all__ = [
    "BudgetAllocation",
    "CitationValidator",
    "ContentDeduplicator",
    "ContextBudgetManager",
    "IntegrityGuard",
    "ProtectedTextBundle",
    "SynthesisService",
    "XMLContextPackager",
    "package_context",
    "synthesize",
    "validate_integrity",
]
