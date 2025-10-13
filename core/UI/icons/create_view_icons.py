"""
Create CAD-style view control icons for the 3D viewer.
Generates professional icons for Top, Front, Side, and Isometric views.
"""

import os
from PIL import Image, ImageDraw
import sys

def create_view_icons():
    """Create CAD-style view icons."""
    
    # Ensure icons directory exists
    icons_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Icon size
    size = 24
    
    # Create a simple cube drawing function
    def draw_cube_view(view_type):
        """Draw a 3D cube from specified view."""
        
        # Create image with transparent background
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Colors
        line_color = (64, 64, 64)  # Dark gray
        fill_color = (220, 220, 220)  # Light gray
        edge_color = (32, 32, 32)  # Very dark gray
        
        # Center and scale
        cx, cy = size // 2, size // 2
        scale = size // 3
        
        if view_type == "top":
            # Top view - square
            square = [
                (cx - scale, cy - scale),
                (cx + scale, cy - scale),
                (cx + scale, cy + scale),
                (cx - scale, cy + scale)
            ]
            draw.polygon(square, fill=fill_color, outline=edge_color)
            
        elif view_type == "front":
            # Front view - square with perspective
            front = [
                (cx - scale, cy - scale),
                (cx + scale, cy - scale),
                (cx + scale, cy + scale),
                (cx - scale, cy + scale)
            ]
            draw.polygon(front, fill=fill_color, outline=edge_color)
            
        elif view_type == "side":
            # Side view - square (same as front for simplicity)
            side = [
                (cx - scale, cy - scale),
                (cx + scale, cy - scale),
                (cx + scale, cy + scale),
                (cx - scale, cy + scale)
            ]
            draw.polygon(side, fill=fill_color, outline=edge_color)
            
        elif view_type == "isometric":
            # Isometric view - 3D cube
            # Back face
            back_points = [
                (cx - scale//2, cy - scale//3),
                (cx + scale//2, cy - scale//3),
                (cx + scale//2, cy + scale//3),
                (cx - scale//2, cy + scale//3)
            ]
            
            # Front face
            front_points = [
                (cx + scale//4, cy - scale//2),
                (cx + scale*3//4, cy - scale//2),
                (cx + scale*3//4, cy + scale//2),
                (cx + scale//4, cy + scale//2)
            ]
            
            # Top face
            top_points = [
                (cx - scale//2, cy - scale//3),
                (cx + scale//2, cy - scale//3),
                (cx + scale*3//4, cy - scale//2),
                (cx + scale//4, cy - scale//2)
            ]
            
            # Draw faces (order matters for overlap)
            draw.polygon(back_points, fill=(200, 200, 200), outline=edge_color)
            draw.polygon(top_points, fill=(230, 230, 230), outline=edge_color)
            draw.polygon(front_points, fill=fill_color, outline=edge_color)
            
        return img
    
    # Create icons
    views = ["top", "front", "side", "isometric"]
    
    for view in views:
        img = draw_cube_view(view)
        filename = os.path.join(icons_dir, f"view_{view}.png")
        img.save(filename)
        print(f"Created {filename}")

if __name__ == "__main__":
    try:
        create_view_icons()
        print("View icons created successfully!")
    except Exception as e:
        print(f"Error creating icons: {e}")
        sys.exit(1)
