# Functional Requirements Mapping for Tkinter Spiral Stair Generator UI

This document maps every UI element to its functional purpose, including parameter collection, validation, dependencies, and IBC compliance ties. Elements are grouped by tab, referencing code lines for traceability. The UI collects stair parameters for generation, validates inputs, enables/disables based on selections, and triggers AutoCAD integration. For PySide6, use QValidator for input, QCheckBox stateChanged for toggles, and QComboBox currentIndexChanged for dependencies.

## Basic Parameters Tab

- **Center Pole Diameter Entry** (ttk.Entry, textvariable=center_pole_var, default=5.56, line 212): Collects basic_parameters["center_pole_diameter"]. <KeyRelease> binds to validate_basic_parameters() (line 214). Purpose: Input for pole width; validated range 1.0-24.0", sanitized for malicious input. Dependency: Used in walkline_width calculation for IBC.
- **Overall Height Entry** (ttk.Entry, height_var, default=144.0, line 219): basic_parameters["overall_height"]. Binds to on_height_change() (line 221) for mid-landing auto-enable if >151". Range 60-240". Purpose: Determines number of treads (ceil(height/9.5)); triggers IBC mid-landing requirement.
- **Outside Diameter Entry** (ttk.Entry, outside_diameter_var, default=72.0, line 226): basic_parameters["outside_diameter"]. Binds to validate_basic_parameters(). Range 36-120". Purpose: Calculates walk_space = (diameter - pole)/2 - handrail; IBC >=26".
- **Total Rotation Entry** (ttk.Entry, rotation_var, default=450.0, line 233): basic_parameters["total_rotation"]. Binds to validate_basic_parameters(). Range 90-720". Purpose: tread_angle = rotation / num_treads; used in arc_length for picket spacing.
- **Direction Radiobuttons** (ttk.Radiobutton, direction_var=True for clockwise, line 239): basic_parameters["is_clockwise"]. Purpose: Sets rotation direction; affects drawing in modules (clockwise/counter).
- **Mid-Landing Checkbox** (ttk.Checkbutton, mid_landing_enabled_var, default=False, line 247): basic_parameters["mid_landing_enabled"]. Command=on_mid_landing_toggle() enables position entry. Purpose: Required for height>151"; subtracts 90° from rotation for landing.
- **Mid-Landing Position Entry** (ttk.Entry, mid_landing_position_var, default=8, line 264): basic_parameters["mid_landing_tread_index"] = value-1. State disabled if checkbox off. Purpose: Specifies tread index for landing insertion; validated >0.
- **Mid-Landing Info Label** (ttk.Label, line 268): Static text "(Required for heights > 151\")", color changes red/gray on height change. Purpose: User guidance for IBC.
- **Basic Combined Status Label** (ttk.Label, basic_combined_status_var, line 279): Displays validation/IBC status (green/red/gray). Purpose: Combines parameter errors and compliance (walkline >=6.75", walk_space >=26").
- **Center Pole Checkbutton** (ttk.Checkbutton, center_pole_enabled, default=True, line 294): component_settings["center_pole_enabled"]. Purpose: Toggles CenterPoleModule generation.
- **Treads Checkbutton** (ttk.Checkbutton, treads_enabled, default=True, line 295): component_settings["treads_enabled"]. Purpose: Toggles TreadModule.
- **Landings Checkbutton** (ttk.Checkbutton, landings_enabled, default=True, line 296): component_settings["landings_enabled"]. Purpose: Toggles LandingModule.

## Pickets Tab

- **Enable Pickets Checkbutton** (ttk.Checkbutton, pickets_enabled, default=True, line 316): Enables picket configs; command=toggle_pickets(). Purpose: Toggles vertical/horizontal pickets; affects post visibility.
- **Quantity per Tread Label/Auto Button** (ttk.Label/frame with Button "Auto", line 321): Purpose: Displays "Quantity per Tread:", Auto calls auto_calculate_pickets() for IBC spacing <=4".
- **Base Quantity Label** (ttk.Label, picket_base_quantity_var, line 334): Shows calculated base (e.g., from arc_length/4"). Purpose: Reference for adjustment.
- **Adjustment Radiobuttons** (-1/0/+1, picket_adjustment_var, default=0, line 342): Command=update_picket_quantity(). State disabled if pickets off. Purpose: Fine-tune quantity for compliance; total = base + adj.
- **Style Combobox** (ttk.Combobox, picket_style_var="vertical", values=["vertical", "horizontal"], line 360): <<ComboboxSelected>>=on_picket_style_change(). Purpose: Switches vertical_picket_configuration or horizontal_picket_configuration; horizontal shows inline posts.
- **Position Combobox** (ttk.Combobox, picket_position_var="under_handrail", line 370): Purpose: picket configs["position"]; affects placement in modules (outer/center/custom).
- **Custom Dimension Entry** (ttk.Entry, picket_custom_dim_var, line 378): State disabled unless position="custom". Purpose: Custom offset for pickets.
- **Material Combobox** (ttk.Combobox, picket_material_var="aluminum", line 384): Purpose: picket configs["material"] for module material property.
- **Cross-Section Radiobuttons/Entries** (round/square/other, picket_shape_var="square", line 396): Command=toggle_picket_shape(). Entries state based on selection. Purpose: picket configs["shape"/diameter/side/other"]; used in module geometry.
- **IBC Compliance LabelFrame/Status Label** (ttk.LabelFrame with Label, picket_ibc_status_var, line 435): Purpose: Displays spacing compliance (+/-, green/red); calculated in validate_picket_spacing() using arc_length - picket_width <=4".

- **Inline Posts (for horizontal)**:
  - Enable Posts Checkbutton (posts_enabled, default=True, line 450): command=toggle_posts_inline().
  - Spacing Radiobuttons (post_spacing_var=1, line 458): Purpose: post_configuration["spacing"] (every tread/2nd/3rd).
  - Diameter Entry (post_diameter_var=2.0, line 468): post_configuration["diameter"].
  - Material Combobox (post_material_var="aluminum", line 474): post_configuration["material"].
  - Position Combobox (post_position_var="outer_edge", line 480): post_configuration["position"].

## Handrail Tab

- **Enable Handrail Checkbutton** (handrail_enabled, default=True, line 503): command=toggle_handrail().
- **Height Above Tread Entry** (handrail_height_var=36.0, line 509): handrail_configuration["height_above_tread"]; IBC 34-38".
- **Diameter Entry** (handrail_diameter_var=1.5, line 514): handrail_configuration["diameter"].
- **Custom Offset Entry** (handrail_offset_var=0.0, line 521): handrail_configuration["custom_offset"].
- **Material Combobox** (handrail_material_var="aluminum", line 527): handrail_configuration["material"].
- **Continuous Handrail Checkbutton** (handrail_continuous, default=True, line 533): handrail_configuration["continuous"].
- **End Treatment Combobox** (handrail_end_var="cap", line 540): handrail_configuration["end_treatment"].
- **IBC Note Label** (line 546): Static guidance for height.
- **Handrail IBC Status Label** (handrail_ibc_status_var, line 556): Displays height compliance (+/-, green/red); calculated in validate_handrail_parameters().

## Advanced Settings Tab

- **Enable IBC Compliance Checkbutton** (ibc_enabled, default=True, line 629): compliance_settings["ibc_compliance_enabled"]; toggles validation strictness.
- **Educational Mode Checkbutton** (educational_mode, default=False, line 632): compliance_settings["educational_mode"]; command=on_educational_mode_change() bypasses strict checks.
- **Regional Code Combobox** (regional_code_var="IBC_2021", line 639): compliance_settings["regional_code"].
- **Reset All Defaults Button** (line 644): Calls reset_ibc_defaults() to set all vars to defaults; tooltip on hover.
- **Mock Mode Checkbutton** (mock_mode, default=False, line 672): advanced_settings["mock_mode"]; command=toggle_mock_mode() sets env var, updates test buttons.
- **Test Mock Button** (line 678): Calls test_mock_connection(); simulates success.
- **Test AutoCAD Button** (line 682): Calls test_autocad_connection(); uses Real/MockAutoCADInterface.connect().
- **Connection Status Entry** (connection_status_var, readonly, line 686): Displays test results (e.g., "+ AutoCAD connection successful - Version: 2025").
- **Timeout Entry** (timeout_var=120, line 694): advanced_settings["generation_timeout"]; seconds for generation.
- **Show/Hide Button** (advanced_show_hide_btn, line 716): Toggles advanced_details_text visibility.
- **Clear Button** (line 719): Clears advanced_details_text.
- **Advanced Details Text** (tk.Text, height=12, line 727): Logs generation details; monospace font, light bg.
- **Interface Logging Label** (line 712): Header for details section.

## Generate Tab

- **Specification Review Text** (tk.Text, readonly, height=16, line 769): Displays preliminary/actual specs via update_specification_review(); color-coded tags (red preliminary, black actual, blue headers).
- **Refresh Specifications Button** (line 778): Calls update_specification_review().
- **Generation Progress Label** (generate_progress_label, line 803): Status text (e.g., "Generating component 3 of 6...").
- **Progress Percent Label** (generate_progress_percent, line 806): "%" display.
- **Generate Stair Button** (generate_button, "Accent.TButton", line 813): Calls generate_stair(); disabled during generation.
- **Progressbar** (ttk.Progressbar, "Sophisticated", length=400, line 797): Determinate 0-100; updated via _update_generate_tab_progress().
- **Build Logging Text** (tk.Text, readonly, height=15, line 828): Logs via log_build_message(); monospace, light bg, scrollbar.

## Menu Bar

- **File Menu**: New Configuration (new_config()), Load (load_config()), Save (save_config()), Exit (root.quit).
- **Help Menu**: About (show_about() with text dialog).

## Global Elements

- **Status Var/Label** (status_var, line 127): Global status updates via _update_status().
- **Title Label** (font bold 16, line 153): Static header.
- **Notebook Tabs** (wider padding [20,8], line 163): Navigation between sections.

All elements tie to config dict for persistence/generation. Validation prevents invalid states. In PySide6: QTextEdit for texts, QProgressBar for progress, QMenu for menu, QValidator for entries.