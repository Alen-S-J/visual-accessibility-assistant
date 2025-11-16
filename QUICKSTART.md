# Quick Start Guide

## 5-Minute Setup

### Step 1: Backend Setup (2 minutes)

```bash
cd backend
python setup.py
```

Or manually:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Step 2: Start Backend Server (1 minute)

```bash
# Make sure virtual environment is activated
python app.py
```

The server will start on `http://localhost:5000`

**Note**: First run will download BLIP2 model (~1GB), which may take a few minutes.

### Step 3: Generate Extension Icons (30 seconds)

```bash
cd icons
python generate_icons.py
```

This creates the required icon files (icon16.png, icon48.png, icon128.png).

### Step 4: Load Chrome Extension (1 minute)

1. Open Chrome
2. Go to `chrome://extensions/`
3. Enable "Developer mode" (top right toggle)
4. Click "Load unpacked"
5. Select the `visual-accessibility-assistant` folder

### Step 5: Test It! (1 minute)

1. Navigate to any website (e.g., `https://example.com`)
2. Click the extension icon
3. Click "Describe Page"
4. Wait for the AI-generated description!

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (needs 3.8+)
- Make sure port 5000 is not in use
- Check that all dependencies installed: `pip list`

### Extension shows errors
- Open Chrome DevTools (F12) and check Console
- Make sure backend is running on `http://localhost:5000`
- Check that extension has necessary permissions

### Images not being described
- First run downloads models - wait a few minutes
- Check backend logs for errors
- Some images may be blocked by CORS - this is normal

### API connection errors
- Verify backend is running: `curl http://localhost:5000/api/health`
- Check CORS settings in `backend/app.py`
- Ensure firewall isn't blocking localhost:5000

## Next Steps

- Add your OpenAI API key to `.env` for GPT-4 descriptions
- Customize verbosity settings in extension popup
- Enable auto-describe for automatic page analysis
- Try keyboard shortcuts: Ctrl+Shift+D to describe page

## Development Mode

For development with auto-reload:

```bash
# Backend with auto-reload
export FLASK_ENV=development
python app.py
```

For extension development:
- Make changes to extension files
- Go to `chrome://extensions/`
- Click reload icon on the extension card

