#!/usr/bin/env python3
"""
Create placeholder logo images for Mullet's Aluminum Products
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_logo_light():
    """Create light mode logo"""
    width, height = 400, 100
    img = Image.new('RGB', (width, height), color='white')
    d = ImageDraw.Draw(img)
    
    # Draw a simple logo representation
    d.rectangle([10, 10, width-10, height-10], outline='black', width=2)
    d.text((50, 35), "MULLET'S ALUMINUM PRODUCTS", fill='black')
    d.text((120, 60), "INC.", fill='black')
    
    img.save('Mullets_Logo_1F.png')

def create_logo_dark():
    """Create dark mode logo"""
    width, height = 400, 100
    img = Image.new('RGB', (width, height), color='black')
    d = ImageDraw.Draw(img)
    
    # Draw a simple logo representation
    d.rectangle([10, 10, width-10, height-10], outline='white', width=2)
    d.text((50, 35), "MULLET'S ALUMINUM PRODUCTS", fill='white')
    d.text((120, 60), "INC.", fill='white')
    
    img.save('Mullets_Logo_2A.png')

if __name__ == "__main__":
    # Change to the images directory
    os.chdir('C:\\Users\\AdamsLaptop\\source\\repos\\VISUALIZER\\docs\\images')
    
    create_logo_light()
    create_logo_dark()
    print("Created placeholder logo files:")
    print("- Mullets_Logo_1F.png (light mode)")
    print("- Mullets_Logo_2A.png (dark mode)")