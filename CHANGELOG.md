# Changelog

## Multi-Provider AI Support Update

### Added Support for Multiple AI Providers

This update adds comprehensive support for multiple AI providers, giving you flexibility to choose the best option for your needs and budget.

#### Vision Providers (Image Captioning)
- ✅ **Hugging Face Inference API** - Free tier available, recommended for most users
- ✅ **OpenAI GPT-4 Vision** - Premium quality, paid service
- ✅ **Google Cloud Vision API** - Good alternative with free tier
- ✅ **Anthropic Claude Vision** - High quality, paid service
- ✅ **Local BLIP2** - No API needed, runs locally (downloads ~1GB model)

#### LLM Providers (Text Generation)
- ✅ **OpenAI** (GPT-4, GPT-3.5) - Most popular, paid
- ✅ **Anthropic Claude** - Excellent for long context, paid
- ✅ **Google Gemini** - Free tier available, good quality
- ✅ **Hugging Face Inference API** - Free tier, open source models
- ✅ **Cohere** - Free tier available
- ✅ **Together AI** - Access to open source models, paid
- ✅ **Template Fallback** - No API needed, basic functionality

### New Features

1. **Auto-Detection Mode**: Automatically selects the best available provider based on your API keys
2. **Flexible Configuration**: Choose providers explicitly or let the system auto-detect
3. **Provider Documentation**: Comprehensive guide in `backend/AI_PROVIDERS.md`
4. **Health Check Endpoint**: Shows which providers are active
5. **Graceful Fallbacks**: System falls back to template provider if APIs fail

### Files Added/Modified

**New Files:**
- `backend/ai_providers.py` - Complete provider system with 10+ AI integrations
- `backend/AI_PROVIDERS.md` - Detailed provider setup guide
- `backend/.env.example` - Updated with all provider options

**Modified Files:**
- `backend/app.py` - Refactored to use provider system
- `backend/requirements.txt` - Added new dependencies (anthropic, google-generativeai, cohere)
- `README.md` - Updated with multi-provider information

### Migration Guide

**For existing users:**

1. Update your `.env` file:
   ```bash
   # Old (still works):
   OPENAI_API_KEY=your_key
   
   # New (recommended):
   VISION_PROVIDER=auto
   LLM_PROVIDER=auto
   # System will auto-detect available providers
   ```

2. Install new dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Restart the backend server - it will automatically detect your providers

### Quick Setup Examples

**Free Setup (No API costs):**
```bash
VISION_PROVIDER=local
LLM_PROVIDER=template
```

**Budget Setup (Free tiers):**
```bash
VISION_PROVIDER=huggingface
HUGGINGFACE_API_KEY=your_key
LLM_PROVIDER=google
GOOGLE_GEMINI_API_KEY=your_key
```

**Premium Setup (Best quality):**
```bash
VISION_PROVIDER=openai
OPENAI_API_KEY=your_key
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-4
```

### Breaking Changes

None! The system is backward compatible. If you have existing API keys, they will continue to work with auto-detection mode.

### Next Steps

1. Read `backend/AI_PROVIDERS.md` for detailed setup instructions
2. Choose providers that fit your needs and budget
3. Test your setup with: `curl http://localhost:5000/api/health`

