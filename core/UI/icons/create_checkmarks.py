#!/usr/bin/env python3
"""
Create placeholder checkmark icons for the UI
"""

from PIL import Image, ImageDraw
import os

def create_checkmark_light():
    """Create light mode checkmark icon"""
    size = (13, 13)
    img = Image.new('RGBA', size, color=(255, 255, 255, 0))  # Transparent background
    d = ImageDraw.Draw(img)
    
    # Draw a simple checkmark
    # Checkmark points (from top-left to bottom-right)
    d.line([(3, 7), (5, 9), (9, 4)], fill='black', width=2)
    
    img.save('checkmark_light.png')

def create_checkmark_dark():
    """Create dark mode checkmark icon"""
    size = (13, 13)
    img = Image.new('RGBA', size, color=(255, 255, 255, 0))  # Transparent background
    d = ImageDraw.Draw(img)
    
    # Draw a simple checkmark in white for dark mode
    # Checkmark points (from top-left to bottom-right)
    d.line([(3, 7), (5, 9), (9, 4)], fill='white', width=2)
    
    img.save('checkmark_dark.png')

if __name__ == "__main__":
    # Change to the icons directory
    os.chdir('C:\\Users\\AdamsLaptop\\source\\repos\\VISUALIZER\\core\\UI\\icons')
    
    create_checkmark_light()
    create_checkmark_dark()
    print("Created checkmark icons:")
    print("- checkmark_light.png")
    print("- checkmark_dark.png")