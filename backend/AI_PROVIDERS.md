# AI Providers Guide

This project supports multiple AI providers for both vision (image captioning) and language (text generation) models.

## Vision Providers

### 1. Hugging Face Inference API (Recommended)
- **Free tier available** - No credit card required
- **Setup**: Get API key from https://huggingface.co/settings/tokens
- **Models**: BLIP2, CLIP, and many others
- **Environment variables**:
  ```bash
  VISION_PROVIDER=huggingface
  HUGGINGFACE_API_KEY=your_key_here
  HUGGINGFACE_VISION_MODEL=Salesforce/blip-image-captioning-base
  ```

### 2. OpenAI Vision (GPT-4 Vision)
- **Paid service** - Requires OpenAI API credits
- **Setup**: Get API key from https://platform.openai.com/api-keys
- **Environment variables**:
  ```bash
  VISION_PROVIDER=openai
  OPENAI_API_KEY=your_key_here
  ```

### 3. Google Cloud Vision API
- **Paid service** - Free tier available
- **Setup**: Enable Vision API in Google Cloud Console
- **Environment variables**:
  ```bash
  VISION_PROVIDER=google
  GOOGLE_VISION_API_KEY=your_key_here
  ```

### 4. Anthropic Claude Vision
- **Paid service** - Requires Anthropic API access
- **Setup**: Get API key from https://console.anthropic.com/
- **Environment variables**:
  ```bash
  VISION_PROVIDER=anthropic
  ANTHROPIC_API_KEY=your_key_here
  ```

### 5. Local BLIP2 (No API needed)
- **Free** - Downloads model locally (~1GB)
- **Setup**: No API key needed, just install dependencies
- **Environment variables**:
  ```bash
  VISION_PROVIDER=local
  BLIP2_MODEL=Salesforce/blip-image-captioning-base
  MODEL_CACHE_DIR=./models
  ```

## LLM Providers

### 1. OpenAI (GPT-4, GPT-3.5)
- **Paid service** - Most popular option
- **Models**: gpt-4, gpt-4-turbo, gpt-3.5-turbo
- **Environment variables**:
  ```bash
  LLM_PROVIDER=openai
  OPENAI_API_KEY=your_key_here
  OPENAI_MODEL=gpt-4
  ```

### 2. Anthropic Claude
- **Paid service** - Excellent for long context
- **Models**: claude-3-opus, claude-3-sonnet, claude-3-haiku
- **Environment variables**:
  ```bash
  LLM_PROVIDER=anthropic
  ANTHROPIC_API_KEY=your_key_here
  ANTHROPIC_MODEL=claude-3-opus-20240229
  ```

### 3. Google Gemini
- **Free tier available** - Good alternative
- **Models**: gemini-pro, gemini-pro-vision
- **Environment variables**:
  ```bash
  LLM_PROVIDER=google
  GOOGLE_GEMINI_API_KEY=your_key_here
  GEMINI_MODEL=gemini-pro
  ```

### 4. Hugging Face Inference API
- **Free tier available** - Open source models
- **Models**: Llama-2, Mistral, and many others
- **Environment variables**:
  ```bash
  LLM_PROVIDER=huggingface
  HUGGINGFACE_API_KEY=your_key_here
  HUGGINGFACE_LLM_MODEL=meta-llama/Llama-2-7b-chat-hf
  ```

### 5. Cohere
- **Free tier available** - Good for text generation
- **Models**: command, command-light
- **Environment variables**:
  ```bash
  LLM_PROVIDER=cohere
  COHERE_API_KEY=your_key_here
  COHERE_MODEL=command
  ```

### 6. Together AI
- **Paid service** - Access to open source models
- **Models**: Llama-2, Mistral, and others
- **Environment variables**:
  ```bash
  LLM_PROVIDER=togetherai
  TOGETHER_AI_API_KEY=your_key_here
  TOGETHER_AI_MODEL=meta-llama/Llama-2-70b-chat-hf
  ```

### 7. Template (Fallback)
- **Free** - No API needed, basic functionality
- **Use case**: Testing, offline mode, fallback
- **Environment variables**:
  ```bash
  LLM_PROVIDER=template
  ```

## Auto-Detection Mode

Set providers to `auto` to automatically detect and use available API keys:

```bash
VISION_PROVIDER=auto
LLM_PROVIDER=auto
```

Priority order:
- **Vision**: HuggingFace → OpenAI → Google → Anthropic → Local
- **LLM**: OpenAI → Anthropic → Google → HuggingFace → Cohere → Together AI → Template

## Quick Setup Examples

### Free Setup (No API keys)
```bash
VISION_PROVIDER=local
LLM_PROVIDER=template
```

### Budget Setup (Free tiers)
```bash
VISION_PROVIDER=huggingface
HUGGINGFACE_API_KEY=your_key
LLM_PROVIDER=google
GOOGLE_GEMINI_API_KEY=your_key
```

### Premium Setup (Best quality)
```bash
VISION_PROVIDER=openai
OPENAI_API_KEY=your_key
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-4
```

### Mixed Setup
```bash
VISION_PROVIDER=huggingface
HUGGINGFACE_API_KEY=your_key
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key
```

## Cost Comparison

| Provider | Vision | LLM | Free Tier |
|----------|--------|-----|-----------|
| Hugging Face | ✅ | ✅ | ✅ Generous |
| Google | ✅ | ✅ | ✅ Limited |
| OpenAI | ✅ | ✅ | ❌ Paid |
| Anthropic | ✅ | ✅ | ❌ Paid |
| Cohere | ❌ | ✅ | ✅ Limited |
| Together AI | ❌ | ✅ | ❌ Paid |
| Local | ✅ | ❌ | ✅ Free |

## Testing Your Setup

After configuring providers, test with:

```bash
curl http://localhost:5000/api/health
```

This will show which providers are active.

## Troubleshooting

### Provider not working
1. Check API key is set correctly
2. Verify API key has necessary permissions
3. Check API quota/credits
4. Review error logs in console

### Auto-detection issues
- Explicitly set `VISION_PROVIDER` and `LLM_PROVIDER` instead of `auto`
- Check that API keys are in `.env` file (not just environment)

### Rate limiting
- Some free tiers have rate limits
- Consider using multiple providers as fallbacks
- Implement caching for repeated requests

