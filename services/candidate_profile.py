import re

from services.skill_normalizer import normalize_skill, normalize_skills


PROFICIENCY_LEVELS = {
    "beginner": "beginner",
    "novice": "beginner",
    "intermediate": "intermediate",
    "proficient": "proficient",
    "advanced": "advanced",
    "expert": "expert",
}


def _explicit_proficiency(evidence):
    if evidence.get("matched_skill_count") != 1:
        return None, False

    excerpt = evidence.get("excerpt", "").lower()
    found_levels = {
        level
        for term, level in PROFICIENCY_LEVELS.items()
        if re.search(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", excerpt)
    }

    if len(found_levels) == 1:
        return found_levels.pop(), False

    return None, len(found_levels) > 1


def build_candidate_profile(
    extracted_skill_mentions,
    name="",
    education="",
    interests="",
):
    """Normalize extracted mentions and retain all skill evidence."""
    extracted_skill_mentions = list(extracted_skill_mentions)
    canonical_skills = normalize_skills(
        mention["raw_skill"]
        for mention in extracted_skill_mentions
    )
    grouped_mentions = {}

    for mention in extracted_skill_mentions:
        raw_skill = mention["raw_skill"]
        canonical_skill = normalize_skill(raw_skill)
        if not canonical_skill:
            continue

        group = grouped_mentions.setdefault(
            canonical_skill,
            {
                "extracted_skills": set(),
                "evidence": [],
                "proficiency_levels": set(),
                "proficiency_evidence": [],
                "proficiency_conflict": False,
            },
        )
        group["extracted_skills"].add(raw_skill)

        evidence = dict(mention["evidence"])
        evidence["raw_skill"] = raw_skill
        group["evidence"].append(evidence)

        proficiency, has_conflicting_levels = _explicit_proficiency(evidence)
        group["proficiency_conflict"] |= has_conflicting_levels
        if proficiency:
            group["proficiency_levels"].add(proficiency)
            group["proficiency_evidence"].append(evidence)

    skills = []
    for canonical_skill in canonical_skills:
        group = grouped_mentions[canonical_skill]
        proficiency_levels = group["proficiency_levels"]
        proficiency = (
            next(iter(proficiency_levels))
            if len(proficiency_levels) == 1
            and not group["proficiency_conflict"]
            else None
        )
        skills.append(
            {
                "canonical_skill": canonical_skill,
                "extracted_skills": sorted(group["extracted_skills"]),
                "evidence": group["evidence"],
                "proficiency": proficiency,
                "proficiency_evidence": (
                    group["proficiency_evidence"]
                    if proficiency
                    else []
                ),
            }
        )

    return {
        "name": name,
        "education": education,
        "interests": interests,
        "extracted_skills": sorted(
            {
                mention["raw_skill"]
                for mention in extracted_skill_mentions
            }
        ),
        "canonical_skills": canonical_skills,
        "skills": skills,
    }
