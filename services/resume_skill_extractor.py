import csv
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CANONICAL_MAP_PATH = BASE_DIR / "data" / "canonical_skill_map.csv"
ROLE_SKILL_VOCABULARY_PATH = (
    BASE_DIR / "data" / "role_skill_vocabulary.csv"
)


def load_skill_vocabulary():
    """Load known raw terms for matching without canonicalizing them."""
    vocabulary = set()

    with open(
        CANONICAL_MAP_PATH,
        "r",
        encoding="utf-8",
        newline="",
    ) as file:
        reader = csv.DictReader(file)
        if not {"raw_skill", "canonical_skill"}.issubset(
            reader.fieldnames or []
        ):
            raise ValueError(
                "canonical_skill_map.csv must contain raw_skill "
                "and canonical_skill columns."
            )

        for row in reader:
            raw_skill = (row.get("raw_skill") or "").strip()
            canonical_skill = (row.get("canonical_skill") or "").strip()
            if raw_skill:
                vocabulary.add(raw_skill.casefold())
            if canonical_skill:
                vocabulary.add(canonical_skill.casefold())

    with open(
        ROLE_SKILL_VOCABULARY_PATH,
        "r",
        encoding="utf-8",
        newline="",
    ) as file:
        reader = csv.DictReader(file)
        if "skill" not in (reader.fieldnames or []):
            raise ValueError(
                "role_skill_vocabulary.csv must contain a skill column."
            )

        for row in reader:
            skill = (row.get("skill") or "").strip()
            if skill:
                vocabulary.add(skill.casefold())

    return sorted(vocabulary, key=lambda skill: (-len(skill), skill.lower()))


def _compile_skill_pattern(skill):
    escaped_skill = re.escape(skill).replace(r"\ ", r"\s+")
    return re.compile(
        r"(?<![A-Za-z0-9])"
        + escaped_skill
        + r"(?![A-Za-z0-9])",
        re.IGNORECASE,
    )


SKILL_PATTERNS = [
    (skill, _compile_skill_pattern(skill))
    for skill in load_skill_vocabulary()
]


def extract_resume_skills(parsed_pages):
    """Return one raw skill mention and evidence record per text occurrence."""
    extracted = []

    for page in parsed_pages:
        page_number = page["page"]
        for section in page["sections"]:
            section_name = section["name"]
            for line in section["lines"]:
                line_text = line["text"]
                line_start = line["start_offset"]
                matches = []

                for raw_skill, pattern in SKILL_PATTERNS:
                    normalized_length = len(
                        re.sub(r"[^a-z0-9]", "", raw_skill.lower())
                    )
                    if normalized_length < 3 and section_name != "skills":
                        continue

                    for match in pattern.finditer(line_text):
                        matches.append(
                            {
                                "raw_skill": raw_skill,
                                "start": line_start + match.start(),
                                "end": line_start + match.end(),
                            }
                        )

                matched_skill_count = len(matches)
                for match in matches:
                    context_start = max(0, match["start"] - line_start - 120)
                    context_end = min(
                        len(line_text),
                        match["end"] - line_start + 120,
                    )
                    extracted.append(
                        {
                            "raw_skill": match["raw_skill"],
                            "evidence": {
                                "page": page_number,
                                "section": section_name,
                                "excerpt": line_text[
                                    context_start:context_end
                                ].strip(),
                                "start": match["start"],
                                "end": match["end"],
                                "matched_skill_count": matched_skill_count,
                            },
                        }
                    )

    return extracted
