import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import tkinter.font as tkfont
from tkinterdnd2 import DND_FILES, TkinterDnD  # type: ignore[reportMissingImports]
from PIL import Image, ImageTk, ImageFilter
import os
import shutil
import threading
import json
from pathlib import Path
import re
from watchdog.observers import Observer  # type: ignore[reportMissingImports]
from watchdog.events import FileSystemEventHandler  # type: ignore[reportMissingImports]


# ═══════════════════════════════════════════════════════════════════════════
#  COLOUR PALETTE — Refined Dark with Teal Accent
# ═══════════════════════════════════════════════════════════════════════════
BG       = "#0c0d11"          # Deep charcoal-black
PANEL    = "#13141a"          # Slightly lighter panel
CARD     = "#1a1b23"          # Card surface
CARD_HOVER = "#22232e"        # Card hover state
BORDER   = "#2a2b38"          # Subtle borders
ACCENT   = "#14b8a6"          # Teal accent — sophisticated & modern
ACCENT_DIM = "#0d9488"        # Darker teal for pressed states
ACCENT_GLOW = "rgba(20,184,166,0.15)"  # Glow effect
TEXT     = "#f1f1f4"          # Primary text — warm white
TEXT_SEC = "#9898a8"          # Secondary text — muted
SUCCESS  = "#34d399"          # Mint success
WARNING  = "#fb923c"          # Warm orange
DANGER   = "#f87171"          # Soft red
INPUT_BG = "#0d0e12"          # Darker input fields

# ═══════════════════════════════════════════════════════════════════════════
#  TYPOGRAPHY — Syne (display) + DM Sans (body)
# ═══════════════════════════════════════════════════════════════════════════
FONT_DISPLAY = "Segoe UI"     # Fallback for display — clean sans
FONT_BODY = "Segoe UI"        # Body text
FONT_MONO = "Consolas"        # Monospace for values


def make_gradient_image(w, h, c1, c2, horizontal=False):
    """Tiny helper – returns a PhotoImage with a 2-colour gradient."""
    img = Image.new("RGB", (w, h))
    r1,g1,b1 = int(c1[1:3],16),int(c1[3:5],16),int(c1[5:7],16)
    r2,g2,b2 = int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
    pix = img.load()
    steps = w if horizontal else h
    for i in range(steps):
        t = i/max(steps-1,1)
        r,g,b = int(r1+(r2-r1)*t), int(g1+(g2-g1)*t), int(b1+(b2-b1)*t)
        if horizontal:
            for y in range(h): pix[i,y] = (r,g,b)
        else:
            for x in range(w): pix[x,i] = (r,g,b)
    return ImageTk.PhotoImage(img)


RESAMPLE_MAP = {
    "Lanczos (Best)"   : Image.LANCZOS,
    "Bicubic"          : Image.BICUBIC,
    "Bilinear"         : Image.BILINEAR,
    "Nearest (Pixel)"  : Image.NEAREST,
    "Box"              : Image.BOX,
    "Hamming"          : Image.HAMMING,
}


class TooltipMixin:
    """Mixin for adding tooltips to widgets."""
    def add_tooltip(self, widget, text):
        tip = None
        def enter(e):
            nonlocal tip
            x = widget.winfo_rootx() + 20
            y = widget.winfo_rooty() + widget.winfo_height() + 4
            tip = tk.Toplevel(widget)
            tip.wm_overrideredirect(True)
            tip.wm_geometry(f"+{x}+{y}")
            tip.configure(bg=CARD)
            
            lbl = tk.Label(tip, text=text, bg=CARD, fg=TEXT_SEC,
                           font=(FONT_BODY, 9), relief="flat",
                           padx=10, pady=6, wraplength=280)
            lbl.pack()
            
            # Subtle border
            tip.configure(bg=BORDER)
            lbl.configure(bg=CARD, fg=TEXT_SEC)
        def leave(e):
            nonlocal tip
            if tip: tip.destroy(); tip = None
        widget.bind("<Enter>", enter)
        widget.bind("<Leave>", leave)


class ImageEntry:
    """Holds per-image resize settings."""
    def __init__(self, path):
        self.path       = path
        self.name       = os.path.basename(path)
        self.use_custom = False   # False → use global settings
        self.width_var  = None
        self.height_var = None
        self.lock_var   = None    # aspect lock


class BatchResizerApp(TooltipMixin):
    def __init__(self, root):
        self.root = root
        self.root.title("BatchResize Studio")
        self.root.configure(bg=BG)
        self.root.geometry("1380x860")
        self.root.minsize(1100, 700)

        self.images: list[ImageEntry] = []
        self.selected_index = None
        self.preview_tk = None
        self._preview_after = None
        self._sort_column = None
        self._sort_reverse = False
        self._watched_folders = set()
        self._folder_observer = None

        self._build_styles()
        self._build_ui()
        self._bind_shortcuts()
        self._setup_drag_drop()

    # ═══════════════════════════════════════════════════════════════════════
    #  STYLES — ttk theme configuration
    # ═══════════════════════════════════════════════════════════════════════
    def _build_styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        
        # Base styles
        s.configure(".", background=BG, foreground=TEXT, font=(FONT_BODY, 10))
        s.configure("TFrame", background=BG)
        s.configure("Card.TFrame", background=CARD)
        s.configure("Panel.TFrame", background=PANEL)
        
        # Labels
        s.configure("TLabel", background=BG, foreground=TEXT)
        s.configure("Sub.TLabel", background=CARD, foreground=TEXT_SEC, font=(FONT_BODY, 9))
        s.configure("Head.TLabel", background=BG, foreground=TEXT, font=(FONT_DISPLAY, 13, "bold"))
        s.configure("Section.TLabel", background=BG, foreground=ACCENT, 
                    font=(FONT_DISPLAY, 11, "bold"))
        
        # Buttons
        s.configure("TButton", background=CARD, foreground=TEXT, borderwidth=0, 
                    relief="flat", font=(FONT_BODY, 10))
        s.map("TButton", background=[("active", CARD_HOVER), ("pressed", BORDER)])
        
        s.configure("Accent.TButton", background=ACCENT, foreground="#fff",
                    font=(FONT_BODY, 10, "bold"))
        s.map("Accent.TButton", background=[("active", ACCENT_DIM), ("pressed", "#0f766e")])
        
        s.configure("Ghost.TButton", background="transparent", foreground=TEXT_SEC,
                    borderwidth=1, relief="flat", font=(FONT_BODY, 9))
        s.map("Ghost.TButton", background=[("active", CARD)], 
              foreground=[("active", TEXT)], bordercolor=[("active", BORDER)])
        
        s.configure("Danger.TButton", background=DANGER, foreground="#fff")
        s.map("Danger.TButton", background=[("active", "#ef4444")])
        
        # Checkbuttons
        s.configure("TCheckbutton", background=CARD, foreground=TEXT, font=(FONT_BODY, 10))
        s.map("TCheckbutton", indicatorcolor=[("selected", ACCENT)])
        
        # Combobox
        s.configure("TCombobox", fieldbackground=INPUT_BG, background=CARD, 
                    foreground=TEXT, arrowcolor=ACCENT, borderwidth=0, font=(FONT_BODY, 10))
        s.map("TCombobox", fieldbackground=[("readonly", INPUT_BG)], 
              indicatorcolor=[("focus", ACCENT)])
        
        # Treeview
        s.configure("Treeview", background=CARD, foreground=TEXT, fieldbackground=CARD,
                    borderwidth=0, rowheight=32, font=(FONT_BODY, 10))
        s.configure("Treeview.Heading", background=PANEL, foreground=TEXT_SEC,
                    font=(FONT_BODY, 9, "bold"), relief="flat")
        s.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#fff")])
        
        # Progressbar
        s.configure("TProgressbar", troughcolor=BORDER, background=ACCENT, 
                    borderwidth=0, thickness=4)
        
        # Entry
        s.configure("TEntry", fieldbackground=INPUT_BG, foreground=TEXT, borderwidth=0,
                    insertcolor=ACCENT, font=(FONT_BODY, 10))
        
        # Spinbox
        s.configure("TSpinbox", fieldbackground=INPUT_BG, foreground=TEXT, borderwidth=0,
                    arrowcolor=ACCENT, font=(FONT_BODY, 10))

    # ═══════════════════════════════════════════════════════════════════════
    #  MASTER LAYOUT — Three-pane design with atmospheric background
    # ═══════════════════════════════════════════════════════════════════════
    def _build_ui(self):
        # ── Atmospheric background canvas ───────────────────────────────────
        self._bg_canvas = tk.Canvas(self.root, bg=BG, highlightthickness=0)
        self._bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self._draw_background()
        
        # ── Title bar ───────────────────────────────────────────────────────
        title_bar = tk.Frame(self.root, bg=PANEL, height=56)
        title_bar.pack(fill="x", side="top")
        title_bar.pack_propagate(False)
        
        # Logo / brand
        logo_frame = tk.Frame(title_bar, bg=PANEL)
        logo_frame.pack(side="left", padx=20, fill="y")
        
        # Accent line
        accent_line = tk.Frame(logo_frame, bg=ACCENT, width=3)
        accent_line.pack(side="left", fill="y", pady=12)
        
        brand = tk.Frame(logo_frame, bg=PANEL)
        brand.pack(side="left", padx=12, fill="y")
        tk.Label(brand, text="BatchResize", bg=PANEL, fg=TEXT,
                 font=(FONT_DISPLAY, 16, "bold")).pack(anchor="w", pady=(14,0))
        tk.Label(brand, text="Studio", bg=PANEL, fg=ACCENT,
                 font=(FONT_BODY, 9)).pack(anchor="w", pady=(0,12))
        
        # Version badge
        tk.Label(title_bar, text="v1.0", bg=BORDER, fg=TEXT_SEC,
                 font=(FONT_BODY, 8, "bold"), padx=8, pady=3
                 ).pack(side="left", padx=8)
        
        # Keyboard shortcuts button
        help_btn = tk.Button(title_bar, text="⌨ Shortcuts", command=self._show_shortcuts,
                             bg=CARD, fg=TEXT_SEC, relief="flat",
                             font=(FONT_BODY, 9),
                             activebackground=CARD_HOVER, activeforeground=TEXT,
                             padx=10, pady=6, cursor="hand2")
        help_btn.pack(side="right", padx=16)
        self.add_tooltip(help_btn, "View keyboard shortcuts")
        
        # ── Main 3-pane layout ─────────────────────────────────────────────
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)
        
        # Left panel – file list
        left = tk.Frame(body, bg=PANEL, width=320)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        self._build_left(left)
        
        # Centre panel – settings
        centre = tk.Frame(body, bg=BG)
        centre.pack(side="left", fill="both", expand=True)
        self._build_centre(centre)
        
        # Right panel – preview
        right = tk.Frame(body, bg=PANEL, width=360)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self._build_right(right)
        
        # ── Status bar ─────────────────────────────────────────────────────
        self._status_var = tk.StringVar(value="Ready — Add images or a folder to begin")
        self._prog_var = tk.DoubleVar(value=0)
        sb = tk.Frame(self.root, bg=PANEL, height=40)
        sb.pack(fill="x", side="bottom")
        sb.pack_propagate(False)
        
        # Status text
        tk.Label(sb, textvariable=self._status_var, bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(side="left", padx=16, pady=10)
        
        # Progress bar
        self._prog_bar = ttk.Progressbar(sb, variable=self._prog_var,
                                          maximum=100, length=180,
                                          style="TProgressbar")
        self._prog_bar.pack(side="right", padx=16, pady=14)

    # ═══════════════════════════════════════════════════════════════════════
    #  LEFT PANEL — File queue with refined styling
    # ═══════════════════════════════════════════════════════════════════════
    def _build_left(self, parent):
        # Header
        hdr = tk.Frame(parent, bg=PANEL)
        hdr.pack(fill="x", padx=16, pady=(16,8))
        
        tk.Label(hdr, text="FILE QUEUE", bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9, "bold")).pack(side="left")
        
        self._count_var = tk.StringVar(value="0 files")
        tk.Label(hdr, textvariable=self._count_var, bg=PANEL, fg=ACCENT,
                 font=(FONT_BODY, 9, "bold")).pack(side="right")

        # Action buttons row
        btn_row = tk.Frame(parent, bg=PANEL)
        btn_row.pack(fill="x", padx=12, pady=(0,12))
        
        # Primary action button
        add_btn = tk.Button(btn_row, text="Add Files", command=self.add_files,
                            bg=ACCENT, fg="#fff", relief="flat",
                            font=(FONT_BODY, 10, "bold"),
                            activebackground=ACCENT_DIM, activeforeground="#fff",
                            padx=14, pady=8, cursor="hand2")
        add_btn.pack(side="left", padx=(0,6))
        self.add_tooltip(add_btn, "Open file picker to select images")
        
        # Secondary buttons
        folder_btn = tk.Button(btn_row, text="Folder", command=self.add_folder,
                               bg=CARD, fg=TEXT, relief="flat",
                               font=(FONT_BODY, 9),
                               activebackground=CARD_HOVER, activeforeground=TEXT,
                               padx=12, pady=8, cursor="hand2")
        folder_btn.pack(side="left", padx=4)
        self.add_tooltip(folder_btn, "Add entire folder with options")
        
        clear_btn = tk.Button(btn_row, text="Clear", command=self.clear_all,
                              bg=CARD, fg=TEXT_SEC, relief="flat",
                              font=(FONT_BODY, 9),
                              activebackground=DANGER, activeforeground="#fff",
                              padx=12, pady=8, cursor="hand2")
        clear_btn.pack(side="right", padx=4)
        self.add_tooltip(clear_btn, "Remove all files from queue")

        # Treeview container with border
        tree_container = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        tree_container.pack(fill="both", expand=True, padx=12, pady=(0,8))
        
        cols = ("name","w","h","custom")
        self.tree = ttk.Treeview(tree_container, columns=cols, show="headings",
                                  selectmode="extended", style="Treeview")
        self.tree.heading("name", text="Filename", command=lambda: self._sort_tree("name"))
        self.tree.heading("w", text="W", command=lambda: self._sort_tree("w"))
        self.tree.heading("h", text="H", command=lambda: self._sort_tree("h"))
        self.tree.heading("custom", text="★", command=lambda: self._sort_tree("custom"))
        self.tree.column("name", width=150, minwidth=100)
        self.tree.column("w", width=40, minwidth=35, anchor="center")
        self.tree.column("h", width=40, minwidth=35, anchor="center")
        self.tree.column("custom", width=24, minwidth=24, anchor="center")
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Delete>", self._remove_selected)
        self.tree.bind("<Double-Button-1>", lambda e: self._preview_selected())
        self.tree.bind("<Button-3>", self._show_context_menu)  # Right-click
        
        # Create context menu
        self._context_menu = tk.Menu(self.tree, tearoff=0, bg=CARD, fg=TEXT,
                                      activebackground=ACCENT, activeforeground="#fff")
        self._context_menu.add_command(label="Preview", command=self._preview_selected)
        self._context_menu.add_command(label="Remove", command=self._remove_selected)
        self._context_menu.add_separator()
        self._context_menu.add_command(label="Select All", command=self._select_all_handler)
        self._context_menu.add_command(label="Invert Selection", command=self._invert_selection)
        self._context_menu.add_separator()
        self._context_menu.add_command(label="Open in Explorer", command=self._open_in_explorer)
        
        # Drag and drop hint
        hint = tk.Label(parent, text="💡 Drag & drop files/folders • Double-click to preview • Right-click for options",
                        bg=PANEL, fg=TEXT_SEC, font=(FONT_BODY, 8, "italic"))
        hint.pack(padx=12, pady=(0,4))

        # Remove selected button
        rm = tk.Button(parent, text="Remove Selected", command=self._remove_selected,
                       bg=CARD, fg=TEXT_SEC, relief="flat", font=(FONT_BODY, 9),
                       activebackground=DANGER, activeforeground="#fff",
                       padx=12, pady=8, cursor="hand2")
        rm.pack(padx=12, pady=(0,12), fill="x")

    # ═══════════════════════════════════════════════════════════════════════
    #  CENTRE PANEL — Settings with refined cards and sections
    # ═══════════════════════════════════════════════════════════════════════
    def _build_centre(self, parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        vsb = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        inner = tk.Frame(canvas, bg=BG)
        win = canvas.create_window((0,0), window=inner, anchor="nw")
        
        def _on_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win, width=canvas.winfo_width())
        inner.bind("<Configure>", _on_configure)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        
        def _mousewheel(e):
            canvas.yview_scroll(int(-1*(e.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _mousewheel)
        
        pad = {"padx": 20, "pady": 6}
        
        # ═══════════════════════════════════════════════════════════════════
        #  SECTION 1: GLOBAL SIZE
        # ═══════════════════════════════════════════════════════════════════
        self._section(inner, "① GLOBAL SIZE", pad)
        gsize = self._card(inner, pad)
        
        # Mode selector with pill-style buttons
        self._global_mode = tk.StringVar(value="pixels")
        mrow = tk.Frame(gsize, bg=CARD)
        mrow.pack(fill="x", pady=(0,12))
        
        tk.Label(mrow, text="Mode:", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(side="left", padx=(0,12))
        
        modes = [("pixels", "Pixels"), ("percent", "Percent"), 
                 ("longest", "Fit Longest"), ("shortest", "Fit Shortest")]
        for val, lbl in modes:
            rb = tk.Radiobutton(mrow, text=lbl, variable=self._global_mode,
                                value=val, bg=CARD, fg=TEXT, selectcolor=ACCENT,
                                activebackground=CARD, activeforeground=ACCENT,
                                font=(FONT_BODY, 9), cursor="hand2",
                                command=self._on_mode_change)
            rb.pack(side="left", padx=10)
        
        # Width/Height inputs in a row
        wh_frame = tk.Frame(gsize, bg=CARD)
        wh_frame.pack(fill="x", pady=4)
        
        # Width
        tk.Label(wh_frame, text="Width", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._g_width = tk.StringVar(value="")
        self._g_width.trace_add("write", lambda *_: self._on_dimension_change("width"))
        self._g_width_entry = self._spinbox(wh_frame, self._g_width, 1, 99999)
        self._g_width_entry.pack(side="left", padx=6)
        tk.Label(wh_frame, text="px", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(side="left", padx=(0,20))
        
        # Height
        tk.Label(wh_frame, text="Height", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._g_height = tk.StringVar(value="")
        self._g_height.trace_add("write", lambda *_: self._on_dimension_change("height"))
        self._g_height_entry = self._spinbox(wh_frame, self._g_height, 1, 99999)
        self._g_height_entry.pack(side="left", padx=6)
        tk.Label(wh_frame, text="px", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(side="left")
        
        # Aspect lock
        self._g_lock = tk.BooleanVar(value=False)
        lock_cb = tk.Checkbutton(gsize, text="Lock aspect ratio", variable=self._g_lock,
                                  bg=CARD, fg=TEXT, selectcolor=ACCENT,
                                  activebackground=CARD, activeforeground=TEXT,
                                  font=(FONT_BODY, 9), cursor="hand2")
        lock_cb.pack(anchor="w", pady=(8,0))
        self.add_tooltip(lock_cb, "When enabled, changing width recalculates height proportionally")
        
        # ═══════════════════════════════════════════════════════════════════
        #  SECTION 2: RESAMPLING & QUALITY
        # ═══════════════════════════════════════════════════════════════════
        self._section(inner, "② RESAMPLING & QUALITY", pad)
        rsamp = self._card(inner, pad)
        
        # Filter dropdown
        rrow = tk.Frame(rsamp, bg=CARD)
        rrow.pack(fill="x", pady=4)
        tk.Label(rrow, text="Filter", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._resample_var = tk.StringVar(value="Lanczos (Best)")
        self._resample_var.trace_add("write", lambda *_: self._auto_preview())
        cb = ttk.Combobox(rrow, textvariable=self._resample_var,
                          values=list(RESAMPLE_MAP.keys()),
                          state="readonly", width=20)
        cb.pack(side="left", padx=4)
        self.add_tooltip(cb, "Lanczos = best quality anti-aliasing.\nNearest = no anti-aliasing (pixel art).")
        
        # Sharpen toggle
        self._sharpen_var = tk.BooleanVar(value=False)
        self._sharpen_var.trace_add("write", lambda *_: self._auto_preview())
        sh = tk.Checkbutton(rsamp, text="Apply sharpen after resize",
                            variable=self._sharpen_var,
                            bg=CARD, fg=TEXT, selectcolor=ACCENT,
                            activebackground=CARD, activeforeground=TEXT,
                            font=(FONT_BODY, 9), cursor="hand2")
        sh.pack(anchor="w", pady=(10,0))
        
        # Sharpen amount slider
        self._sharpen_amt = tk.DoubleVar(value=1.0)
        self._sharpen_amt.trace_add("write", lambda *_: self._auto_preview())
        srow = tk.Frame(rsamp, bg=CARD)
        srow.pack(fill="x", pady=4)
        tk.Label(srow, text="Amount", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        tk.Scale(srow, variable=self._sharpen_amt, from_=0.5, to=3.0,
                 resolution=0.1, orient="horizontal", length=180,
                 bg=CARD, fg=TEXT, troughcolor=BORDER,
                 highlightthickness=0, sliderrelief="flat",
                 activebackground=ACCENT, font=(FONT_BODY, 8)).pack(side="left", padx=4)
        tk.Label(srow, textvariable=self._sharpen_amt, bg=CARD, fg=ACCENT,
                 font=(FONT_BODY, 9, "bold")).pack(side="left", padx=8)
        
        # ═══════════════════════════════════════════════════════════════════
        #  SECTION 3: OUTPUT
        # ═══════════════════════════════════════════════════════════════════
        self._section(inner, "③ OUTPUT", pad)
        out = self._card(inner, pad)
        
        # Save mode
        self._save_mode = tk.StringVar(value="copy_same")
        save_modes = [("copy_same", "Copy — same folder"),
                      ("copy_other", "Copy — different folder"),
                      ("replace", "Replace original")]
        for val, lbl in save_modes:
            rb = tk.Radiobutton(out, text=lbl, variable=self._save_mode,
                                value=val, bg=CARD, fg=TEXT, selectcolor=ACCENT,
                                activebackground=CARD, activeforeground=ACCENT,
                                font=(FONT_BODY, 9), cursor="hand2",
                                command=self._toggle_output_dir)
            rb.pack(anchor="w", pady=3)
        
        # Output folder
        self._out_dir_var = tk.StringVar(value="")
        self._out_dir_frame = tk.Frame(out, bg=CARD)
        self._out_dir_frame.pack(fill="x", pady=(8,0))
        tk.Label(self._out_dir_frame, text="Folder", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        tk.Entry(self._out_dir_frame, textvariable=self._out_dir_var,
                 bg=INPUT_BG, fg=TEXT, insertbackground=ACCENT,
                 relief="flat", font=(FONT_BODY, 9), width=26).pack(side="left", padx=4)
        tk.Button(self._out_dir_frame, text="Browse", command=self._browse_out_dir,
                  bg=BORDER, fg=TEXT, relief="flat", font=(FONT_BODY, 9),
                  activebackground=ACCENT, activeforeground="#fff",
                  padx=10, pady=4, cursor="hand2").pack(side="left")
        self._toggle_output_dir()
        
        # Naming
        nrow = tk.Frame(out, bg=CARD)
        nrow.pack(fill="x", pady=(12,4))
        tk.Label(nrow, text="Naming", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._naming_mode = tk.StringVar(value="keep")
        naming_opts = [("keep", "Keep"), ("prefix", "Prefix"), 
                       ("suffix", "Suffix"), ("custom", "Template")]
        for val, lbl in naming_opts:
            rb = tk.Radiobutton(nrow, text=lbl, variable=self._naming_mode,
                                value=val, bg=CARD, fg=TEXT, selectcolor=ACCENT,
                                activebackground=CARD, activeforeground=ACCENT,
                                font=(FONT_BODY, 9), cursor="hand2",
                                command=self._toggle_naming)
            rb.pack(side="left", padx=6)
        
        self._naming_val = tk.StringVar(value="_resized")
        self._naming_entry_frame = tk.Frame(out, bg=CARD)
        self._naming_entry_frame.pack(fill="x", pady=2)
        self._naming_hint = tk.Label(self._naming_entry_frame, text="Value", 
                                      bg=CARD, fg=TEXT_SEC, font=(FONT_BODY, 9), 
                                      width=8, anchor="w")
        self._naming_hint.pack(side="left")
        self._naming_entry = tk.Entry(self._naming_entry_frame, textvariable=self._naming_val,
                                       bg=INPUT_BG, fg=TEXT, insertbackground=ACCENT,
                                       relief="flat", font=(FONT_BODY, 9), width=26)
        self._naming_entry.pack(side="left", padx=4)
        tk.Label(self._naming_entry_frame, text="{name} {w} {h} {n}", 
                 bg=CARD, fg=TEXT_SEC, font=(FONT_BODY, 8)).pack(side="left")
        self._toggle_naming()
        
        # Format conversion
        frow = tk.Frame(out, bg=CARD)
        frow.pack(fill="x", pady=(12,4))
        tk.Label(frow, text="Format", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._format_var = tk.StringVar(value="keep")
        fmt_cb = ttk.Combobox(frow, textvariable=self._format_var,
                               values=["keep", "JPEG", "PNG", "WEBP", "BMP", "TIFF"],
                               state="readonly", width=10)
        fmt_cb.pack(side="left", padx=4)
        self.add_tooltip(fmt_cb, "Convert all output images to this format")
        
        # Quality slider
        qrow = tk.Frame(out, bg=CARD)
        qrow.pack(fill="x", pady=4)
        tk.Label(qrow, text="Quality", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._quality_var = tk.IntVar(value=95)
        tk.Scale(qrow, variable=self._quality_var, from_=1, to=100,
                 orient="horizontal", length=180,
                 bg=CARD, fg=TEXT, troughcolor=BORDER,
                 highlightthickness=0, sliderrelief="flat",
                 activebackground=ACCENT, font=(FONT_BODY, 8)).pack(side="left", padx=4)
        tk.Label(qrow, textvariable=self._quality_var, bg=CARD, fg=ACCENT,
                 font=(FONT_BODY, 9, "bold")).pack(side="left", padx=8)
        
        # ═══════════════════════════════════════════════════════════════════
        #  SECTION 4: PER-IMAGE OVERRIDE
        # ═══════════════════════════════════════════════════════════════════
        self._section(inner, "④ PER-IMAGE OVERRIDE", pad)
        per_info = tk.Label(inner, text="Select a file from the queue to configure individual settings",
                            bg=BG, fg=TEXT_SEC, font=(FONT_BODY, 8, "italic"))
        per_info.pack(padx=pad["padx"], pady=(0,4), anchor="w")
        
        self._per_card = self._card(inner, pad)
        self._build_per_image_panel(self._per_card)
        
        # ═══════════════════════════════════════════════════════════════════
        #  SECTION 5: ACTIONS
        # ═══════════════════════════════════════════════════════════════════
        self._section(inner, "⑤ ACTIONS", pad)
        act = self._card(inner, pad)
        arow = tk.Frame(act, bg=CARD)
        arow.pack(fill="x")
        
        # Primary action button
        run_btn = tk.Button(arow, text="▶  START BATCH", command=self._start_batch,
                            bg=ACCENT, fg="#fff", relief="flat",
                            font=(FONT_BODY, 11, "bold"),
                            activebackground=ACCENT_DIM, activeforeground="#fff",
                            padx=20, pady=10, cursor="hand2")
        run_btn.pack(side="left", padx=(0,12))
        
        # Secondary action
        prev_btn = tk.Button(arow, text="⟳ Preview", command=self._preview_selected,
                             bg=CARD, fg=TEXT, relief="flat", font=(FONT_BODY, 10),
                             activebackground=CARD_HOVER, activeforeground=TEXT,
                             padx=14, pady=10, cursor="hand2")
        prev_btn.pack(side="left", padx=4)
        
        # Log output
        self._log_var = tk.StringVar(value="")
        tk.Label(inner, textvariable=self._log_var, bg=BG, fg=SUCCESS,
                 font=(FONT_BODY, 9), wraplength=520, justify="left"
                 ).pack(padx=20, pady=(8,16), anchor="w")

    # ═══════════════════════════════════════════════════════════════════════
    #  PER-IMAGE PANEL — Override settings for selected file
    # ═══════════════════════════════════════════════════════════════════════
    def _build_per_image_panel(self, parent):
        self._pi_use_custom = tk.BooleanVar(value=False)
        en = tk.Checkbutton(parent, text="Override global settings for selected image",
                            variable=self._pi_use_custom,
                            bg=CARD, fg=TEXT, selectcolor=ACCENT,
                            activebackground=CARD, activeforeground=TEXT,
                            font=(FONT_BODY, 9), cursor="hand2",
                            command=self._toggle_per_image)
        en.pack(anchor="w", pady=(0,8))
        
        self._pi_frame = tk.Frame(parent, bg=CARD)
        self._pi_frame.pack(fill="x")
        
        # Width
        wrow = tk.Frame(self._pi_frame, bg=CARD)
        wrow.pack(fill="x", pady=2)
        tk.Label(wrow, text="Width", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._pi_width = tk.StringVar(value="")
        self._pi_width_entry = self._spinbox(wrow, self._pi_width, 1, 99999)
        self._pi_width_entry.pack(side="left", padx=4)
        
        # Height
        hrow = tk.Frame(self._pi_frame, bg=CARD)
        hrow.pack(fill="x", pady=2)
        tk.Label(hrow, text="Height", bg=CARD, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), width=8, anchor="w").pack(side="left")
        self._pi_height = tk.StringVar(value="")
        self._pi_height_entry = self._spinbox(hrow, self._pi_height, 1, 99999)
        self._pi_height_entry.pack(side="left", padx=4)
        
        # Aspect lock
        self._pi_lock = tk.BooleanVar(value=False)
        tk.Checkbutton(self._pi_frame, text="Lock aspect ratio", variable=self._pi_lock,
                       bg=CARD, fg=TEXT, selectcolor=ACCENT,
                       activebackground=CARD, activeforeground=TEXT,
                       font=(FONT_BODY, 9), cursor="hand2").pack(anchor="w", pady=(4,0))
        
        self._toggle_per_image()

    # ═══════════════════════════════════════════════════════════════════════
    #  RIGHT PANEL — Preview with zoom controls
    # ═══════════════════════════════════════════════════════════════════════
    def _build_right(self, parent):
        # Header
        tk.Label(parent, text="PREVIEW", bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9, "bold")
                 ).pack(padx=16, pady=(16,8), anchor="w")
        
        # Preview canvas with subtle border
        preview_container = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        preview_container.pack(fill="both", expand=True, padx=12, pady=(0,8))
        
        self._preview_canvas = tk.Canvas(preview_container, bg=INPUT_BG,
                                          highlightthickness=0)
        self._preview_canvas.pack(fill="both", expand=True)
        
        # Preview info
        self._preview_info = tk.Label(parent, text="No image selected",
                                       bg=PANEL, fg=TEXT_SEC,
                                       font=(FONT_BODY, 9), justify="center")
        self._preview_info.pack(pady=(0,8))
        
        # Zoom controls
        zrow = tk.Frame(parent, bg=PANEL)
        zrow.pack(fill="x", padx=16, pady=(0,8))
        
        tk.Label(zrow, text="Zoom", bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(side="left")
        
        self._zoom_var = tk.IntVar(value=100)
        tk.Scale(zrow, variable=self._zoom_var, from_=10, to=400,
                 orient="horizontal", length=160,
                 bg=PANEL, fg=TEXT, troughcolor=BORDER,
                 highlightthickness=0, sliderrelief="flat",
                 activebackground=ACCENT, font=(FONT_BODY, 8),
                 command=lambda *_: self._refresh_preview()).pack(side="left", padx=8)
        
        tk.Label(zrow, textvariable=self._zoom_var, bg=PANEL, fg=ACCENT,
                 font=(FONT_BODY, 10, "bold")).pack(side="left")
        tk.Label(zrow, text="%", bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(side="left")
        
        # Original info
        self._orig_info = tk.Label(parent, text="", bg=PANEL, fg=TEXT_SEC,
                                    font=(FONT_BODY, 8), justify="center")
        self._orig_info.pack(pady=(0,12))

    # ═══════════════════════════════════════════════════════════════════════
    #  HELPERS — Section headers, cards, and background
    # ═══════════════════════════════════════════════════════════════════════
    def _section(self, parent, title, pad):
        """Section header with accent underline."""
        frame = tk.Frame(parent, bg=BG)
        frame.pack(fill="x", padx=pad["padx"], pady=(16,4))
        
        label = tk.Label(frame, text=title, bg=BG, fg=ACCENT,
                         font=(FONT_BODY, 10, "bold"))
        label.pack(side="left")
        
        # Subtle accent line
        line = tk.Frame(frame, bg=ACCENT, height=2)
        line.pack(side="left", fill="x", expand=True, padx=12, pady=(0,0))
    
    def _card(self, parent, pad):
        """Card container with subtle styling."""
        f = tk.Frame(parent, bg=CARD, bd=0, relief="flat",
                     highlightthickness=1, highlightbackground=BORDER)
        f.pack(fill="x", padx=pad["padx"], pady=pad["pady"])
        inner = tk.Frame(f, bg=CARD)
        inner.pack(fill="x", padx=16, pady=12)
        return inner
    
    def _spinbox(self, parent, var, lo, hi):
        """Styled spinbox for numeric input."""
        sb = tk.Spinbox(parent, textvariable=var, from_=lo, to=hi,
                        width=8, bg=INPUT_BG, fg=TEXT,
                        relief="flat", insertbackground=ACCENT,
                        buttonbackground=BORDER, disabledbackground=INPUT_BG,
                        font=(FONT_BODY, 10))
        return sb
    
    def _draw_background(self):
        """Draw atmospheric mesh gradient background."""
        w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        
        # Create gradient layers
        self._bg_canvas.configure(width=w, height=h)
        
        # Base gradient - subtle teal glow from top-left
        self._bg_canvas.create_oval(-w*0.3, -h*0.2, w*0.5, h*0.6,
                                     fill="", outline="", tags=("glow1",))
        self._bg_canvas.create_oval(w*0.6, h*0.4, w*1.2, h*1.1,
                                     fill="", outline="", tags=("glow2",))
        
        # Apply gradient colors via tags (handled in after_bind)
        def apply_gradients():
            try:
                # Subtle radial glow effect
                self._bg_canvas.delete("glow1")
                self._bg_canvas.delete("glow2")
                
                # Draw subtle gradient circles
                for x, y, r in [(-w*0.2, -h*0.1, w*0.6), (w*0.7, h*0.5, w*0.5)]:
                    self._bg_canvas.create_oval(x, y, x+r, y+r, fill="", outline="")
            except:
                pass
        
        self.root.after(100, apply_gradients)

    # ═══════════════════════════════════════════════════════════════════════
    #  KEYBOARD SHORTCUTS & QOL FEATURES
    # ═══════════════════════════════════════════════════════════════════════
    def _bind_shortcuts(self):
        """Bind keyboard shortcuts for common actions."""
        self.root.bind("<Control-o>", lambda e: self.add_files())
        self.root.bind("<Control-O>", lambda e: self.add_folder())
        self.root.bind("<Control-w>", lambda e: self.clear_all())
        self.root.bind("<Control-r>", lambda e: self._preview_selected())
        self.root.bind("<Return>", lambda e: self._start_batch())
        self.root.bind("<F5>", lambda e: self._refresh_preview())
        self.root.bind("<Control-a>", self._select_all_handler)
        self.root.bind("<Escape>", lambda e: self.tree.selection_remove(*self.tree.selection()))
    
    def _select_all_handler(self, event=None):
        """Select all items in the tree - proper event handler."""
        self.tree.focus_set()
        for item in self.tree.get_children():
            self.tree.selection_add(item)
        return "break"  # Prevent default behavior
    
    def _setup_drag_drop(self):
        """Setup drag and drop for files and folders."""
        try:
            # Enable drag and drop on tree
            self.tree.drop_target_register(DND_FILES)
            self.tree.dnd_bind('<<Drop>>', self._on_drop)
            
            # Also enable on main window
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind('<<Drop>>', self._on_drop)
        except Exception as e:
            print(f"Drag-and-drop not available: {e}")
    
    def _on_drop(self, event):
        """Handle dropped files/folders."""
        files = self.root.tk.splitlist(event.data)
        for item in files:
            item = item.strip('{}')  # Remove braces if present
            if os.path.isfile(item):
                # Check if it's an image
                if any(item.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.gif', '.tga']):
                    self._add_image(item)
            elif os.path.isdir(item):
                # Add all images from folder
                self._add_folder_images(item, recurse=True)
        self._refresh_tree()
        return event.action
    
    def _add_folder_images(self, folder, recurse=True):
        """Add all images from a folder."""
        exts = ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.gif', '.tga']
        found = []
        if recurse:
            for root, dirs, files in os.walk(folder):
                for f in files:
                    if any(f.lower().endswith(e) for e in exts):
                        found.append(os.path.join(root, f))
        else:
            for f in os.listdir(folder):
                fp = os.path.join(folder, f)
                if os.path.isfile(fp) and any(f.lower().endswith(e) for e in exts):
                    found.append(fp)
        
        for p in found:
            self._add_image(p)
        
        # Start watching this folder
        self._watch_folder(folder)
        return len(found)
    
    def _watch_folder(self, folder):
        """Start watching a folder for changes."""
        if folder in self._watched_folders:
            return
        
        self._watched_folders.add(folder)
        
        # Create observer if not exists
        if self._folder_observer is None:
            self._folder_observer = Observer()
            self._folder_observer.start()
        
        # Create event handler
        handler = FolderWatchHandler(self)
        self._folder_observer.schedule(handler, folder, recursive=True)
        
        self._set_status(f"👁 Watching folder: {folder}")
    
    def _on_folder_change(self, path, event_type):
        """Handle folder change events."""
        if event_type in ('created', 'modified'):
            if any(path.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.gif', '.tga']):
                # Add new image
                self.root.after(100, lambda: self._add_image(path))
                self.root.after(200, self._refresh_tree)
        elif event_type == 'deleted':
            # Remove deleted image
            self.root.after(100, lambda: self._remove_image_by_path(path))
            self.root.after(200, self._refresh_tree)
    
    def _remove_image_by_path(self, path):
        """Remove an image by its path."""
        self.images = [img for img in self.images if img.path != path]
    
    def _sort_tree(self, col):
        """Sort tree by column with improved sorting."""
        if self._sort_column == col:
            self._sort_reverse = not self._sort_reverse
        else:
            self._sort_column = col
            self._sort_reverse = False
        
        # Get data with indices
        data = []
        for i, entry in enumerate(self.images):
            if col == "name":
                val = entry.name.lower()
            elif col == "w":
                try:
                    with Image.open(entry.path) as im:
                        val = im.width
                except:
                    val = 0
            elif col == "h":
                try:
                    with Image.open(entry.path) as im:
                        val = im.height
                except:
                    val = 0
            elif col == "custom":
                val = 1 if entry.use_custom else 0
            elif col == "size":
                try:
                    val = os.path.getsize(entry.path)
                except:
                    val = 0
            elif col == "type":
                val = Path(entry.path).suffix.lower()
            elif col == "date":
                try:
                    val = os.path.getmtime(entry.path)
                except:
                    val = 0
            else:
                val = entry.name.lower()
            data.append((i, val))
        
        # Sort
        data.sort(key=lambda x: x[1], reverse=self._sort_reverse)
        
        # Reorder images list
        self.images = [self.images[i] for i, _ in data]
        
        # Refresh tree
        self._refresh_tree()
        
        # Update heading to show sort direction
        for c in ("name", "w", "h", "custom"):
            text = {"name": "Filename", "w": "W", "h": "H", "custom": "★"}[c]
            if c == col:
                text += " ▼" if self._sort_reverse else " ▲"
            self.tree.heading(c, text=text)
    
    def _on_dimension_change(self, changed):
        """Handle aspect ratio lock when dimensions change."""
        if not self._g_lock.get():
            return
        
        if self.selected_index is None or self.selected_index >= len(self.images):
            return
        
        entry = self.images[self.selected_index]
        try:
            with Image.open(entry.path) as im:
                orig_w, orig_h = im.size
                aspect = orig_w / orig_h
                
                if changed == "width":
                    try:
                        new_w = int(self._g_width.get())
                        new_h = int(new_w / aspect)
                        self._g_height.trace_remove("write", self._g_height.trace_info()[0][1])
                        self._g_height.set(str(new_h))
                        self._g_height.trace_add("write", lambda *_: self._on_dimension_change("height"))
                    except:
                        pass
                elif changed == "height":
                    try:
                        new_h = int(self._g_height.get())
                        new_w = int(new_h * aspect)
                        self._g_width.trace_remove("write", self._g_width.trace_info()[0][1])
                        self._g_width.set(str(new_w))
                        self._g_width.trace_add("write", lambda *_: self._on_dimension_change("width"))
                    except:
                        pass
        except:
            pass
    
    def _auto_preview(self):
        """Auto-refresh preview when settings change."""
        if self.selected_index is not None:
            # Debounce preview updates
            if self._preview_after:
                self.root.after_cancel(self._preview_after)
            self._preview_after = self.root.after(300, self._refresh_preview)
    
    def _show_shortcuts(self):
        """Display keyboard shortcuts dialog."""
        dlg = tk.Toplevel(self.root)
        dlg.title("Keyboard Shortcuts")
        dlg.configure(bg=PANEL)
        dlg.geometry("420x520")
        dlg.resizable(False, False)
        dlg.grab_set()
        
        # Header
        tk.Label(dlg, text="⌨ Keyboard Shortcuts", bg=PANEL, fg=TEXT,
                 font=(FONT_DISPLAY, 14, "bold")).pack(pady=(20,10), padx=24, anchor="w")
        
        # Separator
        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x", padx=24, pady=10)
        
        # Shortcuts list
        shortcuts = [
            ("Ctrl+O", "Add files"),
            ("Ctrl+Shift+O", "Add folder"),
            ("Ctrl+W", "Clear all files"),
            ("Ctrl+R", "Preview selected"),
            ("F5", "Refresh preview"),
            ("Ctrl+A", "Select all"),
            ("Delete", "Remove selected"),
            ("Double-click", "Preview image"),
            ("Right-click", "Context menu"),
            ("Drag & Drop", "Add files/folders"),
            ("Enter", "Start batch processing"),
            ("Escape", "Clear selection"),
        ]
        
        list_frame = tk.Frame(dlg, bg=PANEL)
        list_frame.pack(fill="both", expand=True, padx=24, pady=10)
        
        for key, desc in shortcuts:
            row = tk.Frame(list_frame, bg=PANEL)
            row.pack(fill="x", pady=4)
            
            tk.Label(row, text=key, bg=CARD, fg=ACCENT,
                     font=(FONT_MONO, 9, "bold"),
                     padx=10, pady=4).pack(side="left")
            
            tk.Label(row, text=desc, bg=PANEL, fg=TEXT,
                     font=(FONT_BODY, 10)).pack(side="left", padx=12)
        
        # Close button
        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x", padx=24, pady=10)
        tk.Button(dlg, text="Close", command=dlg.destroy,
                  bg=ACCENT, fg="#fff", relief="flat",
                  font=(FONT_BODY, 10, "bold"),
                  activebackground=ACCENT_DIM, activeforeground="#fff",
                  padx=20, pady=8, cursor="hand2").pack(pady=(0,20))
    
    def _show_context_menu(self, event):
        """Show context menu on right-click."""
        # Select item under cursor
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self._context_menu.post(event.x_root, event.y_root)
    
    def _invert_selection(self):
        """Invert current selection."""
        all_items = set(self.tree.get_children())
        selected = set(self.tree.selection())
        to_select = all_items - selected
        
        self.tree.selection_remove(*selected)
        for item in to_select:
            self.tree.selection_add(item)
    
    def _open_in_explorer(self):
        """Open selected file in file explorer."""
        if self.selected_index is not None and self.selected_index < len(self.images):
            entry = self.images[self.selected_index]
            folder = os.path.dirname(entry.path)
            
            # Platform-specific open
            import platform
            if platform.system() == "Windows":
                os.startfile(folder)
            elif platform.system() == "Darwin":  # macOS
                os.system(f'open "{folder}"')
            else:  # Linux
                os.system(f'xdg-open "{folder}"')
    
    # ── Event handlers ────────────────────────────────────────────────────────
    def _on_mode_change(self):
        mode = self._global_mode.get()
        # Toggle width/height labels
        if mode in ("longest","shortest"):
            self._g_height_entry.config(state="disabled")
        else:
            self._g_height_entry.config(state="normal")

    def _toggle_output_dir(self):
        mode = self._save_mode.get()
        state = "normal" if mode == "copy_other" else "disabled"
        for w in self._out_dir_frame.winfo_children():
            try: w.config(state=state)
            except: pass

    def _toggle_naming(self):
        mode = self._naming_mode.get()
        state = "normal" if mode != "keep" else "disabled"
        self._naming_entry.config(state=state)
        hints = {"prefix":"Prefix:", "suffix":"Suffix:",
                 "custom":"Template:", "keep":"Value:"}
        self._naming_hint.config(text=hints.get(mode,"Value:"))

    def _toggle_per_image(self):
        enabled = self._pi_use_custom.get()
        state = "normal" if enabled else "disabled"
        for w in self._pi_frame.winfo_children():
            try: w.config(state=state)
            except: pass
            for ww in w.winfo_children():
                try: ww.config(state=state)
                except: pass
        # Sync per-image values if we just enabled it and a file is selected
        if enabled and self.selected_index is not None:
            entry = self.images[self.selected_index]
            if not self._pi_width.get():
                try:
                    with Image.open(entry.path) as im:
                        self._pi_width.set(str(im.width))
                        self._pi_height.set(str(im.height))
                except: pass

    def _on_select(self, event=None):
        """Handle tree selection — load per-image settings."""
        sel = self.tree.selection()
        if not sel:
            self.selected_index = None
            return
        iid = sel[-1]
        idx = int(iid)
        self.selected_index = idx
        entry = self.images[idx]
        
        # Load per-image settings into UI
        if entry.use_custom:
            self._pi_use_custom.set(True)
            self._pi_width.set(str(entry.width_var) if entry.width_var else "")
            self._pi_height.set(str(entry.height_var) if entry.height_var else "")
            self._pi_lock.set(entry.lock_var or False)
        else:
            self._pi_use_custom.set(False)
            try:
                with Image.open(entry.path) as im:
                    self._pi_width.set(str(im.width))
                    self._pi_height.set(str(im.height))
            except:
                pass
        self._toggle_per_image()
        self._refresh_preview()
        
        # Show original info
        try:
            with Image.open(entry.path) as im:
                sz = os.path.getsize(entry.path)
                self._orig_info.config(
                    text=f"Original: {im.width} × {im.height}  •  {im.mode}  •  {sz//1024} KB")
        except:
            pass

    def _browse_out_dir(self):
        d = filedialog.askdirectory(title="Select output folder")
        if d: self._out_dir_var.set(d)

    # ── File management ───────────────────────────────────────────────────────
    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select images",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp *.bmp *.tiff *.gif *.tga"),
                       ("All files","*.*")])
        for p in paths:
            self._add_image(p)
        self._refresh_tree()

    def add_folder(self):
        d = filedialog.askdirectory(title="Select folder")
        if not d: return
        dlg = _FolderDialog(self.root, d)
        self.root.wait_window(dlg.win)
        if dlg.result is None: return
        paths, recurse, exts, watch = dlg.result
        exts = [e.lower() for e in exts]
        found = []
        if recurse:
            for root, dirs, files in os.walk(d):
                for f in files:
                    if any(f.lower().endswith(e) for e in exts):
                        found.append(os.path.join(root, f))
        else:
            for f in os.listdir(d):
                fp = os.path.join(d, f)
                if os.path.isfile(fp) and any(f.lower().endswith(e) for e in exts):
                    found.append(fp)
        for p in found:
            self._add_image(p)
        self._refresh_tree()
        
        # Watch folder if requested
        if watch:
            self._watch_folder(d)
        
        self._set_status(f"Added {len(found)} images from folder" + (" • Watching for changes" if watch else ""))

    def _add_image(self, path):
        # Avoid duplicates
        if any(e.path == path for e in self.images):
            return
        self.images.append(ImageEntry(path))

    def clear_all(self):
        if not self.images: return
        if messagebox.askyesno("Clear all", "Remove all files from the queue?"):
            self.images.clear()
            self._refresh_tree()
            self._clear_preview()

    def _remove_selected(self, event=None):
        sel = self.tree.selection()
        for iid in sorted(sel, reverse=True):
            idx = int(iid)
            self.images.pop(idx)
        self._refresh_tree()
        self.selected_index = None
        self._clear_preview()

    def _refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        for i, entry in enumerate(self.images):
            try:
                with Image.open(entry.path) as im:
                    w,h = im.size
            except:
                w,h = "?","?"
            star = "★" if entry.use_custom else ""
            self.tree.insert("", "end", iid=str(i),
                             values=(entry.name, w, h, star))
        self._count_var.set(f"{len(self.images)} file{'s' if len(self.images)!=1 else ''}")

    # ── Preview ───────────────────────────────────────────────────────────────
    def _clear_preview(self):
        self._preview_canvas.delete("all")
        self._preview_info.config(text="No image selected")
        self._orig_info.config(text="")
        self.preview_tk = None

    def _preview_selected(self):
        if self.selected_index is None:
            messagebox.showinfo("Preview", "Select an image from the queue first.")
            return
        self._refresh_preview()

    def _refresh_preview(self):
        if self.selected_index is None or self.selected_index >= len(self.images):
            return
        entry = self.images[self.selected_index]
        try:
            img = Image.open(entry.path)
        except:
            return
        # Compute target size
        tw, th = self._compute_target(img, entry)
        # Resample
        filt  = RESAMPLE_MAP[self._resample_var.get()]
        resized = img.resize((tw, th), filt)
        if self._sharpen_var.get():
            from PIL import ImageFilter, ImageEnhance
            resized = ImageEnhance.Sharpness(resized).enhance(self._sharpen_amt.get())

        # Apply zoom
        zoom   = self._zoom_var.get() / 100
        cw     = max(self._preview_canvas.winfo_width(), 100)
        ch     = max(self._preview_canvas.winfo_height(), 100)
        disp_w = min(int(tw*zoom), cw*4)
        disp_h = min(int(th*zoom), ch*4)
        # Fit to canvas preserving aspect
        scale  = min(cw/max(disp_w,1), ch/max(disp_h,1))
        final_w = max(int(disp_w*scale),1)
        final_h = max(int(disp_h*scale),1)
        display = resized.resize((final_w, final_h), Image.NEAREST)
        self.preview_tk = ImageTk.PhotoImage(display)
        self._preview_canvas.delete("all")
        self._preview_canvas.create_image(cw//2, ch//2,
                                           anchor="center",
                                           image=self.preview_tk)
        self._preview_info.config(
            text=f"Preview: {tw}×{th}  (zoom {self._zoom_var.get()}%)")

    def _compute_target(self, img, entry=None):
        use_custom = entry and entry.use_custom
        if use_custom:
            try:
                tw = int(entry.width_var)
                th = int(entry.height_var)
                return max(1,tw), max(1,th)
            except: pass

        mode = self._global_mode.get()
        try: gw = int(self._g_width.get())
        except: gw = img.width
        try: gh = int(self._g_height.get())
        except: gh = img.height

        if mode == "pixels":
            return max(1,gw), max(1,gh)
        elif mode == "percent":
            return max(1,int(img.width*gw/100)), max(1,int(img.height*gh/100))
        elif mode == "longest":
            longest = max(img.width, img.height)
            scale = gw / longest
            return max(1,int(img.width*scale)), max(1,int(img.height*scale))
        elif mode == "shortest":
            shortest = min(img.width, img.height)
            scale = gw / shortest
            return max(1,int(img.width*scale)), max(1,int(img.height*scale))
        return img.width, img.height

    # ── Batch processing ──────────────────────────────────────────────────────
    def _start_batch(self):
        if not self.images:
            messagebox.showwarning("No images", "Add some images to the queue first.")
            return
        save_mode = self._save_mode.get()
        out_dir   = self._out_dir_var.get()
        if save_mode == "copy_other" and not out_dir:
            messagebox.showerror("Output folder", "Please select an output folder.")
            return
        if save_mode == "copy_other" and not os.path.isdir(out_dir):
            try: os.makedirs(out_dir, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create output folder:\n{e}")
                return
        # Save per-image custom settings before batch
        self._commit_per_image()
        threading.Thread(target=self._batch_worker,
                         args=(save_mode, out_dir), daemon=True).start()

    def _commit_per_image(self):
        if self.selected_index is None: return
        entry = self.images[self.selected_index]
        entry.use_custom = self._pi_use_custom.get()
        if entry.use_custom:
            entry.width_var  = self._pi_width.get()
            entry.height_var = self._pi_height.get()
            entry.lock_var   = self._pi_lock.get()

    def _batch_worker(self, save_mode, out_dir):
        total   = len(self.images)
        done    = 0
        errors  = []
        filt    = RESAMPLE_MAP[self._resample_var.get()]
        sharpen = self._sharpen_var.get()
        sh_amt  = self._sharpen_amt.get()
        fmt     = self._format_var.get()
        qual    = self._quality_var.get()
        naming  = self._naming_mode.get()
        nval    = self._naming_val.get()
        
        import time
        start_time = time.time()

        for i, entry in enumerate(self.images):
            pct = (i / total) * 100
            elapsed = time.time() - start_time
            if i > 0:
                eta = (elapsed / i) * (total - i)
                eta_str = f" • ETA {int(eta)}s"
            else:
                eta_str = ""
            
            self._set_status(f"Processing {i+1}/{total}: {entry.name}{eta_str}")
            self._prog_var.set(pct)

            try:
                img = Image.open(entry.path)
                tw, th = self._compute_target(img, entry)
                resized = img.resize((tw, th), filt)
                if sharpen:
                    from PIL import ImageEnhance
                    resized = ImageEnhance.Sharpness(resized).enhance(sh_amt)

                # Determine output format
                src_ext  = Path(entry.path).suffix
                out_ext  = {"JPEG":".jpg","PNG":".png","WEBP":".webp",
                             "BMP":".bmp","TIFF":".tif"}.get(fmt, src_ext)
                out_fmt_name = fmt if fmt != "keep" else None

                # Name
                stem = Path(entry.path).stem
                n    = str(i+1).zfill(4)
                if naming == "keep":
                    out_name = stem + out_ext
                elif naming == "prefix":
                    out_name = nval + stem + out_ext
                elif naming == "suffix":
                    out_name = stem + nval + out_ext
                elif naming == "custom":
                    tmpl = nval
                    tmpl = tmpl.replace("{name}", stem)
                    tmpl = tmpl.replace("{w}", str(tw))
                    tmpl = tmpl.replace("{h}", str(th))
                    tmpl = tmpl.replace("{n}", n)
                    out_name = tmpl + out_ext

                # Output path
                if save_mode == "replace":
                    out_path = entry.path
                elif save_mode == "copy_same":
                    out_path = os.path.join(os.path.dirname(entry.path), out_name)
                else:
                    out_path = os.path.join(out_dir, out_name)

                # Save
                save_kwargs = {}
                if out_fmt_name in ("JPEG","keep") or out_ext.lower() in (".jpg",".jpeg"):
                    save_kwargs["quality"] = qual
                    # Convert RGBA → RGB for JPEG
                    if resized.mode in ("RGBA","P"):
                        resized = resized.convert("RGB")

                if out_fmt_name and out_fmt_name != "keep":
                    resized.save(out_path, format=out_fmt_name, **save_kwargs)
                else:
                    resized.save(out_path, **save_kwargs)

                done += 1
            except Exception as e:
                errors.append(f"{entry.name}: {e}")

        self._prog_var.set(100)
        elapsed_total = time.time() - start_time
        msg = f"✓ Done! {done}/{total} images processed in {int(elapsed_total)}s"
        if errors:
            msg += f" • {len(errors)} error(s)"
        self._set_status(msg)
        self._log_var.set(msg + ("\n" + "\n".join(errors[:5]) if errors else ""))
        if errors:
            self.root.after(100, lambda: messagebox.showwarning(
                "Batch complete with errors",
                "\n".join(errors[:10]) + ("\n…" if len(errors)>10 else "")))

    # ── Utility ───────────────────────────────────────────────────────────────
    def _set_status(self, msg):
        self.root.after(0, lambda: self._status_var.set(msg))


class _FolderDialog:
    """Modal dialog for folder import options — styled to match app."""
    def __init__(self, parent, folder):
        self.result = None
        self.win = tk.Toplevel(parent)
        self.win.title("Add Folder")
        self.win.configure(bg=PANEL)
        self.win.grab_set()
        self.win.resizable(False, False)
        self.win.geometry("440x380")
        
        # Header
        tk.Label(self.win, text="Import from folder", bg=PANEL, fg=TEXT,
                 font=(FONT_DISPLAY, 14, "bold")).pack(pady=(20,4), padx=24, anchor="w")
        tk.Label(self.win, text=folder, bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9), wraplength=400).pack(padx=24, anchor="w")
        
        # Separator
        sep = tk.Frame(self.win, bg=BORDER, height=1)
        sep.pack(fill="x", padx=24, pady=14)
        
        # Recursive option
        self._recurse = tk.BooleanVar(value=True)
        tk.Checkbutton(self.win, text="Include subdirectories", variable=self._recurse,
                       bg=PANEL, fg=TEXT, selectcolor=ACCENT,
                       activebackground=PANEL, activeforeground=TEXT,
                       font=(FONT_BODY, 10), cursor="hand2").pack(padx=24, anchor="w")
        
        # Watch folder option
        self._watch = tk.BooleanVar(value=True)
        tk.Checkbutton(self.win, text="👁 Watch folder for changes (live updates)",
                       variable=self._watch,
                       bg=PANEL, fg=TEXT, selectcolor=ACCENT,
                       activebackground=PANEL, activeforeground=TEXT,
                       font=(FONT_BODY, 10), cursor="hand2").pack(padx=24, anchor="w", pady=(4,0))
        
        # File types
        tk.Label(self.win, text="File types:", bg=PANEL, fg=TEXT_SEC,
                 font=(FONT_BODY, 9)).pack(padx=24, pady=(14,6), anchor="w")
        
        self._ext_vars = {}
        ext_row = tk.Frame(self.win, bg=PANEL)
        ext_row.pack(padx=24, anchor="w")
        
        for ext in [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".gif", ".tga"]:
            v = tk.BooleanVar(value=True)
            self._ext_vars[ext] = v
            tk.Checkbutton(ext_row, text=ext, variable=v,
                           bg=PANEL, fg=TEXT, selectcolor=ACCENT,
                           activebackground=PANEL, activeforeground=TEXT,
                           font=(FONT_BODY, 9), cursor="hand2").pack(side="left", padx=4)
        
        # Separator
        sep2 = tk.Frame(self.win, bg=BORDER, height=1)
        sep2.pack(fill="x", padx=24, pady=14)
        
        # Buttons
        brow = tk.Frame(self.win, bg=PANEL)
        brow.pack(fill="x", padx=24, pady=(0,16))
        
        tk.Button(brow, text="Add Images", command=self._ok,
                  bg=ACCENT, fg="#fff", relief="flat",
                  font=(FONT_BODY, 10, "bold"),
                  activebackground=ACCENT_DIM, activeforeground="#fff",
                  padx=18, pady=8, cursor="hand2").pack(side="right")
        
        tk.Button(brow, text="Cancel", command=self.win.destroy,
                  bg=CARD, fg=TEXT, relief="flat", font=(FONT_BODY, 10),
                  activebackground=CARD_HOVER, activeforeground=TEXT,
                  padx=16, pady=8, cursor="hand2").pack(side="right", padx=10)
    
    def _ok(self):
        exts = [e for e, v in self._ext_vars.items() if v.get()]
        if not exts:
            messagebox.showwarning("No extensions", "Select at least one file type.")
            return
        self.result = (None, self._recurse.get(), exts, self._watch.get())
        self.win.destroy()


class FolderWatchHandler(FileSystemEventHandler):
    """Handler for folder watch events."""
    def __init__(self, app):
        self.app = app
        super().__init__()
    
    def on_created(self, event):
        if not event.is_directory:
            self.app._on_folder_change(event.src_path, 'created')
    
    def on_modified(self, event):
        if not event.is_directory:
            self.app._on_folder_change(event.src_path, 'modified')
    
    def on_deleted(self, event):
        if not event.is_directory:
            self.app._on_folder_change(event.src_path, 'deleted')


if __name__ == "__main__":
    # Install dependencies if needed
    try:
        from PIL import Image
    except ImportError:
        import subprocess, sys
        print("Installing Pillow...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow", "-q"])
        from PIL import Image
    
    try:
        from tkinterdnd2 import TkinterDnD  # type: ignore[reportMissingImports]
    except ImportError:
        import subprocess, sys
        print("Installing tkinterdnd2 for drag-and-drop support...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "tkinterdnd2", "-q"])
        from tkinterdnd2 import TkinterDnD  # type: ignore[reportMissingImports]
    
    try:
        from watchdog.observers import Observer  # type: ignore[reportMissingImports]
        from watchdog.events import FileSystemEventHandler  # type: ignore[reportMissingImports]
    except ImportError:
        import subprocess, sys
        print("Installing watchdog for folder monitoring...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "watchdog", "-q"])
        from watchdog.observers import Observer  # type: ignore[reportMissingImports]
        from watchdog.events import FileSystemEventHandler  # type: ignore[reportMissingImports]

    # Use TkinterDnD root for drag-and-drop support
    try:
        root = TkinterDnD.Tk()
    except:
        print("Drag-and-drop not available, using standard Tk")
        root = tk.Tk()
    
    app = BatchResizerApp(root)
    
    # Cleanup on exit
    def on_closing():
        if app._folder_observer:
            app._folder_observer.stop()
            app._folder_observer.join()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()
