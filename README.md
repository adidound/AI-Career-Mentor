# AI-Career-Mentor
To run this project firstly run 
1. git clone https://github.com/adidound/AI-Career-Mentor.git in your VS code terminal 
2. Once the repo is cloned execute cd AI-Career-Mentor to ensure you're in the correct folder
3. Once you're in the correct folder execute this command to create a virtual environment python -m venv venv
4. Use this command to activate your virtual environment venv\Scripts\activate
5. Run `pip install -r requirements.txt` to install the required dependencies.
6. streamlit run app.py to run this project. 

## API configuration

Add keys through Streamlit secrets or environment variables:

```toml
# .streamlit/secrets.toml
GEMINI_API_KEY = "..."
TAVILY_API_KEY = "..."
```

`GEMINI_API_KEY` and `TAVILY_API_KEY` are never stored in source code. The
`.streamlit/secrets.toml` file is excluded by `.gitignore`.
