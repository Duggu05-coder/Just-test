# BodhiniAi - Streamlit Cloud Deployment Instructions

## Files Required for Deployment

1. **streamlit_requirements.txt** - Python dependencies (rename to `requirements.txt` in your deployment)
2. **packages.txt** - System dependencies for OpenCV
3. **secrets_example.toml** - Environment variables template
4. All Python files (app.py, therapy_bot.py, etc.)

## Deployment Steps

### 1. Prepare Your Repository
- Upload all Python files to your GitHub repository
- Rename `streamlit_requirements.txt` to `requirements.txt`
- Include `packages.txt` in the root directory
- Create `.streamlit/config.toml` with server configuration

### 2. Set Up Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Connect your GitHub account
3. Select your repository
4. Set main file as `app.py`

### 3. Configure Secrets
1. In Streamlit Cloud dashboard, go to your app settings
2. Add secrets section with your API keys:
   ```toml
   GOOGLE_API_KEY = "your_api_key_here"
   ```

### 4. Required Configuration Files

**.streamlit/config.toml:**
```toml
[server]
headless = true
address = "0.0.0.0"
port = 8501
```

## Environment Variables Needed
- `GOOGLE_API_KEY` or `GEMINI_API_KEY` (Google Gemini API key)

## Notes
- The app uses `opencv-python-headless` for Streamlit Cloud compatibility
- System packages in `packages.txt` are required for OpenCV functionality
- All user data is processed locally - no external storage required