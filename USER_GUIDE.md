# AI Career Mentor --- User Guide

## 1. Introduction

AI Career Mentor is a web-based career guidance application for students
and early-career professionals. It uses a user's profile and skills to
identify relevant career families and roles, highlight skill gaps, and
provide learning guidance.

This guide explains how to set up the application and use its main
features.

## 2. Requirements

-   Python installed on your computer
-   Git
-   Visual Studio Code or another Python IDE
-   Internet access for installing dependencies and using any configured
    external services

## 3. Installation

### Step 1: Clone the repository

``` bash
git clone <YOUR_REPOSITORY_URL>
cd <PROJECT_DIRECTORY>
```

Replace the placeholders with your actual GitHub repository URL and
directory name.

### Step 2: Create a virtual environment

``` bash
python -m venv venv
```

Activate it in Windows PowerShell:

``` powershell
.\venv\Scripts\Activate.ps1
```

On macOS or Linux:

``` bash
source venv/bin/activate
```

### Step 3: Install dependencies

``` bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4: Configure secrets, if required

If the application uses Streamlit secrets for external API credentials,
create:

``` text
.streamlit/secrets.toml
```

Add the configuration keys expected by the application code. Use your
own credentials. Never commit this file or share its contents publicly.

### Step 5: Check database configuration

Ensure the database configured by the project is accessible and that the
application's existing initialization process can run. Do not delete or
replace an existing database as a troubleshooting shortcut.

## 4. Start the application

From the project directory, with the virtual environment activated, run:

``` bash
streamlit run app.py
```

Open the local address printed in the terminal, usually:

``` text
http://localhost:8501
```

To stop the application, press `Ctrl+C` in the terminal.

## 5. Using the application

### 5.1 Register and log in

1.  Open the application.
2.  Choose the registration option if you do not already have an
    account.
3.  Enter the requested account details and create a password.
4.  Log in using your registered credentials.

Passwords are hashed using Argon2 rather than stored as plain text.

### 5.2 Create or update your career profile

Open **My Profile**.

Depending on the options shown in the application, provide profile
information using one of the available skill-input methods:

-   **Manual skills:** Enter your technical and professional skills.
-   **Resume upload:** Upload a supported PDF or DOCX resume for
    processing and skill extraction.

The profile workspace also supports updating personal details, managing
skills, and replacing a resume. Review the information before saving
changes.

### 5.3 Explore career matches

Open **Career Matches** to view ranked career-family recommendations and
suitable roles.

Explore the interactive chart to select a career family and view the
roles associated with it. Use the available show-all or reset controls
to return to the broader results.

Role information may include technical fitness, career suitability,
family type, family-adjusted suitability, and role level, depending on
the results available for the profile.

### 5.4 Review skill gaps

Open **Skill Gap Analysis** and choose a recommended career family or
role.

Review the comparison between skills already present in the profile and
skills associated with the selected career direction. Use the identified
missing skills and priorities to understand areas for development.

### 5.5 Explore the learning roadmap

Open **Learning Roadmap** to review suggested learning priorities and
development steps associated with the selected career direction.

Learning-resource availability and links depend on the resources
returned by the application's configured recommendation process.

### 5.6 Review career insights

Open **Career Insights** to explore additional information presented by
the application about career suitability and potential professional
directions.

### 5.7 Maintain your profile

Return to **My Profile** when you need to update personal information,
edit skills, or replace your resume. Save changes so that the updated
profile can be used in subsequent analysis.

## 6. Troubleshooting

### A module is missing

Activate the project's virtual environment and reinstall the declared
dependencies:

``` bash
python -m pip install -r requirements.txt
```

### The application cannot start

Run:

``` bash
python -m streamlit run app.py
```

Read the terminal error and check that the virtual environment is active
and dependencies are installed.

### An API or secrets error appears

Check that the expected `.streamlit/secrets.toml` file exists, uses
valid TOML syntax, and contains the exact key names referenced by the
application. Do not paste credentials into public issues or chat
messages.

### A profile cannot be loaded or saved

Check the configured database connection, initialization process, and
terminal error. Do not delete database files or user records to attempt
a quick fix.

### Resume processing fails

Confirm that the uploaded document is in a supported format (PDF or
DOCX) and is readable. Scanned or unusually formatted documents may not
yield complete text extraction.

## 7. Security and good practices

-   Keep `.streamlit/secrets.toml` and all credentials out of Git.
-   Do not share account passwords or private user information.
-   Use your own API credentials where required.
-   Do not modify or delete database records unless you understand the
    impact.
-   Keep dependencies installed inside the project's virtual
    environment.

## 8. Support and project information

For code-level issues, consult the project repository and its issue or
team communication process.

**Project:** AI Career Mentor\
**Application framework:** Streamlit\
**Primary purpose:** Skill-based career exploration, role
recommendations, skill-gap analysis, and learning guidance.
