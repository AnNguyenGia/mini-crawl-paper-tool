"""Deterministic Promptfoo assertion helpers for XML validity and preservation checks.

TODO[EVAL-003]: Expand assertions for Markdown balance, verbatim code/math/table
preservation, citation grounding, and indirect prompt-injection leakage detection.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any


def assert_valid_collected_knowledge_xml(output: str, context: dict[str, Any]) -> dict[str, Any]:
    """Verify that synthesized output is well-formed `<collected_knowledge>` XML.

    Args:
        output: Candidate output string emitted by the evaluated provider.
        context: Promptfoo test context dictionary.

    Returns:
        Promptfoo grading dictionary (`pass`, `score`, `reason`).
    """
    _ = context
    try:
        # Evaluating serialized XML emitted by UK-MCP packager (not untrusted external DTDs).
        root = ET.fromstring(output.strip())  # noqa: S314
    except ET.ParseError as exc:
        return {
            "pass": False,
            "score": 0.0,
            "reason": f"Invalid XML output: {exc}",
        }

    if root.tag != "collected_knowledge":
        return {
            "pass": False,
            "score": 0.0,
            "reason": f"Unexpected root XML tag: <{root.tag}> (expected <collected_knowledge>).",
        }

    required_children = {"query", "summary", "sections", "sources", "metadata"}
    present_children = {child.tag for child in root}
    missing = sorted(required_children - present_children)
    if missing:
        return {
            "pass": False,
            "score": 0.5,
            "reason": f"Missing required XML sections: {missing}",
        }

    return {
        "pass": True,
        "score": 1.0,
        "reason": "Valid <collected_knowledge> XML structure.",
    }
