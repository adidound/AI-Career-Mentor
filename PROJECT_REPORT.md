# AI Career Mentor

## Project Report

**Project domain:** Artificial Intelligence, Career Guidance, and Data
Analytics\
**Application type:** Web-based career intelligence platform\
**Technology foundation:** Python and Streamlit

> **Preparation note:** This report is based on the project description,
> README content, and implementation details shared by the project team
> in the conversation. Exact dataset versions, database engine/schema,
> external API names, model names, numerical evaluation results, and
> institutional details were not supplied. Those details are
> deliberately not invented. Replace the marked placeholders and verify
> implementation-specific statements against the final source code
> before submitting this report.

------------------------------------------------------------------------

## Abstract

Choosing a suitable career path can be difficult for students and
early-career professionals. General career guidance may not adequately
connect an individual's current skills with the competencies expected in
specific professional roles. AI Career Mentor is a web-based career
guidance platform intended to make this process more structured and
personalized.

The application allows users to register and maintain a career profile
using manually entered skills or information extracted from a resume. It
processes and normalizes skill information, compares the resulting
profile with career-role requirements, ranks relevant career families,
and presents suitable roles. It also provides skill-gap analysis and
learning guidance to help users understand areas that may require
further development.

The system is implemented using Python and Streamlit, with Pandas for
data handling and Plotly for interactive visualizations. Account
passwords are protected using Argon2 password hashing. The application
is organized into interface, authentication and profile management,
data-processing, recommendation, and visualization responsibilities.

The project aims to support career exploration and skill development.
Its recommendations are intended as decision-support information rather
than a guarantee of employment or a substitute for professional career
counselling.

## 1. Introduction

Career selection involves understanding personal capabilities and
comparing them with the skills and responsibilities associated with
different occupations. Students may know some of their technical skills
but may not know which roles use those skills, what competencies are
missing, or how to plan their learning.

AI Career Mentor addresses this problem through a skill-oriented career
guidance workflow. It brings profile management, resume-based skill
input, career-family recommendations, role exploration, skill-gap
analysis, and learning guidance into one application.

The project focuses on making career exploration more understandable by
presenting recommendations and the reasoning-related information
available in the system through a user-facing interface.

## 2. Problem Statement

Students and early-career professionals may face difficulty in:

-   Identifying career directions that align with their existing skills.
-   Understanding the relationship between skills and professional
    roles.
-   Recognizing differences between their current competencies and role
    requirements.
-   Prioritizing skills that need further development.
-   Finding a structured path from their current profile towards a
    career objective.

A system is therefore needed to organize user skill information, compare
it with career-role information, and present relevant career options and
skill-development guidance.

## 3. Objectives

The main objectives of AI Career Mentor are:

1.  Provide account-based access to a personalized career profile.
2.  Support manual skill entry and resume-based profile input.
3.  Extract and standardize skill information for consistent comparison.
4.  Identify and rank relevant career families.
5.  Recommend suitable professional roles within relevant career
    families.
6.  Compare user skills with role-related skill requirements.
7.  Identify missing skills and development priorities.
8.  Present career results through interactive visualizations.
9.  Provide learning-roadmap guidance to support skill development.

## 4. Scope

### 4.1 Included functionality

The project covers:

-   User registration, login, and logout.
-   Password hashing using Argon2.
-   User-specific career profile persistence.
-   Manual skill input.
-   Resume upload and text/skill extraction for supported PDF and DOCX
    files.
-   Skill normalization and canonical skill representation.
-   Career-family classification and ranking.
-   Suitable role recommendations and suitability-related fields.
-   Interactive career-family and role exploration.
-   Skill-gap analysis.
-   Learning-roadmap and career-insight views.

### 4.2 Scope boundaries

The application provides career exploration and decision support. Its
recommendations depend on the quality and coverage of the profile
information and career-role data available to it. A recommendation
should not be interpreted as a guarantee of employment, salary,
admission, or professional success.

The precise behavior of external learning-resource services, the
completeness of course links, and the coverage of every occupation
should be described according to the final deployed implementation.

## 5. Technology Stack

  -----------------------------------------------------------------------
  Technology or library               Role in the project
  ----------------------------------- -----------------------------------
  Python                              Main programming language

  Streamlit                           Web application and user interface

  Pandas                              Tabular data processing

  NumPy                               Numerical operations, where used

  Plotly                              Interactive charts and
                                      visualizations

  pypdf                               PDF text extraction

  python-docx                         DOCX document processing

  Requests                            HTTP requests to configured
                                      services

  argon2-cffi                         Argon2 password hashing

  scikit-learn                        Machine-learning utilities, where
                                      used by the implementation

  Git and GitHub                      Version control and team
                                      collaboration
  -----------------------------------------------------------------------

Only libraries used directly by the final source code should be
described as direct application dependencies. The exact versions are
maintained in `requirements.txt`.

## 6. System Architecture

The application is organized into functional layers. The following is a
logical view of the responsibilities; it is not a claim that the
codebase implements these as separately deployed services.

### 6.1 Presentation layer

The Streamlit interface provides the user-facing pages and navigation.
It presents account access, profile management, career matches,
skill-gap results, learning guidance, and career insights.

### 6.2 Authentication and profile layer

This area handles account registration and login, password verification,
session-related behavior, and user-specific profile retrieval and
updates. Passwords are hashed using Argon2 rather than stored as plain
text.

### 6.3 Input and data-processing layer

The system accepts profile details and skills entered by the user or
obtained through supported resume processing. Resume text is extracted
from supported document formats, and relevant skills are prepared for
downstream analysis.

### 6.4 Skill normalization layer

Skill normalization maps different names or representations of a skill
to a standardized canonical representation where a mapping is available.
This helps make comparisons more consistent. For example, variations
such as "JS" and "JavaScript" may be mapped to the same canonical skill
when supported by the project's mapping rules.

### 6.5 Recommendation layer

The recommendation workflow compares the user's processed skill profile
with career-role information. It produces career-family rankings and
suitable-role results using the project's configured matching and
scoring logic.

### 6.6 Visualization layer

Plotly visualizations and Streamlit tables present career-family
rankings and role information. Interactive selection allows users to
explore roles associated with a selected career family.

## 7. Functional Modules

### 7.1 User authentication

Users can register and log in using their account credentials. Password
hashing is implemented using Argon2 through the `argon2-cffi` package.
The profile workflow is associated with the authenticated user rather
than relying on a user-supplied email lookup as the basis for profile
ownership.

### 7.2 Career profile management

The profile module maintains the information used by the recommendation
workflow. Users can provide personal and educational information, career
stage, interests, and skills. The profile interface supports manual
skill entry or resume-based input, as exposed by the current
application.

Users can update profile details, manage skills, and replace a resume.
Profile persistence allows the information to be available beyond a
single interface interaction.

### 7.3 Resume processing

The application supports PDF and DOCX resume input as described by the
project. PDF extraction uses `pypdf`; DOCX processing uses
`python-docx`. Extracted text is used as input to the project's
information and skill extraction process.

Extraction quality can depend on document structure, text encoding, and
whether the PDF contains selectable text. The report should not claim
perfect extraction from scanned documents unless OCR is implemented and
verified.

### 7.4 Skill extraction and canonical normalization

The system identifies skills from the available profile input and
normalizes supported variations to canonical skill names.
Canonicalization is important because the same competency can be
expressed in different ways across resumes and role descriptions.

The normalized representation is used by subsequent matching and
skill-gap processes. The exact mapping coverage and extraction accuracy
should be measured separately if quantitative evaluation is required.

### 7.5 Career-family classification and ranking

The system groups and ranks career directions using the project's
career-role information and matching workflow. Example career-family
areas described by the application include Software Engineering,
AI/Machine Learning, Data/Analytics, Cloud/Infrastructure,
Cybersecurity, DevOps/SRE, Database, Mobile Development, Research, and
Enterprise/Business Systems.

The ranking is intended to help users explore broad career directions
before examining individual roles. The exact family catalogue and
ranking formula should be documented from the final implementation.

### 7.6 Suitable-role recommendations

Within relevant career families, the application presents suitable
professional roles. Displayed fields can include:

-   Technical Fitness
-   Career Suitability
-   Family Type
-   Family Adjusted Suitability
-   Role Level

These fields provide different views of the role-matching results. Their
precise definitions and calculation formulas must be taken from the
corresponding implementation and should not be inferred from their
labels alone.

### 7.7 Interactive career analytics

The Career Matches interface uses Plotly to display ranked career-family
results. Users can explore the chart, select a family, and inspect the
associated role information. Show-all and reset interactions support
returning to the broader result set.

### 7.8 Skill-gap analysis

The skill-gap module compares skills in the user's profile with skills
associated with a selected career family or role. It identifies skills
already present and skills that may need development. The result helps
users understand the difference between their current profile and the
selected career direction.

### 7.9 Learning roadmap and career insights

The learning-roadmap interface organizes development guidance around
skills and career directions. Career insights provide additional
information about the recommendations presented by the application. Any
external course or learning-resource links depend on the availability
and correctness of the configured resource-recommendation process.

## 8. Application Workflow

The high-level workflow is:

1.  The user opens the Streamlit application.
2.  The user registers or logs in.
3.  The application loads or creates the user's career profile.
4.  The user enters skills manually or uploads a supported resume.
5.  The application processes the input and prepares skill information.
6.  Supported skill variations are normalized into canonical skills.
7.  The recommendation workflow compares the profile with career-role
    information.
8.  The application ranks relevant career families and presents suitable
    roles.
9.  The user explores career matches through interactive charts and
    tables.
10. The user selects a career direction to review skill gaps.
11. The user explores learning guidance and updates the profile when
    needed.

## 9. Methodology

The project follows a profile-to-recommendation workflow.

### 9.1 Profile acquisition

User information and skill inputs are collected through the profile
interface. The user may enter skills manually or provide a supported
resume.

### 9.2 Input processing

Resume documents are processed to obtain text. The system prepares the
extracted or manually entered information for skill identification.

### 9.3 Skill standardization

Identified skills are normalized using the project's canonical skill
mappings. This reduces inconsistency caused by spelling, abbreviations,
and alternate names where mappings exist.

### 9.4 Career matching

The normalized profile is evaluated against the available career-role
information. The application's matching and ranking logic produces
career-family and role recommendations.

### 9.5 Skill-gap identification

For a selected career direction, the system compares the profile's
skills with the associated required or relevant skills and identifies
gaps.

### 9.6 Presentation of results

The results are shown through Streamlit pages, Plotly visualizations,
and role/skill information. The user can explore results and use them to
plan further learning.

> **Implementation detail to complete:** Add the exact formulas,
> weights, thresholds, data sources, role-family mapping rules, and
> role-level logic from the final code. These are intentionally not
> fabricated in this report.

## 10. Testing and Validation

The project repository includes tests associated with authentication,
persistence/resources, dark chart theming, and profile-workspace
behavior, as reflected in the test files shared by the team.

Testing should cover the following areas:

  -----------------------------------------------------------------------
  Area                                Suggested validation
  ----------------------------------- -----------------------------------
  Authentication                      Registration, login, password
                                      verification, and invalid
                                      credentials

  Profile persistence                 Saving, retrieving, and updating a
                                      user's profile

  User isolation                      Confirming that a user cannot
                                      access another user's profile

  Resume processing                   Supported PDF/DOCX input and
                                      extraction failures

  Skill normalization                 Known aliases map to the expected
                                      canonical skills

  Career recommendations              Ranking output and role results for
                                      representative profiles

  Skill-gap analysis                  Existing and missing skill
                                      identification

  UI and charts                       Theme consistency, chart rendering,
                                      selection, and reset behavior

  Learning resources                  Validate that displayed resource
                                      links resolve to the intended
                                      learning content
  -----------------------------------------------------------------------

Do not insert pass rates, accuracy percentages, performance timings, or
claims that all tests pass unless those results have been measured and
recorded. Add the actual test command and output from the final project
environment before submission.

## 11. Security and Data Management

The project uses Argon2 password hashing through `argon2-cffi`.
Sensitive API credentials are intended to be stored locally through the
application's secrets configuration rather than committed to the
repository.

Recommended practices include:

-   Never store plain-text passwords.
-   Keep `.streamlit/secrets.toml` out of version control.
-   Do not expose API keys or database credentials in logs or
    screenshots.
-   Associate profile records with the authenticated user.
-   Enforce ownership checks when retrieving or modifying profiles.
-   Preserve existing user and profile records during updates.
-   Keep local virtual environments and generated secrets out of Git
    commits.

## 12. Limitations

The quality of recommendations depends on the completeness and accuracy
of user-entered information, resume extraction, canonical skill
mappings, and career-role data.

Potential limitations include:

-   Resumes may contain layouts or scanned content that are difficult to
    extract.
-   Skill aliases not represented in the canonical mapping may remain
    unmatched.
-   A user's skills alone may not capture experience, aptitude,
    preferences, or all contextual factors relevant to career choice.
-   Career recommendations are dependent on the role catalogue and
    matching logic available to the application.
-   Learning-resource recommendations and links require validation and
    may vary with external service availability.
-   Suitability scores should be interpreted according to their
    implemented definitions and should not be treated as probabilities
    of employment.

## 13. Future Enhancements

Potential improvements, subject to project priorities, include:

-   Broader and regularly validated career-role and skill coverage.
-   Improved resume extraction for complex and scanned documents, if OCR
    is added.
-   More detailed career-transition guidance.
-   Improved validation of learning-resource links and course relevance.
-   Expanded evaluation using representative test profiles and
    expert-reviewed expected results.
-   Additional explainability for career-family and role rankings.
-   Further improvements to accessibility, usability, and deployment
    reliability.

## 14. Conclusion

AI Career Mentor brings together user profile management, resume-based
and manual skill input, skill normalization, career-family ranking, role
recommendations, skill-gap analysis, and learning guidance in a single
web application.

Its central aim is to help students and early-career professionals
connect their current skills with possible career directions and
understand which competencies they may need to develop. The modular
organization of the application supports the separation of interface,
profile handling, data processing, recommendation logic, and
visualization responsibilities.

The system is a career exploration and decision-support tool. Its
usefulness depends on the quality of its input data, mappings,
recommendation logic, and learning resources. Further validation and
expansion can improve the reliability and coverage of its guidance.

------------------------------------------------------------------------

## Project details to complete before submission

-   **Institution:** \[Add institution name\]
-   **Department:** \[Add department\]
-   **Academic year / semester:** \[Add details\]
-   **Project guide:** \[Add guide name\]
-   **Team members:** \[Add names and roll numbers\]
-   **GitHub repository:** \[Add repository URL\]
-   **Database engine and schema:** \[Verify from implementation\]
-   **Career-role data source and version:** \[Add exact source and
    version\]
-   **Recommendation formulas and parameters:** \[Add from source code\]
-   **Test execution results:** \[Add actual command, date, and
    results\]
-   **Screenshots:** \[Add final application screenshots\]
