# Feature Edge Rendering Implementation Plan

## 1. Overview

This document outlines the plan to implement a new rendering style in the VISUALIZER application. The goal is to provide a "feature edge" or "technical drawing" visualization style that displays only the primary defining edges of the 3D model, rather than the fully tessellated mesh wireframe.

This plan has been approved and will be executed after this documentation is complete.

## 2. Current State & Problem

The current rendering pipeline converts a CadQuery assembly into a PyVista mesh via an intermediate STL export. The `VisualizerInterface` then displays this mesh.

The current UI offers a "Show Edges" checkbox, which enables a basic wireframe view (`show_edges=True`). This displays all the triangles of the underlying mesh, resulting in a visually cluttered view that does not meet the desired "clean line" aesthetic.

## 3. Proposed Solution

The proposed solution is to use PyVista's built-in `mesh.extract_feature_edges()` method. This filter can analyze a mesh and extract only the significant edges based on a defined angle, providing the exact "outline" effect required.

This will be integrated as a new, selectable rendering style within the UI, offering users a range of visual options.

## 4. Phased Implementation Plan

The implementation will be broken down into four distinct phases to ensure a clean and modular integration.

### Phase 1: Modify `CadQueryToPyVistaConverter`

-   **Goal:** Update the converter to produce both the standard mesh and the feature-edge mesh.
-   **File to Modify:** `core/cq_to_pyvista_converter.py`
-   **Action:** The `assembly_to_mesh` static method will be modified to return a tuple containing two PyVista mesh objects: `(main_mesh, edge_mesh)`.
    -   `main_mesh`: The full, standard mesh, generated as it is today.
    -   `edge_mesh`: The result of calling `main_mesh.extract_feature_edges()`. A `feature_angle` of 45 degrees will be used as a starting point, as it generally provides good results.

### Phase 2: Update `VisualizerInterface` Logic

-   **Goal:** Adapt the visualizer to handle the new data structure from the converter and manage the different rendering styles.
-   **File to Modify:** `core/visualizer_interface.py`
-   **Action:**
    1.  The `visualize_stair_in_widget` method will be updated to receive the `(main_mesh, edge_mesh)` tuple from the converter.
    2.  A new internal state variable, such as `self.render_style`, will be added to the class to track the currently selected rendering mode.

### Phase 3: Implement New Rendering Styles

-   **Goal:** Add the core logic to draw the model using the different styles.
-   **File to Modify:** `core/visualizer_interface.py`
-   **Action:** The rendering section of `visualize_stair_in_widget` will be updated with conditional logic based on `self.render_style`.

    -   **If Style is "Shaded":**
        -   `plotter.add_mesh(main_mesh, style='surface', ...)`
    -   **If Style is "Shaded with Edges":**
        -   `plotter.add_mesh(main_mesh, style='surface', show_edges=True, ...)`
    -   **If Style is "Feature Edges Only":**
        -   `plotter.add_mesh(edge_mesh, color='black', line_width=2)`
    -   **If Style is "Hybrid":**
        -   `plotter.add_mesh(main_mesh, style='surface', opacity=0.2)`
        -   `plotter.add_mesh(edge_mesh, color='black', line_width=2)`

### Phase 4: Update the User Interface

-   **Goal:** Provide a user control to select the desired rendering style.
-   **File to Modify:** `core/visualizer_interface.py`
-   **Action:**
    1.  In the `_create_control_panel` method, the existing `QCheckBox` for "Show Edges" will be removed.
    2.  It will be replaced with a `QComboBox` (dropdown menu) labeled "Render Style".
    3.  The `QComboBox` will be populated with the new style options: "Shaded", "Shaded with Edges", "Feature Edges Only", and "Hybrid".
    4.  An event handler will be connected to this combo box to update `self.render_style` and refresh the viewer when the selection changes.

-   **UI Placement Note:** As per user feedback, the primary location for this new control will be in the control panel above the viewer. If space is too limited, the control will be placed within the `Preferences` dialog, accessible from the application's main menu.

## 5. Benefits of This Approach

-   **Flexibility:** Provides users with multiple, high-quality rendering options to suit their needs.
-   **Visual Quality:** Achieves the desired "technical drawing" aesthetic. The "Hybrid" mode, in particular, offers a professional and clear visualization.
-   **Clean Architecture:** Keeps geometry processing (`converter`) separate from rendering logic (`interface`), adhering to the project's modular design principles.
