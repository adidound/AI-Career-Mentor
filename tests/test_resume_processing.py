from io import BytesIO

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from services.candidate_profile import build_candidate_profile
from services.career_scorer import score_role
from services.resume_parser import parse_resume_pages
from services.resume_pdf_extractor import extract_pdf_pages
from services.resume_skill_extractor import extract_resume_skills


def make_empty_pdf():
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def make_text_pdf():
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    font_reference = writer._add_object(font)
    page[NameObject("/Resources")] = DictionaryObject(
        {
            NameObject("/Font"): DictionaryObject(
                {NameObject("/F1"): font_reference}
            )
        }
    )
    content = DecodedStreamObject()
    content.set_data(
        b"BT /F1 12 Tf 72 720 Td "
        b"(TECHNICAL SKILLS) Tj 0 -18 Td (Python and SQL) Tj ET"
    )
    page[NameObject("/Contents")] = writer._add_object(content)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def test_candidate_profile_counts_canonical_skill_once_and_keeps_evidence():
    mentions = [
        {
            "raw_skill": "ML",
            "evidence": {
                "page": 1,
                "section": "skills",
                "excerpt": "ML",
                "start": 10,
                "end": 12,
                "matched_skill_count": 1,
            },
        },
        {
            "raw_skill": "machine learning",
            "evidence": {
                "page": 2,
                "section": "projects",
                "excerpt": "Built a machine learning model.",
                "start": 20,
                "end": 36,
                "matched_skill_count": 1,
            },
        },
    ]

    profile = build_candidate_profile(mentions)

    assert profile["canonical_skills"] == ["machine learning"]
    assert len(profile["skills"]) == 1
    assert profile["skills"][0]["extracted_skills"] == [
        "ML",
        "machine learning",
    ]
    assert len(profile["skills"][0]["evidence"]) == 2
    assert profile["skills"][0]["proficiency"] is None


def test_proficiency_requires_one_explicit_unambiguous_level():
    explicit = {
        "raw_skill": "Python",
        "evidence": {
            "page": 1,
            "section": "skills",
            "excerpt": "Advanced Python",
            "start": 9,
            "end": 15,
            "matched_skill_count": 1,
        },
    }
    ambiguous = {
        "raw_skill": "Python",
        "evidence": {
            "page": 2,
            "section": "experience",
            "excerpt": "Beginner to expert in Python",
            "start": 20,
            "end": 26,
            "matched_skill_count": 1,
        },
    }

    assert build_candidate_profile([explicit])["skills"][0]["proficiency"] == (
        "advanced"
    )
    assert build_candidate_profile([explicit, ambiguous])["skills"][0][
        "proficiency"
    ] is None


def test_resume_parser_tracks_sections_and_page_offsets():
    parsed = parse_resume_pages(
        [{"page": 3, "text": "TECHNICAL SKILLS\nPython, SQL\nProjects\nBuilt APIs"}]
    )

    assert parsed[0]["page"] == 3
    assert parsed[0]["sections"][0]["name"] == "skills"
    assert parsed[0]["sections"][0]["lines"][0] == {
        "text": "Python, SQL",
        "start_offset": 17,
    }
    assert parsed[0]["sections"][1]["name"] == "projects"


def test_extractor_matches_whole_skill_terms_and_retains_occurrences():
    parsed = parse_resume_pages(
        [
            {
                "page": 1,
                "text": "Skills\nPython\nExperience\nUsed Pythonistas.",
            }
        ]
    )

    extracted = extract_resume_skills(parsed)

    assert [
        mention["raw_skill"].lower()
        for mention in extracted
        if mention["raw_skill"].lower() == "python"
    ] == ["python"]
    assert extracted[0]["evidence"]["page"] == 1


def test_pdf_extractor_rejects_pdf_without_selectable_text():
    pdf_bytes = make_empty_pdf()

    try:
        extract_pdf_pages(pdf_bytes)
    except ValueError as error:
        assert "No selectable text" in str(error)
    else:
        raise AssertionError("Expected textless PDF to be rejected")


def test_pdf_extractor_reads_selectable_text_for_resume_pipeline():
    pages = extract_pdf_pages(make_text_pdf())
    parsed_pages = parse_resume_pages(pages)
    extracted = extract_resume_skills(parsed_pages)
    profile = build_candidate_profile(extracted)

    assert pages[0]["text"].startswith("TECHNICAL SKILLS")
    assert profile["canonical_skills"] == ["python", "sql"]
    assert all(skill["evidence"] for skill in profile["skills"])


def test_existing_scorer_formula_and_duplicate_count_remain_unchanged():
    import pandas as pd

    role_data = pd.DataFrame(
        {
            "normalized_title": ["data analyst", "data analyst"],
            "canonical_skill": ["python", "sql"],
            "weight": [3.0, 1.0],
        }
    )
    role_families = pd.DataFrame(
        {"normalized_title": ["data analyst"], "role_family": ["Data"]}
    )
    role_levels = pd.DataFrame(
        {"normalized_title": ["data analyst"], "role_level": ["Entry"]}
    )

    result = score_role(
        ["python", "python"],
        role_data,
        role_families,
        role_levels,
    )

    assert result["Weighted Coverage"] == 75.0
    assert result["Skill Coverage"] == 50.0
    assert result["Technical Fitness"] == 67.5
    assert result["Matched Skills"] == ["python"]
