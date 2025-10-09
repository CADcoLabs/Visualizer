#!/usr/bin/env python3
"""
Create simple placeholder icons for the spiral stair UI tabs.
Each icon is 16x16 pixels with a simple geometric design.
"""
import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap, QPainter, QPen, QColor, QIcon
from PySide6.QtCore import Qt, QPointF

def create_icon(filename, color, shape):
    """Create a simple 16x16 icon with the specified color and shape."""
    pixmap = QPixmap(16, 16)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # Set pen color
    pen = QPen(QColor(color))
    pen.setWidth(2)
    painter.setPen(pen)

    # Draw shape based on type
    if shape == "gear":  # Advanced Settings
        # Draw a simple gear-like circle with teeth
        painter.drawEllipse(2, 2, 12, 12)
        painter.drawEllipse(4, 4, 8, 8)
        # Add simple teeth
        painter.drawLine(8, 2, 8, 0)  # Top
        painter.drawLine(14, 8, 16, 8)  # Right
        painter.drawLine(8, 14, 8, 16)  # Bottom
        painter.drawLine(2, 8, 0, 8)  # Left

    elif shape == "form":  # Basic Parameters
        # Draw a simple form (list-like)
        painter.drawRect(3, 2, 10, 2)  # Top line
        painter.drawRect(3, 6, 10, 2)  # Middle line
        painter.drawRect(3, 10, 10, 2)  # Bottom line
        painter.drawRect(3, 14, 6, 2)  # Short line

    elif shape == "grid":  # Pickets
        # Draw a simple grid pattern
        painter.drawLine(4, 2, 4, 14)  # Left vertical
        painter.drawLine(8, 2, 8, 14)  # Middle vertical
        painter.drawLine(12, 2, 12, 14)  # Right vertical
        painter.drawLine(2, 4, 14, 4)  # Top horizontal
        painter.drawLine(2, 8, 14, 8)  # Middle horizontal
        painter.drawLine(2, 12, 14, 12)  # Bottom horizontal

    elif shape == "spiral":  # Handrail
        # Draw a simple spiral/curve
        painter.drawArc(2, 2, 12, 12, 0, 270 * 16)  # Quarter circle
        painter.drawArc(4, 4, 8, 8, 0, 270 * 16)  # Inner quarter circle

    elif shape == "play":  # Generate
        # Draw a simple play triangle
        points = [QPointF(4, 2), QPointF(4, 14), QPointF(14, 8)]
        painter.drawPolygon(points, Qt.FillRule.WindingFill)

    painter.end()

    # Save the icon
    pixmap.save(filename, "PNG")
    print(f"Created {filename}")

def main():
    """Create all tab icons."""
    icons_dir = "core/UI/icons"
    os.makedirs(icons_dir, exist_ok=True)

    # Create icons for each tab
    create_icon(f"{icons_dir}/parameters.png", "#5a9fd4", "form")      # Basic Parameters
    create_icon(f"{icons_dir}/pickets.png", "#5a9fd4", "grid")         # Pickets
    create_icon(f"{icons_dir}/handrail.png", "#5a9fd4", "spiral")      # Handrail
    create_icon(f"{icons_dir}/settings.png", "#5a9fd4", "gear")       # Advanced Settings
    create_icon(f"{icons_dir}/generate.png", "#5a9fd4", "play")       # Generate

    print("All icons created successfully!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main()