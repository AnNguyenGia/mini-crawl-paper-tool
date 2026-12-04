"""Document extractor implementations (Branch 2B)."""

from __future__ import annotations

from ukmcp.extractors.documents.docling import DoclingExtractor
from ukmcp.extractors.documents.local_reader import LocalDocumentReader
from ukmcp.extractors.documents.markitdown import MarkItDownExtractor
from ukmcp.extractors.documents.pymupdf import PyMuPDFExtractor
from ukmcp.extractors.documents.source_code import SourceCodeExtractor

__all__ = [
    "DoclingExtractor",
    "LocalDocumentReader",
    "MarkItDownExtractor",
    "PyMuPDFExtractor",
    "SourceCodeExtractor",
]
