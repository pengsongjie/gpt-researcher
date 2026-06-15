"""Common file I/O helpers shared across the codebase.

Both ``backend/utils.py`` and ``multi_agents/agents/utils/file_formats.py``
previously contained duplicate implementations of these helpers.  This module
is the single source of truth.
"""

import aiofiles
import urllib
import mistune


async def write_to_file(filename: str, text: str) -> None:
    """Asynchronously write *text* to *filename* in UTF-8 encoding."""
    if not isinstance(text, str):
        text = str(text)
    text_utf8 = text.encode("utf-8", errors="replace").decode("utf-8")
    async with aiofiles.open(filename, "w", encoding="utf-8") as file:
        await file.write(text_utf8)


async def write_md_to_word(text: str, file_path: str) -> str:
    """Convert Markdown *text* to a DOCX file at *file_path*.

    Returns the URL-encoded file path on success, or ``""`` on failure.
    """
    try:
        from htmldocx import HtmlToDocx
        from docx import Document

        html = mistune.html(text)
        doc = Document()
        HtmlToDocx().add_html_to_document(html, doc)
        doc.save(file_path)
        print(f"Report written to {file_path}")
        return urllib.parse.quote(file_path)
    except Exception as e:
        print(f"Error in converting Markdown to DOCX: {e}")
        return ""
