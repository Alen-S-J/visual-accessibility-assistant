# Visual Accessibility Assistant

An AI-powered browser extension that provides natural-language descriptions of web content for visually impaired users. This tool uses computer vision and NLP to describe images, analyze page layouts, and generate conversational summaries of webpages.

## 🌟 Features

- **Image Captioning**: Automatically generates descriptions for images using multiple AI vision models
- **Layout Analysis**: Provides natural language descriptions of page structure (navigation, sections, content areas)
- **Comprehensive Page Descriptions**: Uses multiple LLM providers to generate conversational summaries
- **Multi-Provider Support**: Choose from 10+ AI providers (OpenAI, Anthropic, Google, Hugging Face, Cohere, Together AI, and more)
- **Screen Reader Support**: Full keyboard navigation and ARIA label enhancements
- **Customizable Verbosity**: Adjust description detail level (concise, moderate, detailed)
- **Text-to-Speech**: Built-in narration support
- **Keyboard Shortcuts**: Quick access via Ctrl+Shift+A and Ctrl+Shift+D
- **Auto-Detection**: Automatically selects best available AI provider based on your API keys

## 🛠 Tech Stack

- **Frontend**: Chrome Extension (JavaScript, HTML, CSS)
- **Backend**: Python Flask API
- **Vision Models**: 
  - Hugging Face Inference API (BLIP2, CLIP)
  - OpenAI GPT-4 Vision
  - Google Cloud Vision
  - Anthropic Claude Vision
  - Local BLIP2 (no API needed)
- **Language Models**: 
  - OpenAI (GPT-4, GPT-3.5)
  - Anthropic Claude
  - Google Gemini
  - Hugging Face Inference API
  - Cohere
  - Together AI
  - Template fallback (no API needed)
- **Web Scraping**: DOM extraction via content scripts

## 📦 Installation

### Prerequisites

- Python 3.8+
- Node.js (optional, for development)
- Chrome/Chromium browser
- 8GB+ RAM (for running vision models)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
# Create .env file from example
cp .env.example .env  # On Windows: copy .env.example .env

# Edit .env and add your API keys
# For free setup, use Hugging Face + Google Gemini
# See backend/AI_PROVIDERS.md for all provider options
```

5. Start the backend server:
```bash
python app.py
```

The API will be available at `http://localhost:5000`

### Chrome Extension Setup

1. Open Chrome and navigate to `chrome://extensions/`

2. Enable "Developer mode" (toggle in top right)

3. Click "Load unpacked" and select the `visual-accessibility-assistant` directory

4. The extension icon should appear in your toolbar

## 🚀 Usage

### Basic Usage

1. Navigate to any webpage
2. Click the extension icon in your toolbar
3. Click "Describe Page" to get a comprehensive description
4. Use "Describe Images" or "Describe Layout" for specific analyses

### Keyboard Shortcuts

- **Ctrl+Shift+A** (Cmd+Shift+A on Mac): Toggle assistant
- **Ctrl+Shift+D** (Cmd+Shift+D on Mac): Describe current page

### Settings

- **Description Verbosity**: Choose between Concise, Moderate, or Detailed
- **Auto-describe on page load**: Automatically describe pages when they load
- **Enable text-to-speech narration**: Have descriptions read aloud

## 📊 Datasets

This project can be enhanced with:

- **VizWiz Dataset**: Image descriptions by/for blind users
- **LAION Dataset**: Web image captioning data
- **Self-curated HTML layouts**: Custom layout analysis training data

## 🏗 Project Structure

```
visual-accessibility-assistant/
├── manifest.json          # Chrome extension manifest
├── popup.html             # Extension popup UI
├── popup.css              # Popup styles
├── popup.js               # Popup logic
├── content.js             # Content script for DOM extraction
├── content.css            # Content script styles
├── background.js          # Background service worker
├── icons/                 # Extension icons
├── backend/
│   ├── app.py            # Flask API server
│   ├── requirements.txt  # Python dependencies
│   └── .env.example     # Environment variables template
└── README.md             # This file
```

## 🔧 Development

### Adding New Features

1. **Image Captioning Enhancement**: Modify `caption_image()` in `backend/app.py`
2. **Layout Analysis**: Extend `extractLayout()` in `content.js`
3. **LLM Integration**: Update `generate_page_description()` in `backend/app.py`

### Model Options

- **Vision Models**: 
  - BLIP2 (default): `Salesforce/blip-image-captioning-base`
  - CLIP: Can be integrated for image understanding
- **Language Models**:
  - GPT-4 (via OpenAI API)
  - LLaMA2 (local, requires setup)
  - Template-based (fallback)

## 🌱 Stretch Goals

- [ ] OCR for embedded text in infographics
- [ ] User personalization (learning user preferences)
- [ ] Offline mode with model quantization
- [ ] Multi-language support
- [ ] Integration with popular screen readers
- [ ] Real-time page change detection
- [ ] Custom description templates

## 🔌 Supported AI Providers

This project supports multiple AI providers for maximum flexibility:

### Vision Providers
- **Hugging Face** (Recommended - Free tier available)
- **OpenAI GPT-4 Vision**
- **Google Cloud Vision**
- **Anthropic Claude Vision**
- **Local BLIP2** (No API needed)

### LLM Providers
- **OpenAI** (GPT-4, GPT-3.5)
- **Anthropic Claude**
- **Google Gemini** (Free tier available)
- **Hugging Face Inference API**
- **Cohere** (Free tier available)
- **Together AI**
- **Template** (Fallback, no API needed)

See [backend/AI_PROVIDERS.md](backend/AI_PROVIDERS.md) for detailed setup instructions and API key configuration.

## 🤝 Contributing

This is a research/educational project. Contributions welcome!

## 📝 License

MIT License - feel free to use and modify for accessibility purposes.

## 🌍 Impact

This project aims to make the web more accessible for visually impaired users by leveraging AI to provide rich, contextual descriptions of web content. It demonstrates the potential of AI for social good and real-world accessibility solutions.

## 🙏 Acknowledgments

- VizWiz Dataset contributors
- Salesforce for BLIP2 model
- OpenAI for GPT-4 API
- The accessibility community for inspiration and feedback

