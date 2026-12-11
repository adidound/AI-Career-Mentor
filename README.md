# AI Career Mentor 🚀

**An AI-Powered Personalized Career Guidance and Skill-Gap Analysis Platform**

AI Career Mentor is a web-based career guidance platform designed to help students and early-career professionals identify suitable career opportunities based on their skills, educational background, interests, and career aspirations.

The system analyzes user profiles, normalizes skills, recommends suitable career families and job roles, identifies skill gaps, and provides personalized learning guidance.

## ✨ Key Features

- **User Authentication:** Account registration, login, and secure password hashing using Argon2.
- **Career Profile Management:** Maintain personal information, education, skills, and resumes.
- **Resume Analysis:** Extract relevant information and skills from PDF and DOCX resumes.
- **Skill Normalization:** Map different skill representations to standardized canonical skills.
- **Career Family Classification:** Identify and rank relevant career families based on user skills.
- **Role Recommendations:** Recommend suitable professional roles with suitability scores and role levels.
- **Interactive Career Analytics:** Explore career-family rankings and suitable roles through Plotly visualizations.
- **Skill-Gap Analysis:** Identify existing and missing skills for selected career paths.
- **Learning Roadmap:** Explore skill-development priorities and learning recommendations.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| Pandas | Data processing |
| Plotly | Interactive visualizations |
| Argon2 | Password hashing |
| PDF/DOCX libraries | Resume processing |
| CSS | UI customization |
| Git & GitHub | Version control |

## 🏗️ Project Architecture

The application follows a modular architecture consisting of:

1. **Presentation Layer:** Streamlit interface, navigation, profiles, and visualizations.
2. **Authentication Layer:** User registration, login, and session management.
3. **Data Processing Layer:** Resume extraction, skill identification, and normalization.
4. **Recommendation Layer:** Career matching, family classification, suitability scoring, and skill-gap analysis.
5. **Visualization Layer:** Interactive charts and career-role exploration.

## 💻 Installation and Setup

### Prerequisites

- Python
- Git
- Visual Studio Code or another Python IDE

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd AI-Career-Mentor
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure API Credentials

If required by the configured external services, create:

```text
.streamlit/secrets.toml
```

Add the API credentials using the exact configuration keys expected by the application.

**Important:** Never commit API keys, passwords, or `secrets.toml` to GitHub. Use your own credentials.

### 5. Database Configuration

Ensure the configured database is accessible and that the application's existing initialization and persistence mechanisms are available.

## ▶️ Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, typically:

```text
http://localhost:8501
```

## 📁 Project Structure

The repository is organized into modules for application interface, authentication, profile management, data processing, career recommendations, and visualization.

```text
AI-Career-Mentor/
│
├── app.py
├── services/
├── ui/
├── tests/
├── data/
├── requirements.txt
├── .gitignore
└── README.md
```

Refer to the repository for the complete directory structure.

## 🔐 Security

- Passwords are hashed using Argon2.
- User profiles are associated with authenticated accounts.
- Sensitive credentials are maintained outside version control.
- Profile access and modifications should respect user ownership.

## 🎓 Project Information

- **Project:** AI Career Mentor
- **Domain:** Artificial Intelligence, Career Guidance, and Data Analytics
- **Application:** Web-Based Career Intelligence Platform
- **Objective:** To provide personalized, skill-based career recommendations and help users identify and address skill gaps.

**Repository:** Add your GitHub repository URL here.

---

*Developed as an academic engineering project focused on intelligent career guidance, skill-based recommendations, and personalized career development.*