"""
Example usage of the Visual Accessibility Assistant API
"""

import requests
import json

API_BASE = "http://localhost:5000/api"

def example_describe_page():
    """Example: Describe a webpage"""
    data = {
        "url": "https://example.com",
        "images": [
            {
                "index": 0,
                "src": "https://example.com/image.jpg",
                "alt": "Example image",
                "visible": True
            }
        ],
        "layout": {
            "header": {
                "tag": "header",
                "text": "Example Domain",
                "position": {"top": 0, "left": 0, "width": 800, "height": 100, "visible": True}
            },
            "navigation": [],
            "mainContent": {
                "tag": "main",
                "text": "This domain is for use in illustrative examples...",
                "position": {"top": 100, "left": 0, "width": 800, "height": 400, "visible": True}
            },
            "sections": [],
            "footer": None
        },
        "verbosity": "moderate"
    }
    
    response = requests.post(f"{API_BASE}/describe-page", json=data)
    print("Page Description:")
    print(json.dumps(response.json(), indent=2))

def example_describe_images():
    """Example: Describe images"""
    data = {
        "images": [
            {
                "index": 0,
                "src": "https://example.com/image1.jpg",
                "alt": "A beautiful sunset",
                "visible": True
            },
            {
                "index": 1,
                "src": "https://example.com/image2.jpg",
                "alt": "",
                "visible": True
            }
        ],
        "verbosity": "moderate"
    }
    
    response = requests.post(f"{API_BASE}/describe-images", json=data)
    print("Image Descriptions:")
    print(json.dumps(response.json(), indent=2))

def example_describe_layout():
    """Example: Describe layout"""
    data = {
        "layout": {
            "header": {
                "tag": "header",
                "text": "Website Header",
                "position": {"top": 0, "left": 0, "width": 1200, "height": 80, "visible": True}
            },
            "navigation": [
                {
                    "index": 0,
                    "links": [
                        {"text": "Home", "href": "/"},
                        {"text": "About", "href": "/about"},
                        {"text": "Contact", "href": "/contact"}
                    ],
                    "position": {"top": 80, "left": 0, "width": 1200, "height": 50, "visible": True}
                }
            ],
            "mainContent": {
                "tag": "main",
                "text": "Main content area with articles and information...",
                "position": {"top": 130, "left": 0, "width": 1200, "height": 600, "visible": True}
            },
            "sections": [
                {
                    "index": 0,
                    "tag": "section",
                    "heading": "Featured Articles",
                    "text": "Latest news and updates...",
                    "position": {"top": 130, "left": 0, "width": 800, "height": 300, "visible": True}
                }
            ],
            "footer": {
                "tag": "footer",
                "text": "Copyright 2024",
                "position": {"top": 730, "left": 0, "width": 1200, "height": 50, "visible": True}
            }
        },
        "verbosity": "detailed"
    }
    
    response = requests.post(f"{API_BASE}/describe-layout", json=data)
    print("Layout Description:")
    print(json.dumps(response.json(), indent=2))

def check_health():
    """Check API health"""
    response = requests.get(f"{API_BASE}/health")
    print("API Health:")
    print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    print("=" * 50)
    print("Visual Accessibility Assistant - API Examples")
    print("=" * 50)
    print()
    
    # Check if server is running
    try:
        check_health()
        print()
    except requests.exceptions.ConnectionError:
        print("Error: Backend server is not running!")
        print("Please start the server with: python app.py")
        exit(1)
    
    print("\n" + "=" * 50)
    print("Example 1: Describe Layout")
    print("=" * 50)
    example_describe_layout()
    
    print("\n" + "=" * 50)
    print("Example 2: Describe Images")
    print("=" * 50)
    example_describe_images()
    
    print("\n" + "=" * 50)
    print("Example 3: Describe Full Page")
    print("=" * 50)
    example_describe_page()

