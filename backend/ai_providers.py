"""
AI Provider System - Support for multiple vision and language model APIs
"""

import os
import base64
import io
import requests
from typing import Dict, Any, Optional, List
from PIL import Image
import json


class VisionProvider:
    """Base class for vision model providers"""
    
    def caption_image(self, image_data: str, alt_text: str = "") -> str:
        """Generate caption for an image"""
        raise NotImplementedError


class LLMProvider:
    """Base class for LLM providers"""
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        """Generate text description"""
        raise NotImplementedError


# ==================== Vision Providers ====================

class HuggingFaceVisionProvider(VisionProvider):
    """Hugging Face Inference API for image captioning"""
    
    def __init__(self, api_key: str, model: str = "Salesforce/blip-image-captioning-base"):
        self.api_key = api_key
        self.model = model
        self.api_url = f"https://api-inference.huggingface.co/models/{model}"
        self.headers = {"Authorization": f"Bearer {api_key}"}
    
    def caption_image(self, image_data: str, alt_text: str = "") -> str:
        try:
            # Decode base64 image
            if image_data.startswith('data:image'):
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                data=image_bytes,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    caption = result[0].get('generated_text', '')
                    if alt_text and alt_text not in caption.lower():
                        return f"{caption}. Additional context: {alt_text}"
                    return caption
            return alt_text if alt_text else "An image"
        except Exception as e:
            print(f"HuggingFace API error: {e}")
            return alt_text if alt_text else "An image that could not be analyzed"


class OpenAIVisionProvider(VisionProvider):
    """OpenAI GPT-4 Vision API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def caption_image(self, image_data: str, alt_text: str = "") -> str:
        try:
            # Ensure proper format
            if not image_data.startswith('data:image'):
                image_data = f"data:image/jpeg;base64,{image_data}"
            
            payload = {
                "model": "gpt-4-vision-preview",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Describe this image in detail for a visually impaired user. Be specific about what you see."
                            },
                            {
                                "type": "image_url",
                                "image_url": {"url": image_data}
                            }
                        ]
                    }
                ],
                "max_tokens": 300
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                caption = result['choices'][0]['message']['content']
                if alt_text and alt_text not in caption.lower():
                    return f"{caption}. Additional context: {alt_text}"
                return caption
            return alt_text if alt_text else "An image"
        except Exception as e:
            print(f"OpenAI Vision API error: {e}")
            return alt_text if alt_text else "An image that could not be analyzed"


class GoogleVisionProvider(VisionProvider):
    """Google Cloud Vision API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = f"https://vision.googleapis.com/v1/images:annotate?key={api_key}"
    
    def caption_image(self, image_data: str, alt_text: str = "") -> str:
        try:
            # Decode base64
            if image_data.startswith('data:image'):
                image_data = image_data.split(',')[1]
            
            payload = {
                "requests": [{
                    "image": {"content": image_data},
                    "features": [{"type": "LABEL_DETECTION"}, {"type": "TEXT_DETECTION"}]
                }]
            }
            
            response = requests.post(self.api_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'responses' in result and len(result['responses']) > 0:
                    labels = result['responses'][0].get('labelAnnotations', [])
                    descriptions = [label['description'] for label in labels[:5]]
                    caption = ", ".join(descriptions) if descriptions else ""
                    if alt_text:
                        return f"{caption}. {alt_text}" if caption else alt_text
                    return caption if caption else "An image"
            return alt_text if alt_text else "An image"
        except Exception as e:
            print(f"Google Vision API error: {e}")
            return alt_text if alt_text else "An image that could not be analyzed"


class AnthropicVisionProvider(VisionProvider):
    """Anthropic Claude with vision capabilities"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.anthropic.com/v1/messages"
        self.headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
    
    def caption_image(self, image_data: str, alt_text: str = "") -> str:
        try:
            # Ensure proper format
            if image_data.startswith('data:image'):
                image_data = image_data.split(',')[1]
            
            payload = {
                "model": "claude-3-opus-20240229",
                "max_tokens": 300,
                "messages": [{
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_data
                            }
                        },
                        {
                            "type": "text",
                            "text": "Describe this image in detail for a visually impaired user."
                        }
                    ]
                }]
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                caption = result['content'][0]['text']
                if alt_text and alt_text not in caption.lower():
                    return f"{caption}. Additional context: {alt_text}"
                return caption
            return alt_text if alt_text else "An image"
        except Exception as e:
            print(f"Anthropic API error: {e}")
            return alt_text if alt_text else "An image that could not be analyzed"


class LocalBLIP2Provider(VisionProvider):
    """Local BLIP2 model using transformers"""
    
    def __init__(self, model_name: str = "Salesforce/blip-image-captioning-base", cache_dir: str = "./models"):
        self.model_name = model_name
        self.cache_dir = cache_dir
        self.processor = None
        self.model = None
        self._load_model()
    
    def _load_model(self):
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            print(f"Loading BLIP2 model: {self.model_name}...")
            self.processor = BlipProcessor.from_pretrained(self.model_name, cache_dir=self.cache_dir)
            self.model = BlipForConditionalGeneration.from_pretrained(
                self.model_name,
                cache_dir=self.cache_dir
            )
            print("BLIP2 model loaded successfully")
        except Exception as e:
            print(f"Error loading BLIP2 model: {e}")
            self.model = None
    
    def caption_image(self, image_data: str, alt_text: str = "") -> str:
        if self.model is None:
            return alt_text if alt_text else "An image"
        
        try:
            # Decode base64 image
            if image_data.startswith('data:image'):
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            inputs = self.processor(image, return_tensors="pt")
            out = self.model.generate(**inputs, max_length=50)
            caption = self.processor.decode(out[0], skip_special_tokens=True)
            
            if alt_text and alt_text not in caption.lower():
                caption = f"{caption}. Additional context: {alt_text}"
            
            return caption
        except Exception as e:
            print(f"BLIP2 captioning error: {e}")
            return alt_text if alt_text else "An image that could not be analyzed"


# ==================== LLM Providers ====================

class OpenAILLMProvider(LLMProvider):
    """OpenAI GPT-4, GPT-3.5, etc."""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        try:
            max_tokens = {"concise": 300, "moderate": 500, "detailed": 800}.get(verbosity, 500)
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a helpful accessibility assistant."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                raise Exception(f"API error: {response.status_code}")
        except Exception as e:
            print(f"OpenAI LLM error: {e}")
            raise


class AnthropicLLMProvider(LLMProvider):
    """Anthropic Claude"""
    
    def __init__(self, api_key: str, model: str = "claude-3-opus-20240229"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.anthropic.com/v1/messages"
        self.headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        try:
            max_tokens = {"concise": 300, "moderate": 500, "detailed": 800}.get(verbosity, 500)
            
            payload = {
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": [{
                    "role": "user",
                    "content": prompt
                }]
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result['content'][0]['text']
            else:
                raise Exception(f"API error: {response.status_code}")
        except Exception as e:
            print(f"Anthropic LLM error: {e}")
            raise


class GoogleGeminiLLMProvider(LLMProvider):
    """Google Gemini"""
    
    def __init__(self, api_key: str, model: str = "gemini-pro"):
        self.api_key = api_key
        self.model = model
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        try:
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": {"concise": 300, "moderate": 500, "detailed": 800}.get(verbosity, 500)
                }
            }
            
            response = requests.post(self.api_url, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result['candidates'][0]['content']['parts'][0]['text']
            else:
                raise Exception(f"API error: {response.status_code}")
        except Exception as e:
            print(f"Google Gemini error: {e}")
            raise


class HuggingFaceLLMProvider(LLMProvider):
    """Hugging Face Inference API for LLMs"""
    
    def __init__(self, api_key: str, model: str = "meta-llama/Llama-2-7b-chat-hf"):
        self.api_key = api_key
        self.model = model
        self.api_url = f"https://api-inference.huggingface.co/models/{model}"
        self.headers = {"Authorization": f"Bearer {api_key}"}
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        try:
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": {"concise": 300, "moderate": 500, "detailed": 800}.get(verbosity, 500),
                    "temperature": 0.7
                }
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', '')
                return str(result)
            else:
                raise Exception(f"API error: {response.status_code}")
        except Exception as e:
            print(f"HuggingFace LLM error: {e}")
            raise


class CohereLLMProvider(LLMProvider):
    """Cohere API"""
    
    def __init__(self, api_key: str, model: str = "command"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.cohere.ai/v1/generate"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        try:
            max_tokens = {"concise": 300, "moderate": 500, "detailed": 800}.get(verbosity, 500)
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result['generations'][0]['text']
            else:
                raise Exception(f"API error: {response.status_code}")
        except Exception as e:
            print(f"Cohere error: {e}")
            raise


class TogetherAILLMProvider(LLMProvider):
    """Together AI"""
    
    def __init__(self, api_key: str, model: str = "meta-llama/Llama-2-70b-chat-hf"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.together.xyz/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        try:
            max_tokens = {"concise": 300, "moderate": 500, "detailed": 800}.get(verbosity, 500)
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a helpful accessibility assistant."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                raise Exception(f"API error: {response.status_code}")
        except Exception as e:
            print(f"Together AI error: {e}")
            raise


class TemplateLLMProvider(LLMProvider):
    """Simple template-based fallback"""
    
    def generate_description(self, prompt: str, verbosity: str = "moderate", **kwargs) -> str:
        # Extract key info from prompt (simple parsing)
        if "Layout:" in prompt and "Images:" in prompt:
            layout_part = prompt.split("Layout:")[1].split("Images:")[0].strip()
            images_part = prompt.split("Images:")[1].strip()
            return f"This webpage has {layout_part}. {images_part}"
        return "A webpage with various content sections and images."


# ==================== Provider Factory ====================

def get_vision_provider() -> Optional[VisionProvider]:
    """Initialize and return the configured vision provider"""
    provider_type = os.getenv('VISION_PROVIDER', 'auto').lower()
    
    # Auto-detect based on available API keys
    if provider_type == 'auto':
        if os.getenv('HUGGINGFACE_API_KEY'):
            return HuggingFaceVisionProvider(os.getenv('HUGGINGFACE_API_KEY'))
        elif os.getenv('OPENAI_API_KEY'):
            return OpenAIVisionProvider(os.getenv('OPENAI_API_KEY'))
        elif os.getenv('GOOGLE_VISION_API_KEY'):
            return GoogleVisionProvider(os.getenv('GOOGLE_VISION_API_KEY'))
        elif os.getenv('ANTHROPIC_API_KEY'):
            return AnthropicVisionProvider(os.getenv('ANTHROPIC_API_KEY'))
        else:
            # Try local BLIP2
            return LocalBLIP2Provider()
    
    # Explicit provider selection
    if provider_type == 'huggingface':
        api_key = os.getenv('HUGGINGFACE_API_KEY')
        if not api_key:
            raise ValueError("HUGGINGFACE_API_KEY not set")
        model = os.getenv('HUGGINGFACE_VISION_MODEL', 'Salesforce/blip-image-captioning-base')
        return HuggingFaceVisionProvider(api_key, model)
    
    elif provider_type == 'openai':
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")
        return OpenAIVisionProvider(api_key)
    
    elif provider_type == 'google':
        api_key = os.getenv('GOOGLE_VISION_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_VISION_API_KEY not set")
        return GoogleVisionProvider(api_key)
    
    elif provider_type == 'anthropic':
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
        return AnthropicVisionProvider(api_key)
    
    elif provider_type == 'local' or provider_type == 'blip2':
        model = os.getenv('BLIP2_MODEL', 'Salesforce/blip-image-captioning-base')
        cache_dir = os.getenv('MODEL_CACHE_DIR', './models')
        return LocalBLIP2Provider(model, cache_dir)
    
    return None


def get_llm_provider() -> Optional[LLMProvider]:
    """Initialize and return the configured LLM provider"""
    provider_type = os.getenv('LLM_PROVIDER', 'auto').lower()
    
    # Auto-detect based on available API keys
    if provider_type == 'auto':
        if os.getenv('OPENAI_API_KEY'):
            model = os.getenv('OPENAI_MODEL', 'gpt-4')
            return OpenAILLMProvider(os.getenv('OPENAI_API_KEY'), model)
        elif os.getenv('ANTHROPIC_API_KEY'):
            model = os.getenv('ANTHROPIC_MODEL', 'claude-3-opus-20240229')
            return AnthropicLLMProvider(os.getenv('ANTHROPIC_API_KEY'), model)
        elif os.getenv('GOOGLE_GEMINI_API_KEY'):
            model = os.getenv('GEMINI_MODEL', 'gemini-pro')
            return GoogleGeminiLLMProvider(os.getenv('GOOGLE_GEMINI_API_KEY'), model)
        elif os.getenv('HUGGINGFACE_API_KEY'):
            model = os.getenv('HUGGINGFACE_LLM_MODEL', 'meta-llama/Llama-2-7b-chat-hf')
            return HuggingFaceLLMProvider(os.getenv('HUGGINGFACE_API_KEY'), model)
        elif os.getenv('COHERE_API_KEY'):
            return CohereLLMProvider(os.getenv('COHERE_API_KEY'))
        elif os.getenv('TOGETHER_AI_API_KEY'):
            model = os.getenv('TOGETHER_AI_MODEL', 'meta-llama/Llama-2-70b-chat-hf')
            return TogetherAILLMProvider(os.getenv('TOGETHER_AI_API_KEY'), model)
        else:
            return TemplateLLMProvider()
    
    # Explicit provider selection
    if provider_type == 'openai':
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")
        model = os.getenv('OPENAI_MODEL', 'gpt-4')
        return OpenAILLMProvider(api_key, model)
    
    elif provider_type == 'anthropic':
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
        model = os.getenv('ANTHROPIC_MODEL', 'claude-3-opus-20240229')
        return AnthropicLLMProvider(api_key, model)
    
    elif provider_type == 'google' or provider_type == 'gemini':
        api_key = os.getenv('GOOGLE_GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_GEMINI_API_KEY not set")
        model = os.getenv('GEMINI_MODEL', 'gemini-pro')
        return GoogleGeminiLLMProvider(api_key, model)
    
    elif provider_type == 'huggingface':
        api_key = os.getenv('HUGGINGFACE_API_KEY')
        if not api_key:
            raise ValueError("HUGGINGFACE_API_KEY not set")
        model = os.getenv('HUGGINGFACE_LLM_MODEL', 'meta-llama/Llama-2-7b-chat-hf')
        return HuggingFaceLLMProvider(api_key, model)
    
    elif provider_type == 'cohere':
        api_key = os.getenv('COHERE_API_KEY')
        if not api_key:
            raise ValueError("COHERE_API_KEY not set")
        model = os.getenv('COHERE_MODEL', 'command')
        return CohereLLMProvider(api_key, model)
    
    elif provider_type == 'togetherai':
        api_key = os.getenv('TOGETHER_AI_API_KEY')
        if not api_key:
            raise ValueError("TOGETHER_AI_API_KEY not set")
        model = os.getenv('TOGETHER_AI_MODEL', 'meta-llama/Llama-2-70b-chat-hf')
        return TogetherAILLMProvider(api_key, model)
    
    elif provider_type == 'template':
        return TemplateLLMProvider()
    
    return TemplateLLMProvider()

