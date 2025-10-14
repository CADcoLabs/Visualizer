
import os
from PIL import Image, ImageDraw, ImageFont
import sys

def create_action_icons():
    icons_dir = os.path.dirname(os.path.abspath(__file__))
    size = 24
    
    # Create Screenshot Icon
    img_camera = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_camera)
    
    # Camera body
    draw.rectangle([(4, 8), (20, 18)], fill=(200, 200, 200), outline=(32, 32, 32))
    # Camera lens
    draw.ellipse([(9, 10), (15, 16)], fill=(100, 100, 100), outline=(32, 32, 32))
    # Camera flash
    draw.rectangle([(16, 5), (18, 7)], fill=(255, 255, 0))
    
    img_camera.save(os.path.join(icons_dir, "screenshot.png"))
    print(f"Created screenshot.png")

    # Create Reset View Icon
    img_reset = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_reset)

    # Circular arrow
    draw.arc([(4, 4), (20, 20)], start=30, end=300, fill=(64, 64, 64), width=3)
    # Arrowhead
    draw.polygon([(12, 4), (16, 8), (12, 8)], fill=(64, 64, 64))

    img_reset.save(os.path.join(icons_dir, "reset_view.png"))
    print(f"Created reset_view.png")

if __name__ == "__main__":
    try:
        create_action_icons()
        print("Action icons created successfully!")
    except Exception as e:
        print(f"Error creating icons: {e}")
        sys.exit(1)
