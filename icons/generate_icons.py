"""
Generate placeholder icons for Visual Accessibility Assistant extension
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, output_path):
    """Create a simple icon with text"""
    # Create a black background
    img = Image.new('RGB', (size, size), color='#000000')
    draw = ImageDraw.Draw(img)
    
    # Draw a white border
    border_width = max(2, size // 16)
    draw.rectangle(
        [border_width, border_width, size - border_width, size - border_width],
        outline='#FFFFFF',
        width=border_width
    )
    
    # Draw an "A" for Accessibility
    try:
        # Try to use a font (size scales with icon size)
        font_size = int(size * 0.6)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        try:
            # Try default font
            font = ImageFont.load_default()
        except:
            font = None
    
    # Calculate text position (centered)
    text = "A"
    if font:
        # Get text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    else:
        # Approximate if no font available
        text_width = size * 0.4
        text_height = size * 0.4
    
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - (bbox[1] if font else 0)
    
    # Draw the text
    draw.text((x, y), text, fill='#FFFFFF', font=font)
    
    # Save the image
    img.save(output_path, 'PNG')
    print(f"Created {output_path} ({size}x{size})")

def main():
    """Generate all required icon sizes"""
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Create icons
    sizes = [16, 48, 128]
    for size in sizes:
        output_path = os.path.join(script_dir, f'icon{size}.png')
        create_icon(size, output_path)
    
    print("\n✓ All icons generated successfully!")
    print("You can now load the extension in Chrome.")

if __name__ == '__main__':
    main()

