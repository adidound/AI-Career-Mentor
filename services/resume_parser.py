import re


SECTION_HEADERS = {
    "skills": "skills",
    "technical skills": "skills",
    "core competencies": "skills",
    "skills and technologies": "skills",
    "technical expertise": "skills",
    "competencies": "skills",
    "experience": "experience",
    "work experience": "experience",
    "professional experience": "experience",
    "employment history": "experience",
    "projects": "projects",
    "personal projects": "projects",
    "education": "education",
    "certifications": "certifications",
    "certifications and licenses": "certifications",
    "licenses and certifications": "certifications",
    "summary": "summary",
    "professional summary": "summary",
    "profile": "summary",
}


def _section_for_heading(line):
    heading = re.sub(r"\s+", " ", line.strip().rstrip(":")).lower()
    return SECTION_HEADERS.get(heading)


def parse_resume_pages(pages):
    """Split extracted page text into sectioned, offset-aware lines."""
    parsed_pages = []

    for page in pages:
        page_number = page["page"]
        text = page["text"]
        current_section = "other"
        sections = []
        current_block = None
        offset = 0

        for line_with_ending in text.splitlines(keepends=True):
            line = line_with_ending.rstrip("\r\n")
            stripped_line = line.strip()
            line_offset = offset + len(line) - len(line.lstrip())
            offset += len(line_with_ending)

            if not stripped_line:
                continue

            heading_section = _section_for_heading(stripped_line)
            inline_content = None
            inline_start = None

            if heading_section is None and ":" in stripped_line:
                heading, content = stripped_line.split(":", 1)
                heading_section = _section_for_heading(heading)
                if heading_section and content.strip():
                    inline_content = content.strip()
                    inline_start = (
                        line_offset
                        + len(heading)
                        + 1
                        + len(content)
                        - len(content.lstrip())
                    )

            if heading_section:
                current_section = heading_section
                current_block = None
                if inline_content is None:
                    continue
                stripped_line = inline_content
                line_offset = inline_start

            if current_block is None or current_block["name"] != current_section:
                current_block = {
                    "name": current_section,
                    "lines": [],
                }
                sections.append(current_block)

            current_block["lines"].append(
                {
                    "text": stripped_line,
                    "start_offset": line_offset,
                }
            )

        parsed_pages.append(
            {
                "page": page_number,
                "sections": sections,
            }
        )

    return parsed_pages
