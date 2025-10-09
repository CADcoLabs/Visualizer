# Layout Documentation for Tkinter Spiral Stair Generator UI

This document details the layout structure of the Tkinter UI, including window dimensions, layout managers (primarily grid), widget positioning, and responsive behavior. The UI is designed as a static CAD tool with fixed sizing for professional desktop use, emphasizing non-resizable windows and consistent spacing. For PySide6 migration, use QMainWindow with fixed size, QTabWidget for tabs, and QGridLayout/QFormLayout equivalents for widget placement. No dynamic resizing is intended; layouts use column weights for horizontal expansion but fixed rows.

## Overall Window Structure

- **Main Window (tk.Tk root)**:
  - Title: "Mullet's Aluminum Products - Spiral Stair Creator v4.0.1.b"
  - Geometry: "1000x700" (width=1000px, height=700px)
  - Resizable: True (both directions), but recommended fixed for CAD aesthetic (set resizable=False in PySide6 via setFixedSize).
  - Icon: Attempted custom iconbitmap (commented out; use default or QIcon in PySide6).
  - Grid Configuration: columnconfigure(0, weight=1), rowconfigure(0, weight=1) for main_frame expansion.
  - Menu Bar: tk.Menu with File (New/Load/Save/Exit) and Help (About) cascades.

- **Main Container (ttk.Frame main_frame)**:
  - Padding: "15" (15px all sides)
  - Grid: row=0, col=0, sticky=(W, E, N, S) – fills window.
  - Internal Grid: columnconfigure(0, weight=1), rowconfigure(1, weight=1) for notebook expansion.
  - Children:
    - Title Label: ttk.Label with bold font 16, grid row=0 col=0 pady=(0,10).
    - Notebook: ttk.Notebook, grid row=1 col=0 sticky all, pady=(0,15). Style: 'TNotebook.Tab' padding=[20,8] for wider tabs.

The window is static/non-web-like: no dynamic height adjustment, fixed proportions for engineering precision. In PySide6: QVBoxLayout for main, QTabWidget with setTabPosition(QTabWidget.North), custom stylesheet for tab padding.

## Tab System (ttk.Notebook)

5 tabs, added sequentially in setup_ui(). Tabs are left-aligned, wider via style padding. No dynamic tab addition/removal (Posts tab conditionally added via show_posts_tab/hide_posts_tab, but code shows it's integrated into Pickets).

- **Tab Order and Purposes**:
  1. "  Basic Parameters  " – Core dimensions (left: parameters, right: component checkboxes).
  2. "  Pickets  " – Picket/post configs (left: pickets, right: inline posts for horizontal).
  3. "  Handrail System  " – Handrail settings.
  4. "  Advanced Settings  " – IBC/compliance, mock mode, logging.
  5. "  Generate  " – Spec review (left), progress/logging (right).

Each tab: ttk.Frame with padding="15", columnconfigure(0/1, weight=1) for two-column layouts. Rowconfigure(0, weight=1) for expansion. In PySide6: QTabWidget pages with QHBoxLayout for columns.

## Layout Managers Usage

Primarily `grid()` for precise control; no `pack()` or `place()`. Sticky options ensure alignment/expansion. Padding via padx/pady for consistent spacing (5-15px). No responsive beyond weight=1 for horizontal stretch; vertical fixed.

### Basic Parameters Tab

- **basic_frame**: columnconfigure(0/1, weight=1).
- **basic_group (ttk.LabelFrame, padding="15")**: grid row=0 col=0 sticky W E N, padx=(0,10) pady=(0,15); columnconfigure(1, weight=1).
  - Labels/Entries: grid row=0-6 col=0/1 sticky W, padx=(0,10) for labels, pady=(5,0).
  - Direction radios: frame grid row=4 col=1 sticky W; pack side=LEFT padx=10.
  - Mid-landing checkbox/frame: grid row=5 col=1 sticky W; checkbox pack LEFT.
  - Position entry/info label: frame grid row=6 col=1 sticky W; label pack LEFT, entry pack LEFT padx=5, info pack LEFT.
  - Validation frame: grid row=7 col=0-1 sticky W E, pady=(15,0); columnconfigure(0, weight=1).
- **components_group (ttk.LabelFrame, padding="15")**: grid row=0 col=1 sticky W E N, padx=(10,0) pady=(0,15).
  - Checkbuttons: grid row=0-2 col=0 sticky W, pady=(0,5).

ASCII Diagram:
```
basic_frame
├── basic_group (grid r0 c0 sticky WEN)    components_group (grid r0 c1 sticky WEN)
│   ├── Label/Entry grid r0 c0/1          ├── Checkbutton r0 c0
│   ├── Label/Entry r1 c0/1               ├── Checkbutton r1 c0
│   ├── ...                               └── Checkbutton r2 c0
│   ├── Direction frame r4 c1 (pack LEFT)  └── validation_frame r7 c0-1 (Label)
│   ├── Mid-landing frame r5 c1 (pack)     └── ...
│   ├── Position frame r6 c1 (pack LEFT)    └── ...
└── validation_frame r7 c0-1 (Label)
```

### Pickets Tab

- **pickets_frame**: columnconfigure(0/1, weight=1).
- **pickets_group (ttk.LabelFrame, padding="15")**: grid r0 c0 sticky W E N, pady=(0,15) padx=(0,10); columnconfigure(1, weight=1).
  - Checkbox: grid r0 c0-1 sticky W, pady=(0,15).
  - Quantity label/frame: grid r1 c0 sticky W padx=(0,15); frame grid r1 c1 sticky W.
    - Label/Auto btn pack LEFT.
  - Quantity frame: grid r1 c1 sticky W; labels/entries pack LEFT padx.
  - Style combo: grid r2 c1 sticky W, pady=(10,0).
  - Position/custom/material: grid r3-5 c0/1 sticky W, pady=(5,0).
  - Shape frame: grid r6 c0-1 sticky W E, pady=(10,0).
    - Radios/entries: grid r1-3 c0/1-2 sticky W, pady=(5,0).
  - IBC note: grid r7 c0-1, pady=(15,0).
- **picket_ibc_group (ttk.LabelFrame, padding="15")**: grid r1 c0 sticky W E, pady=(0,15); columnconfigure(0, weight=1).
  - Status label: grid r0 c0 sticky W E, pady=(0,10).
- **posts_inline_group (ttk.LabelFrame, padding="15")**: conditionally grid r0 c1 sticky W E N, pady=(0,15) padx=(10,0); columnconfigure(1, weight=1).
  - Checkbox: grid r0 c0-1 sticky W, pady=(0,10).
  - Spacing radios: frame grid r1 c1 sticky W; pack LEFT padx=10.
  - Diameter/material/position: grid r2-4 c0/1 sticky W, pady=(5,0).
  - Note: grid r5 c0-1, pady=(5,0).

Diagram:
```
pickets_frame
├── pickets_group (r0 c0)    posts_inline_group (r0 c1 conditional)
│   ├── Checkbox r0 c0-1     ├── Checkbox r0 c0-1
│   ├── Quantity label/frame r1 c0/1 (pack LEFT)  ├── Spacing frame r1 c1 (pack LEFT)
│   ├── Style combo r2 c1    ├── Diameter r2 c0/1
│   ├── Position r3 c0/1     ├── Material r3 c0/1
│   ├── Custom r4 c0/1       ├── Position r4 c0/1
│   ├── Material r5 c0/1     └── Note r5 c0-1
│   ├── Shape frame r6 c0-1 (radios/entries grid r1-3 c0/1-2)
│   ├── IBC note r7 c0-1
└── picket_ibc_group r1 c0 (status label r0 c0)
└── picket_ibc_group r1 c0 (status label r0 c0)
```

### Handrail Tab

- **handrail_frame**: columnconfigure(0, weight=1).
- **handrail_group (ttk.LabelFrame, padding="15")**: grid r0 c0 sticky W E, pady=(0,15); columnconfigure(1, weight=1).
  - Checkbox: grid r0 c0-1 sticky W, pady=(0,10).
  - Height/diameter/offset/material/end: grid r1-6 c0/1 sticky W, padx=(0,10/15) pady=(5,0).
  - Continuous checkbox: grid r5 c0-1 sticky W, pady=(10,0).
  - IBC note: grid r6 c0-1, pady=(10,0).
- **handrail_ibc_group (ttk.LabelFrame, padding="15")**: grid r1 c0 sticky W E, pady=(0,15); columnconfigure(0, weight=1).
  - Status label: grid r0 c0 sticky W E, pady=(0,10).

Diagram:
```
handrail_frame
├── handrail_group r0 c0
│   ├── Checkbox r0 c0-1
│   ├── Height r1 c0/1
│   ├── Diameter r2 c0/1
│   ├── Offset r3 c0/1
│   ├── Material r4 c0/1
│   ├── Continuous r5 c0-1
│   ├── End r6 c0/1
│   └── IBC note r6 c0-1
└── handrail_ibc_group r1 c0 (status r0 c0)
```

### Advanced Settings Tab

- **advanced_frame**: columnconfigure(0, weight=1).
- **ibc_group (ttk.LabelFrame, padding="8")**: grid r0 c0 sticky W E, pady=(0,8).
  - Checkboxes: grid r0-1 c0-1 sticky W, pady=(0,3).
  - Regional label/combo/reset btn: grid r2 c0/1/2 sticky W, pady=(3,0) padx=(5,10).
- **system_group (ttk.LabelFrame, padding="8")**: grid r1 c0 sticky W E, pady=(0,8); columnconfigure(2, weight=1).
  - Mock checkbox: grid r0 c0-2 sticky W, pady=(0,5).
  - Test labels/buttons: grid r1 c0/1/2 sticky W, pady=(3,0) padx=(5,5).
  - Status entry: grid r2 c0-2 sticky EW, pady=(3,0).
  - Timeout label/entry/label: grid r3 c0/1/2 sticky W, pady=(5,0) padx=(5,5).
- **details_group (ttk.LabelFrame, padding="10")**: grid r2 c0 sticky W E N S, pady=(0,5); columnconfigure(0, weight=1), rowconfigure(1, weight=1).
  - Header frame: grid r0 c0 sticky W E, pady=(0,8); label pack LEFT, buttons pack RIGHT padx=5.
  - Text frame: grid r1 c0 sticky all; Text grid r0 c0 sticky all, Scrollbar r0 c1 sticky N S.

Diagram:
```
advanced_frame
├── ibc_group r0 c0 (checkboxes r0-1 c0-1, regional r2 c0/1/2)
├── system_group r1 c0 (mock r0 c0-2, test r1 c0/1/2, status r2 c0-2, timeout r3 c0/1/2)
└── details_group r2 c0 (header r0 c0 pack, text frame r1 c0 with Text/Scrollbar)
```

### Generate Tab

- **generate_frame**: columnconfigure(0/1, weight=1), rowconfigure(0, weight=1).
- **left_frame**: grid r0 c0 sticky all, padx=(0,5); columnconfigure(0, weight=1), rowconfigure(0, weight=1).
  - review_group (padding="10"): grid r0 c0 sticky all; columnconfigure(0, weight=1), rowconfigure(0, weight=1).
    - review_text_frame: grid r0 c0 sticky all, pady=(0,10); Text grid r0 c0 sticky all, Scrollbar r0 c1 sticky N S.
    - Refresh btn: grid r1 c0, pady=(5,0).
- **right_frame**: grid r0 c1 sticky all, padx=(5,0); columnconfigure(0, weight=1), rowconfigure(1, weight=1).
  - progress_group (padding="10"): grid r0 c0 sticky W E, pady=(0,10); columnconfigure(1, weight=1).
    - Progressbar: grid r0 c0-2 sticky W E, pady=(0,8).
    - Label/percent: grid r1 c0/2 sticky W/E.
    - Generate btn: grid r2 c1, pady=(10,0).
  - details_group (padding="10"): grid r1 c0 sticky all; columnconfigure(0, weight=1), rowconfigure(0, weight=1).
    - details_text_frame: grid r0 c0 sticky all; Text grid r0 c0 sticky all, Scrollbar r0 c1 sticky N S.

Diagram:
```
generate_frame
├── left_frame r0 c0    right_frame r0 c1
│   └── review_group    ├── progress_group r0 c0
│       ├── text_frame r0 c0 (Text/Scrollbar)    │   ├── Progressbar r0 c0-2
│       └── Refresh r1 c0                        │   ├── Label r1 c0, percent r1 c2
│                                               │   └── Btn r2 c1
└── details_group r1 c0 (text frame r0 c0 Text/Scrollbar)
```

## Responsive Behavior

- **Horizontal Expansion**: column weight=1 on frames/groups for stretch (e.g., labels wrap via wraplength).
- **Vertical Expansion**: row weight=1 on notebook/main_frame; Text widgets expand with scrollbars. No dynamic row addition; fixed content.
- **Resizing**: root resizable=True, but CAD tool aesthetic suggests fixed (PySide6: setFixedSize(1000,700)). No media queries; static.
- **Content Changes**: Validation updates labels; progress bars determinate mode 0-100. No reflow; fixed positions.
- **Edge Cases**: Invalid inputs disable buttons (state='disabled'); threads prevent freeze during generation.

For PySide6: QSplitter if needed for resize, but fixed layouts preferred. Use sizePolicy Expanding for horizontal, Fixed for vertical. Test DPI scaling for Windows 11.