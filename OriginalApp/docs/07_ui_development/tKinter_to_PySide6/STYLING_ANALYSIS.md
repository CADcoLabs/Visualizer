# Styling Analysis for Tkinter Spiral Stair Generator UI

This document analyzes the styling, colors, fonts, spacing, and professional elements of the Tkinter UI. The design aims for a CAD software aesthetic: clean, static, professional with minimal theming, using ttk for native look. No custom images/colors beyond basic; focus on readability for engineering use. For PySide6 migration, use QSS (Qt Style Sheets) to replicate: theme 'Fusion' for modern, custom colors via stylesheet, fonts via setFont, padding via margins.

## Color Scheme

- **Primary Colors**: Default system colors via ttk (clam theme). No explicit palette; relies on OS defaults for professional native look.
  - Backgrounds: Default window bg; Text widgets "#f8f8f8" (light gray for readability).
  - Foregrounds: Status labels "blue" (default), "green" (compliant), "red" (error), "gray" (info/warnings).
  - Progressbar: Custom "Sophisticated.Horizontal.TProgressbar" – background '#0078d4' (Microsoft Blue), trough '#e1e1e1' (light gray), lightcolor '#0078d4', darkcolor '#005a9e', map active '#106ebe', pressed '#005a9e'.
- **Professional Elements**: No vibrant colors; muted for CAD focus. Warnings italic orange '#ff6600'. Headers bold blue '#0066cc'.
- **IBC Notes**: Blue foreground for compliance notes.
- **No Dark Mode**: Light theme only; static for tool-like feel.

Palette Summary:
- Blue (#0078d4/#0066cc): Progress, headers.
- Green: Compliant status.
- Red (#cc0000): Errors/preliminary.
- Gray: Info, backgrounds (#f8f8f8 trough #e1e1e1).
- Black: Actual values.

In PySide6: QPalette for defaults, QSS for overrides e.g., QProgressBar { background: #e1e1e1; color: #0078d4; } QProgressBar::chunk { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0078d4, stop:1 #106ebe); }.

## Typography

- **Fonts**: 
  - Title: ("TkDefaultFont", 16, "bold") for main title.
  - General Labels: "TkDefaultFont" (system default, ~10pt sans-serif).
  - Status/Notes: ("TkDefaultFont", 9) for smaller text, italic for warnings.
  - Text Widgets: "Consolas" 10 for logs (monospace), "Courier" 8 for details, "TkDefaultFont" 8 for review.
  - Buttons/Combos: Default.
- **Weights/Sizes**: Bold for headers/titles; normal elsewhere. Smaller 9pt for notes, 8pt for dense logs.
- **Consistency**: System fonts for native CAD look; no custom TTF. Justify='center' for numeric Entries.

In PySide6: QFont("Segoe UI", 10) default, QFont("Consolas", 10) for logs. setFont on QLabel/QTextEdit. For bold: QFont.setBold(True).

## Spacing & Padding

- **Global**: main_frame padding="15" (15px all). Tab frames padding="15". LabelFrames padding="15" or "8" (compact).
- **Grid Padding**: padx=(0,10) for labels, pady=(5,0) for rows, (0,15) for sections. Sticky=W for left align, EW for expansion.
- **Pack Padding**: side=LEFT padx=(5,10) for radios/buttons.
- **Consistent Patterns**: 5px vertical between rows, 10-15px horizontal/separation. No margins; padding via ttk.
- **Responsive**: No dynamic; fixed pady/padx for static layout.

Examples:
- Entries: width=10/15, justify='center'.
- Progressbar: length=400.
- Text: height=12/15/16, width=50/80, wrap=WORD.

In PySide6: QVBoxLayout setSpacing(5), setContentsMargins(15,15,15,15). QGridLayout setHorizontalSpacing(10), verticalSpacing(5). QWidget setFixedSize for fixed elements.

## Professional Elements

- **Menu Bar**: tk.Menu tearoff=0; File/Help cascades with commands. Native look.
- **Status Bar**: No explicit; status_var in labels. Progress in tabs.
- **Buttons**: ttk.Button style="Accent.TButton" for generate (blue accent). Width=15/18.
- **Progress Bars**: Custom style for sophisticated look; determinate mode.
- **Dialogs**: messagebox.showinfo/error/warning for about/errors.
- **CAD Aesthetic**: Static sizing, no animations, monospace logs, blue progress – mimics AutoCAD tools. No web-like (no rounded corners, gradients minimal).

No toolbars/statusbars; simple menu. In PySide6: QMenuBar for menu, QStatusBar if added, QProgressBar with styleSheet for colors, QMessageBox for dialogs.

## Edge Cases & Best Practices

- **Disabled States**: 'disabled' for entries/combos on toggles (e.g., mid-landing position).
- **Validation Feedback**: Foreground colors in labels for status.
- **Logging**: Text background light gray for readability.
- **No Custom Images**: All text-based; professional minimalism.

For migration: Load QSS from file for theme, e.g., QTabWidget::tab { padding: 8px 20px; }. Test on Windows for native look.