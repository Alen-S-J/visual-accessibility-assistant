"""
Visual Accessibility Assistant - Backend API
Provides image captioning, layout analysis, and natural language descriptions
Supports multiple AI providers for vision and language models
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from typing import List, Dict, Any, Optional

# Import AI providers
from ai_providers import get_vision_provider, get_llm_provider, VisionProvider, LLMProvider

app = Flask(__name__)
CORS(app)

# Configuration
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:5000')

# Initialize providers (lazy loading)
vision_provider: Optional[VisionProvider] = None
llm_provider: Optional[LLMProvider] = None


def get_vision_provider_instance() -> VisionProvider:
    """Get or initialize vision provider"""
    global vision_provider
    if vision_provider is None:
        try:
            vision_provider = get_vision_provider()
            if vision_provider:
                provider_name = vision_provider.__class__.__name__
                print(f"✓ Vision provider initialized: {provider_name}")
            else:
                print("⚠ No vision provider available, using fallback")
        except Exception as e:
            print(f"Error initializing vision provider: {e}")
            vision_provider = None
    return vision_provider


def get_llm_provider_instance() -> LLMProvider:
    """Get or initialize LLM provider"""
    global llm_provider
    if llm_provider is None:
        try:
            llm_provider = get_llm_provider()
            if llm_provider:
                provider_name = llm_provider.__class__.__name__
                print(f"✓ LLM provider initialized: {provider_name}")
            else:
                print("⚠ No LLM provider available, using template fallback")
                from ai_providers import TemplateLLMProvider
                llm_provider = TemplateLLMProvider()
        except Exception as e:
            print(f"Error initializing LLM provider: {e}")
            from ai_providers import TemplateLLMProvider
            llm_provider = TemplateLLMProvider()
    return llm_provider


def caption_image(image_data: str, alt_text: str = "") -> str:
    """
    Generate caption for an image using configured vision provider
    
    Args:
        image_data: Base64 encoded image or image URL
        alt_text: Existing alt text (if any)
    
    Returns:
        Natural language description of the image
    """
    provider = get_vision_provider_instance()
    
    if provider is None:
        # Fallback description
        return alt_text if alt_text else "An image without a description"
    
    try:
        return provider.caption_image(image_data, alt_text)
    except Exception as e:
        print(f"Error captioning image: {e}")
        return alt_text if alt_text else "An image that could not be analyzed"


def describe_layout(layout: Dict[str, Any], verbosity: str = "moderate") -> str:
    """
    Generate natural language description of page layout
    
    Args:
        layout: Layout structure extracted from DOM
        verbosity: Level of detail (concise, moderate, detailed)
    
    Returns:
        Natural language description of the layout
    """
    description_parts = []
    
    # Header
    if layout.get('header'):
        header = layout['header']
        description_parts.append(f"Header section at the top of the page")
        if verbosity in ['moderate', 'detailed']:
            description_parts.append(f"containing: {header['text'][:100]}")
    
    # Navigation
    nav_count = len(layout.get('navigation', []))
    if nav_count > 0:
        nav_desc = f"{nav_count} navigation section{'s' if nav_count > 1 else ''}"
        if verbosity in ['moderate', 'detailed']:
            total_links = sum(len(nav.get('links', [])) for nav in layout['navigation'])
            nav_desc += f" with {total_links} link{'s' if total_links != 1 else ''}"
        description_parts.append(nav_desc)
    
    # Main content
    if layout.get('mainContent'):
        main = layout['mainContent']
        description_parts.append("Main content area")
        if verbosity == 'detailed':
            description_parts.append(f"with content: {main['text'][:200]}")
    
    # Sections
    sections = layout.get('sections', [])
    if sections:
        section_desc = f"{len(sections)} section{'s' if len(sections) != 1 else ''}"
        if verbosity in ['moderate', 'detailed']:
            headings = [s.get('heading', '') for s in sections if s.get('heading')]
            if headings:
                section_desc += f" including: {', '.join(headings[:5])}"
        description_parts.append(section_desc)
    
    # Footer
    if layout.get('footer'):
        description_parts.append("Footer section at the bottom")
    
    return ". ".join(description_parts) + "."


def generate_page_description(
    url: str,
    images: List[Dict[str, Any]],
    layout: Dict[str, Any],
    verbosity: str = "moderate"
) -> str:
    """
    Generate comprehensive page description using configured LLM provider
    
    Args:
        url: Page URL
        images: List of image data
        layout: Layout structure
        verbosity: Level of detail
    
    Returns:
        Natural language description of the entire page
    """
    llm = get_llm_provider_instance()
    
    # Build context
    layout_desc = describe_layout(layout, verbosity)
    
    image_count = len(images)
    image_info = f"The page contains {image_count} image{'s' if image_count != 1 else ''}."
    
    if verbosity in ['moderate', 'detailed'] and images:
        image_descs = []
        for img in images[:5]:  # Limit to first 5 images
            if img.get('alt'):
                image_descs.append(f"Image: {img['alt']}")
        if image_descs:
            image_info += " " + ". ".join(image_descs)
    
    # Build prompt
    prompt = f"""You are an accessibility assistant helping a visually impaired user understand a webpage.

Page URL: {url}
Layout: {layout_desc}
Images: {image_info}

Generate a clear, conversational description of this webpage that helps the user understand:
1. The overall purpose and structure
2. Key navigation elements
3. Main content areas
4. Important images and their context

Keep the description {verbosity} and natural-sounding."""
    
    # Generate description using LLM provider
    try:
        return llm.generate_description(prompt, verbosity=verbosity)
    except Exception as e:
        print(f"LLM generation error: {e}")
        # Template-based fallback
        description = f"This webpage has {layout_desc} {image_info}"
        if verbosity == 'detailed':
            description += f" The page is located at {url}."
        return description


@app.route('/api/describe-page', methods=['POST'])
def describe_page():
    """Generate comprehensive page description"""
    try:
        data = request.json
        url = data.get('url', '')
        images = data.get('images', [])
        layout = data.get('layout', {})
        verbosity = data.get('verbosity', 'moderate')
        
        description = generate_page_description(url, images, layout, verbosity)
        
        return jsonify({
            'success': True,
            'description': description
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/describe-images', methods=['POST'])
def describe_images():
    """Generate descriptions for all images on the page"""
    try:
        data = request.json
        images = data.get('images', [])
        verbosity = data.get('verbosity', 'moderate')
        
        descriptions = []
        provider = get_vision_provider_instance()
        
        for img in images[:10]:  # Limit to first 10 images
            alt_text = img.get('alt', '')
            image_src = img.get('src', '')
            image_index = img.get('index', 0)
            
            # Try to get base64 image data if available
            image_data = img.get('base64', '')
            
            if provider and image_data:
                # Use AI provider to generate caption
                try:
                    caption = provider.caption_image(image_data, alt_text)
                    desc = f"Image {image_index + 1}: {caption}"
                except Exception as e:
                    print(f"Error captioning image {image_index}: {e}")
                    desc = f"Image {image_index + 1}: {alt_text}" if alt_text else f"Image {image_index + 1}: An image without a description"
            else:
                # Fallback to alt text
                if alt_text:
                    desc = f"Image {image_index + 1}: {alt_text}"
                else:
                    desc = f"Image {image_index + 1}: An image without a description"
            
            descriptions.append(desc)
        
        combined = "\n".join(descriptions)
        
        return jsonify({
            'success': True,
            'description': combined
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/describe-layout', methods=['POST'])
def describe_layout_endpoint():
    """Generate layout description"""
    try:
        data = request.json
        layout = data.get('layout', {})
        verbosity = data.get('verbosity', 'moderate')
        
        description = describe_layout(layout, verbosity)
        
        return jsonify({
            'success': True,
            'description': description
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    vision = get_vision_provider_instance()
    llm = get_llm_provider_instance()
    
    return jsonify({
        'status': 'healthy',
        'vision_provider': vision.__class__.__name__ if vision else 'none',
        'llm_provider': llm.__class__.__name__ if llm else 'none',
        'vision_available': vision is not None,
        'llm_available': llm is not None
    })


if __name__ == '__main__':
    print("=" * 60)
    print("Visual Accessibility Assistant API")
    print("=" * 60)
    print("Initializing AI providers...")
    print()
    
    # Pre-load providers
    try:
        vision = get_vision_provider_instance()
        if vision:
            print(f"✓ Vision: {vision.__class__.__name__}")
        else:
            print("⚠ Vision: No provider available")
    except Exception as e:
        print(f"✗ Vision: Error - {e}")
    
    try:
        llm = get_llm_provider_instance()
        if llm:
            print(f"✓ LLM: {llm.__class__.__name__}")
        else:
            print("⚠ LLM: Using template fallback")
    except Exception as e:
        print(f"✗ LLM: Error - {e}")
    
    print()
    print("=" * 60)
    print("API ready on http://localhost:5000")
    print("=" * 60)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True)

