import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import time
import random
import logging

logger = logging.getLogger("KeyLoopGUI")

# Constants
COLOR_BG = "#0d111a"          # Deep blue-black main window background
COLOR_SIDEBAR = "#111622"     # Slightly lighter dark blue for sidebar
COLOR_CARD = "#151c2c"        # Card background
COLOR_CARD_BORDER = "#1f293d" # Subtle border around cards
COLOR_ACCENT = "#2563eb"      # Neon blue accent
COLOR_ACCENT_HOVER = "#3b82f6"
COLOR_GREEN = "#10b981"       # Status green (system ready, play)
COLOR_GREEN_HOVER = "#059669"
COLOR_RED = "#ef4444"         # Status red (panic, stop)
COLOR_RED_HOVER = "#dc2626"
COLOR_TEXT_MAIN = "#f3f4f6"   # Near white main text
COLOR_TEXT_MUTED = "#718096"  # Slate grey muted text
COLOR_INPUT_BG = "#1b2336"    # Writable input field backgrounds
COLOR_INPUT_BORDER = "#2d3748"# Writable input field borders

# Tkinter to Keyboard library translations
TK_TO_KEYBOARD = {
    "Escape": "esc",
    "Return": "enter",
    "space": "space",
    "BackSpace": "backspace",
    "Tab": "tab",
    "Shift_L": "shift",
    "Shift_R": "shift",
    "Control_L": "ctrl",
    "Control_R": "ctrl",
    "Alt_L": "alt",
    "Alt_R": "alt",
    "Caps_Lock": "caps lock",
    "Delete": "delete",
    "Insert": "insert",
    "Home": "home",
    "End": "end",
    "Prior": "page up",
    "Next": "page down",
    "Up": "up",
    "Down": "down",
    "Left": "left",
    "Right": "right",
    "Num_Lock": "num lock",
    "Scroll_Lock": "scroll lock",
    "period": ".",
    "comma": ",",
    "slash": "/",
    "backslash": "\\",
    "semicolon": ";",
    "equal": "=",
    "minus": "-",
    "bracketleft": "[",
    "bracketright": "]",
    "quote": "'",
    "backquote": "`",
}

def translate_tkinter_key(event):
    """Translate a tkinter key event to keyboard library key name."""
    keysym = event.keysym
    if keysym in TK_TO_KEYBOARD:
        return TK_TO_KEYBOARD[keysym]
    if len(keysym) == 1:
        return keysym.lower()
    if keysym.startswith("F") and keysym[1:].isdigit():
        return keysym
    return keysym.lower()


class DarkEntryDialog(tk.Toplevel):
    """A beautiful, premium modal dialog box for text entry styled to match KeyLoop."""
    def __init__(self, parent, title, prompt):
        super().__init__(parent, bg=COLOR_BG)
        self.title(title)
        self.geometry("340x160")
        self.resizable(False, False)
        self.configure(bg=COLOR_BG)
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        
        # Center in parent window
        x = parent.winfo_x() + (parent.winfo_width() / 2) - 170
        y = parent.winfo_y() + (parent.winfo_height() / 2) - 80
        self.geometry(f"+{int(x)}+{int(y)}")
        
        # Content
        lbl = tk.Label(self, text=prompt, fg=COLOR_TEXT_MAIN, bg=COLOR_BG, font=("Segoe UI", 10, "bold"))
        lbl.pack(pady=(18, 6), padx=20, anchor="w")
        
        # Input entry frame (dark border)
        ent_border = tk.Frame(self, bg=COLOR_CARD_BORDER, padx=1, pady=1)
        ent_border.pack(fill="x", padx=20, pady=5)
        
        self.entry = tk.Entry(ent_border, bg=COLOR_INPUT_BG, fg=COLOR_TEXT_MAIN, bd=0, insertbackground="white", font=("Segoe UI", 10), highlightthickness=0)
        self.entry.pack(fill="both", expand=True, padx=8, pady=6)
        self.entry.focus_set()
        
        # Buttons
        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(fill="x", side="bottom", pady=15, padx=20)
        
        cancel_btn = tk.Label(btn_frame, text="Cancel", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, padx=14, pady=6, font=("Segoe UI", 9, "bold"), cursor="hand2")
        cancel_btn.pack(side="left")
        
        ok_btn = tk.Label(btn_frame, text="Create", fg=COLOR_TEXT_MAIN, bg=COLOR_ACCENT, padx=16, pady=6, font=("Segoe UI", 9, "bold"), cursor="hand2")
        ok_btn.pack(side="right")
        
        def on_ok(e=None):
            self.result = self.entry.get().strip()
            self.destroy()
            
        def on_cancel(e=None):
            self.destroy()
            
        ok_btn.bind("<Button-1>", on_ok)
        cancel_btn.bind("<Button-1>", on_cancel)
        self.entry.bind("<Return>", on_ok)
        self.entry.bind("<Escape>", on_cancel)
        
        self.wait_window(self)


class DarkConfirmDialog(tk.Toplevel):
    """A premium styled dark confirmation dialog box."""
    def __init__(self, parent, title, prompt):
        super().__init__(parent, bg=COLOR_BG)
        self.title(title)
        self.geometry("340x140")
        self.resizable(False, False)
        self.configure(bg=COLOR_BG)
        self.transient(parent)
        self.grab_set()
        
        self.result = False
        
        # Center in parent window
        x = parent.winfo_x() + (parent.winfo_width() / 2) - 170
        y = parent.winfo_y() + (parent.winfo_height() / 2) - 70
        self.geometry(f"+{int(x)}+{int(y)}")
        
        lbl = tk.Label(self, text=prompt, fg=COLOR_TEXT_MAIN, bg=COLOR_BG, font=("Segoe UI", 10), wraplength=300, justify="left")
        lbl.pack(pady=20, padx=20, anchor="w")
        
        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(fill="x", side="bottom", pady=15, padx=20)
        
        no_btn = tk.Label(btn_frame, text="No", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, padx=14, pady=6, font=("Segoe UI", 9, "bold"), cursor="hand2")
        no_btn.pack(side="left")
        
        yes_btn = tk.Label(btn_frame, text="Yes, Delete", fg=COLOR_TEXT_MAIN, bg=COLOR_RED, padx=16, pady=6, font=("Segoe UI", 9, "bold"), cursor="hand2")
        yes_btn.pack(side="right")
        
        def on_yes(e=None):
            self.result = True
            self.destroy()
            
        def on_no(e=None):
            self.destroy()
            
        yes_btn.bind("<Button-1>", on_yes)
        no_btn.bind("<Button-1>", on_no)
        
        self.wait_window(self)


class CustomSwitch(tk.Canvas):
    """A beautiful custom toggle switch drawn on a Canvas."""
    def __init__(self, parent, width=46, height=22, command=None, initial_state=False, **kwargs):
        super().__init__(parent, width=width, height=height, bg=COLOR_CARD, highlightthickness=0, cursor="hand2", **kwargs)
        self.width = width
        self.height = height
        self.command = command
        self.is_on = initial_state
        self.enabled = True
        
        self.bind("<Button-1>", self._toggle)
        self.draw()

    def set_state(self, state):
        """Set toggle state programmatically without triggering command."""
        self.is_on = bool(state)
        self.draw()

    def set_enabled(self, enabled):
        """Enable or disable the switch."""
        self.enabled = bool(enabled)
        self.configure(cursor="hand2" if self.enabled else "arrow")
        self.draw()

    def _toggle(self, event):
        if not self.enabled:
            return
        self.is_on = not self.is_on
        self.draw()
        if self.command:
            self.command(self.is_on)

    def draw(self):
        self.delete("all")
        r = self.height / 2
        
        # Background pill shape
        if not self.enabled:
            bg_color = "#2d3748"  # Slate grey when disabled
        else:
            bg_color = COLOR_ACCENT if self.is_on else COLOR_INPUT_BG
            
        self.create_oval(0, 0, self.height, self.height, fill=bg_color, outline="")
        self.create_oval(self.width - self.height, 0, self.width, self.height, fill=bg_color, outline="")
        self.create_rectangle(r, 0, self.width - r, self.height, fill=bg_color, outline="")
        
        # Draw the slider knob
        padding = 2
        knob_size = self.height - (padding * 2)
        if self.is_on:
            x_start = self.width - self.height + padding
        else:
            x_start = padding
            
        knob_color = "#a0aec0" if not self.enabled else "#ffffff"
        self.create_oval(x_start, padding, x_start + knob_size, padding + knob_size, fill=knob_color, outline="")


class CustomHotkeyButton(tk.Canvas):
    """A canvas-drawn button displaying a single key or a combination of keys."""
    def __init__(self, parent, initial_val="None", on_capture_callback=None, multi_key=False, **kwargs):
        super().__init__(parent, width=90, height=32, bg=COLOR_CARD, highlightthickness=0, cursor="hand2", **kwargs)
        self.value = initial_val
        self.on_capture = on_capture_callback
        self.multi_key = multi_key
        self.is_capturing = False
        self.temp_keys = []
        self.enabled = True
        
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", self._hover_enter)
        self.bind("<Leave>", self._hover_leave)
        
        self.draw()

    def set_value(self, value):
        self.value = value
        self.is_capturing = False
        self.draw()

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        self.configure(cursor="hand2" if self.enabled else "arrow")
        self.draw()

    def _hover_enter(self, event):
        if self.enabled and not self.is_capturing:
            self.draw(hover=True)

    def _hover_leave(self, event):
        if self.enabled and not self.is_capturing:
            self.draw(hover=False)

    def _click(self, event):
        if not self.enabled:
            return
            
        if not self.is_capturing:
            # Start capturing
            self.is_capturing = True
            self.temp_keys = []
            self.held_keys = set()
            self.draw()
            self.focus_set()
            
            # Bind events globally to capture all keys
            self.bind_all("<KeyPress>", self._key_pressed)
            if self.multi_key:
                self.bind_all("<KeyRelease>", self._key_released)
            self.bind("<FocusOut>", lambda e: self._finalize_capture(cancelled=True))
        else:
            # Clicked again - finalize and stop capturing
            self._finalize_capture()

    def _key_pressed(self, event):
        key = translate_tkinter_key(event)
        if not key:
            return
            
        if self.multi_key:
            self.held_keys.add(key)
            if key not in self.temp_keys:
                self.temp_keys.append(key)
            self.draw()
        else:
            # Single key mode - immediately finalize on first press
            self.temp_keys = [key]
            self._finalize_capture()

    def _key_released(self, event):
        key = translate_tkinter_key(event)
        if not key:
            return
            
        if key in self.held_keys:
            self.held_keys.discard(key)
        
        # If all keys are released, and we have captured at least one key, finalize!
        if not self.held_keys and self.temp_keys:
            self._finalize_capture()

    def _finalize_capture(self, cancelled=False):
        self.unbind_all("<KeyPress>")
        if self.multi_key:
            self.unbind_all("<KeyRelease>")
        self.unbind("<FocusOut>")
        self.is_capturing = False
        
        if not cancelled and self.temp_keys:
            if self.multi_key:
                self.value = self.temp_keys
            else:
                self.value = self.temp_keys[0]
                
        self.draw()
        if self.on_capture:
            self.on_capture(self.value)

    def draw(self, hover=False):
        self.delete("all")
        w, h = 90, 32
        
        # Determine styling based on state
        if not self.enabled:
            bg_color = COLOR_CARD
            border_color = COLOR_CARD_BORDER
            text_color = COLOR_TEXT_MUTED
            
            if isinstance(self.value, list):
                display_text = " + ".join([k.upper() for k in self.value])
            else:
                display_text = str(self.value).upper()
                
            if len(display_text) > 11:
                display_text = display_text[:9] + ".."
            dash_pattern = None
        elif self.is_capturing:
            bg_color = COLOR_INPUT_BG
            border_color = COLOR_ACCENT
            text_color = COLOR_ACCENT
            if self.multi_key:
                if self.temp_keys:
                    display_text = " + ".join([k.upper() for k in self.temp_keys])
                    if len(display_text) > 11:
                        display_text = display_text[:9] + ".."
                else:
                    display_text = "Press keys..."
            else:
                display_text = "Press key..."
            dash_pattern = (4, 4)
        else:
            bg_color = COLOR_INPUT_BG if hover else COLOR_CARD
            border_color = COLOR_ACCENT if hover else COLOR_CARD_BORDER
            text_color = COLOR_TEXT_MAIN
            
            if isinstance(self.value, list):
                display_text = " + ".join([k.upper() for k in self.value])
            else:
                display_text = str(self.value).upper()
                
            if len(display_text) > 11:
                display_text = display_text[:9] + ".."
            dash_pattern = None

        # Draw rounded card container using rectangles and circles
        r = 6
        self.create_oval(0, 0, r*2, r*2, fill=bg_color, outline="")
        self.create_oval(w - r*2, 0, w, r*2, fill=bg_color, outline="")
        self.create_oval(0, h - r*2, r*2, h, fill=bg_color, outline="")
        self.create_oval(w - r*2, h - r*2, w, h, fill=bg_color, outline="")
        
        self.create_rectangle(r, 0, w - r, h, fill=bg_color, outline="")
        self.create_rectangle(0, r, w, h - r, fill=bg_color, outline="")
        
        # Draw border outline (rounded)
        coords = [
            (r, 0), (w - r, 0), (w, r), (w, h - r), 
            (w - r, h), (r, h), (0, h - r), (0, r)
        ]
        self.create_polygon(coords, fill="", outline=border_color, width=1.5, dash=dash_pattern)
        
        # Centered text
        self.create_text(w/2, h/2, text=display_text, fill=text_color, font=("Consolas", 10, "bold"))


class CustomActionButton(tk.Canvas):
    """Large interactive Start/Stop engine buttons matching design mockups."""
    def __init__(self, parent, title, subtitle, icon, icon_color, hover_color, command=None, **kwargs):
        super().__init__(parent, width=195, height=140, bg=COLOR_BG, highlightthickness=0, cursor="hand2", **kwargs)
        self.title = title
        self.subtitle = subtitle
        self.icon = icon
        self.icon_color = icon_color
        self.base_color = COLOR_CARD
        self.hover_color = hover_color
        self.command = command
        
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", self._hover_enter)
        self.bind("<Leave>", self._hover_leave)
        
        self.draw(hover=False)

    def _hover_enter(self, event):
        self.draw(hover=True)

    def _hover_leave(self, event):
        self.draw(hover=False)

    def _click(self, event):
        if self.command:
            self.command()

    def draw(self, hover=False):
        self.delete("all")
        w, h = 195, 140
        bg_color = self.hover_color if hover else self.base_color
        border_color = COLOR_ACCENT if hover else COLOR_CARD_BORDER
        
        r = 10
        # Draw card background
        self.create_oval(0, 0, r*2, r*2, fill=bg_color, outline="")
        self.create_oval(w - r*2, 0, w, r*2, fill=bg_color, outline="")
        self.create_oval(0, h - r*2, r*2, h, fill=bg_color, outline="")
        self.create_oval(w - r*2, h - r*2, w, h, fill=bg_color, outline="")
        self.create_rectangle(r, 0, w - r, h, fill=bg_color, outline="")
        self.create_rectangle(0, r, w, h - r, fill=bg_color, outline="")
        
        # Border
        coords = [
            (r, 0), (w - r, 0), (w, r), (w, h - r), 
            (w - r, h), (r, h), (0, h - r), (0, r)
        ]
        self.create_polygon(coords, fill="", outline=border_color, width=1.5)
        
        # Draw Large Icon (unicode) in center
        icon_size = 28
        self.create_text(w/2, 45, text=self.icon, fill=self.icon_color, font=("Segoe UI", icon_size))
        
        # Title text
        self.create_text(w/2, 90, text=self.title, fill=COLOR_TEXT_MAIN, font=("Segoe UI", 12, "bold"))
        
        # Subtitle text
        self.create_text(w/2, 115, text=self.subtitle, fill=COLOR_TEXT_MUTED, font=("Segoe UI", 9))


class PerformanceGraph(tk.Canvas):
    """Animated canvas that plots real-time wave graph mimicking CPS activity."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLOR_BG, highlightthickness=0, **kwargs)
        self.points = [40] * 30  # Initial vertical positions
        self.is_animating = False
        self.after_id = None
        self.draw_graph()

    def start_animation(self):
        if not self.is_animating:
            self.is_animating = True
            self.animate()

    def stop_animation(self):
        self.is_animating = False
        if self.after_id:
            try:
                self.after_cancel(self.after_id)
            except Exception:
                pass
            self.after_id = None
        # Reset and smooth flatline
        self.points = [40] * 30
        self.draw_graph()

    def add_data_point(self, value):
        """Add value to scroll graph (higher CPS = larger wave peaks)."""
        target_y = 40 - (value * 2)
        target_y = max(10, min(70, target_y))
        
        self.points.pop(0)
        self.points.append(target_y)
        self.draw_graph()

    def animate(self):
        """Continuous wave motion simulation while engine is active."""
        if not self.is_animating:
            return
            
        last_val = self.points[-1]
        noise = random.uniform(-4, 4)
        new_val = max(10, min(70, last_val + noise))
        new_val = new_val * 0.9 + 40 * 0.1
        
        self.points.pop(0)
        self.points.append(new_val)
        self.draw_graph()
        
        self.after_id = self.after(100, self.animate)

    def draw_graph(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        
        if w < 10:
            w = 210  # Fallback width
        if h < 10:
            h = 80   # Fallback height
            
        num_points = len(self.points)
        x_step = w / (num_points - 1)
        
        coords = []
        for i, y in enumerate(self.points):
            x = i * x_step
            coords.extend([x, y])
            
        # Draw placeholder text when idle
        if not self.is_animating:
            self.create_text(w/2, h/2, text="Real-time latency graph", fill=COLOR_TEXT_MUTED, font=("Segoe UI", 9))
            
        # Draw background grid lines (subtle)
        self.create_line(0, h/2, w, h/2, fill="#182235", width=1, dash=(2, 4))
        self.create_line(0, h/4, w, h/4, fill="#182235", width=1, dash=(2, 4))
        self.create_line(0, 3*h/4, w, 3*h/4, fill="#182235", width=1, dash=(2, 4))
        
        # Draw the smooth bezier line
        if len(coords) >= 4:
            self.create_line(coords, fill=COLOR_ACCENT, width=2.5, smooth=True)


class KeyLoopGUI:
    def __init__(self, root, config_manager, engine):
        self.root = root
        self.config = config_manager
        self.engine = engine
        
        # Apply title and base config
        self.root.title("KeyLoop v1.0.4")
        self.root.geometry("1000x640")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_BG)
        
        # Main Layout containers
        self.left_sidebar = None
        self.main_container = None
        self.status_pill = None
        self.status_text_label = None
        
        # Active page tracker
        self.active_page = "macros"
        
        # UI controls refs
        self.profile_combo = None
        self.macro_key_btn = None
        self.start_key_btn = None
        self.stop_key_btn = None
        self.delay_slider = None
        self.delay_val_lbl = None
        self.repeat_switch = None
        self.count_entry = None
        self.save_prof_btn = None
        self.add_prof_btn = None
        self.del_prof_btn = None
        self.ui_locked = False
        
        # Statistics Widget refs
        self.cps_val_lbl = None
        self.total_val_lbl = None
        self.perf_graph = None
        
        # Activity Log refs
        self.log_container = None
        self.log_canvas = None
        self.log_scrollbar = None
        self.log_frame = None
        self.log_entries = []
        
        # Page Frames dict
        self.pages = {}
        
        # Build UI
        self.build_layout()
        
        # Hook callback engine events
        self.engine.status_callback = self.engine_callback
        
        # Add initial log entries
        self.add_log("Engine Updated", "Successfully patched to V1.0.4", "info")
        self.add_log("Macro Initialized", f"Welcome to KeyLoop. Hotkeys: Start [{self.config.get_active_settings()['start_hotkey']}], Stop [{self.config.get_active_settings()['stop_hotkey']}]", "info")

    def build_layout(self):
        """Setup sidebar layout and active workspace grid."""
        # Main structure grid
        self.root.columnconfigure(0, weight=0) # Sidebar
        self.root.columnconfigure(1, weight=1) # Content Area
        self.root.rowconfigure(0, weight=1)
        
        # Sidebar Frame
        self.left_sidebar = tk.Frame(self.root, bg=COLOR_SIDEBAR, width=220)
        self.left_sidebar.grid(row=0, column=0, sticky="nsew")
        self.left_sidebar.grid_propagate(False)
        self.build_sidebar()
        
        # Content Container (Header + Main Body)
        self.main_container = tk.Frame(self.root, bg=COLOR_BG)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.columnconfigure(0, weight=1)
        self.main_container.rowconfigure(0, weight=0) # Header
        self.main_container.rowconfigure(1, weight=1) # Panel Area
        
        # Build Top Header
        self.build_header()
        
        # Build Page Frames
        self.build_pages()
        self.show_page("macros")

    def build_sidebar(self):
        """Construct side navigation links and application logo."""
        logo_frame = tk.Frame(self.left_sidebar, bg=COLOR_SIDEBAR, pady=25)
        logo_frame.pack(fill="x", padx=20)
        
        logo_lbl = tk.Label(logo_frame, text="KEYLOOP", fg=COLOR_TEXT_MAIN, bg=COLOR_SIDEBAR, font=("Segoe UI", 20, "bold"))
        logo_lbl.pack(anchor="w")
        
        ver_lbl = tk.Label(logo_frame, text="V1.0.4", fg=COLOR_TEXT_MUTED, bg=COLOR_SIDEBAR, font=("Segoe UI", 9))
        ver_lbl.pack(anchor="w")
        
        tk.Frame(self.left_sidebar, bg=COLOR_SIDEBAR, height=20).pack(fill="x")
        
        self.menu_buttons = {}
        items = [
            ("Macros", "macros", "🎛"),
            ("History", "history", "⏳"),
            ("Settings", "settings", "⚙"),
            ("About", "about", "ℹ")
        ]
        
        for text, page_id, icon in items:
            btn = self.create_sidebar_btn(self.left_sidebar, text, page_id, icon)
            btn.pack(fill="x", padx=12, pady=4)
            self.menu_buttons[page_id] = btn
            
        spacer = tk.Frame(self.left_sidebar, bg=COLOR_SIDEBAR)
        spacer.pack(fill="both", expand=True)
        
        exit_frame = tk.Frame(self.left_sidebar, bg=COLOR_SIDEBAR, pady=15)
        exit_frame.pack(fill="x", side="bottom")
        
        docs_btn = self.create_sidebar_btn(exit_frame, "Docs", "docs", "📖")
        docs_btn.pack(fill="x", padx=12, pady=2)
        
        exit_btn = self.create_sidebar_btn(exit_frame, "Exit Application", "exit", "🚪")
        exit_btn.pack(fill="x", padx=12, pady=2)

    def create_sidebar_btn(self, parent, text, page_id, icon):
        """Generate styled sidebar buttons with active state highlighting."""
        btn_frame = tk.Frame(parent, bg=COLOR_SIDEBAR, height=40, cursor="hand2")
        btn_frame.pack_propagate(False)
        
        ind = tk.Frame(btn_frame, bg=COLOR_SIDEBAR, width=3)
        ind.pack(side="left", fill="y")
        
        lbl = tk.Label(btn_frame, text=f"   {icon}   {text}", fg=COLOR_TEXT_MUTED, bg=COLOR_SIDEBAR, font=("Segoe UI", 10, "bold"), anchor="w")
        lbl.pack(side="left", fill="both", expand=True)
        
        def on_enter(e):
            if self.active_page != page_id:
                btn_frame.configure(bg="#151b29")
                lbl.configure(bg="#151b29", fg=COLOR_TEXT_MAIN)
                
        def on_leave(e):
            if self.active_page != page_id:
                btn_frame.configure(bg=COLOR_SIDEBAR)
                lbl.configure(bg=COLOR_SIDEBAR, fg=COLOR_TEXT_MUTED)
                
        def on_click(e):
            if self.ui_locked:
                if page_id == "exit":
                    self.quit_application()
                else:
                    self.add_log("Navigation Blocked", "Please stop the macro engine before switching pages.", "error")
                return
                
            if page_id == "exit":
                self.quit_application()
            elif page_id == "docs":
                self.show_docs_message()
            else:
                self.show_page(page_id)
                
        btn_frame.bind("<Enter>", on_enter)
        btn_frame.bind("<Leave>", on_leave)
        btn_frame.bind("<Button-1>", on_click)
        lbl.bind("<Enter>", on_enter)
        lbl.bind("<Leave>", on_leave)
        lbl.bind("<Button-1>", on_click)
        
        btn_frame.indicator = ind
        btn_frame.label = lbl
        return btn_frame

    def highlight_sidebar_menu(self):
        """Color active sidebar button and gray out non-active ones."""
        for page_id, btn in self.menu_buttons.items():
            if page_id == self.active_page:
                btn.configure(bg="#1b2336")
                btn.label.configure(bg="#1b2336", fg=COLOR_TEXT_MAIN)
                btn.indicator.configure(bg=COLOR_ACCENT)
            else:
                btn.configure(bg=COLOR_SIDEBAR)
                btn.label.configure(bg=COLOR_SIDEBAR, fg=COLOR_TEXT_MUTED)
                btn.indicator.configure(bg=COLOR_SIDEBAR)

    def show_page(self, page_id):
        self.active_page = page_id
        self.highlight_sidebar_menu()
        
        for pid, frame in self.pages.items():
            if pid == page_id:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_forget()

    def build_header(self):
        """Create header bar containing status badges, updates button."""
        header_frame = tk.Frame(self.main_container, bg=COLOR_BG, height=60)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        header_frame.columnconfigure(0, weight=0) 
        header_frame.columnconfigure(1, weight=1) 
        header_frame.columnconfigure(2, weight=0) 
        
        # Status Badge & Title
        status_sub_frame = tk.Frame(header_frame, bg=COLOR_BG)
        status_sub_frame.grid(row=0, column=0, sticky="w")
        
        title_lbl = tk.Label(status_sub_frame, text="KEYLOOP  ", fg=COLOR_TEXT_MAIN, bg=COLOR_BG, font=("Segoe UI", 16, "bold"))
        title_lbl.pack(side="left")
        
        self.status_pill = tk.Frame(status_sub_frame, bg="#132420", padx=12, pady=4, cursor="hand2")
        self.status_pill.pack(side="left", padx=10)
        
        self.status_dot = tk.Canvas(self.status_pill, width=8, height=8, bg="#132420", highlightthickness=0)
        self.status_dot.pack(side="left", padx=(0, 6))
        self.status_dot.create_oval(0, 0, 8, 8, fill=COLOR_GREEN, outline="")
        
        self.status_text_label = tk.Label(self.status_pill, text="SYSTEM READY", fg=COLOR_GREEN, bg="#132420", font=("Segoe UI", 9, "bold"))
        self.status_text_label.pack(side="left")
        
        # Search Box
        search_frame = tk.Frame(header_frame, bg="#1b2336", height=32, width=220)
        search_frame.grid(row=0, column=1, padx=(40, 0), sticky="w")
        search_frame.pack_propagate(False)
        
        sf_border = tk.Frame(search_frame, bg=COLOR_CARD_BORDER)
        sf_border.pack(fill="both", expand=True, padx=1, pady=1)
        
        search_ico = tk.Label(sf_border, text=" 🔍 ", fg=COLOR_TEXT_MUTED, bg="#181e2b", font=("Segoe UI", 9))
        search_ico.pack(side="left")
        
        search_entry = tk.Entry(sf_border, bg="#181e2b", fg=COLOR_TEXT_MAIN, bd=0, insertbackground="white", highlightthickness=0)
        search_entry.pack(side="left", fill="both", expand=True)
        search_entry.insert(0, "Search macros...")
        search_entry.bind("<FocusIn>", lambda e: search_entry.delete(0, 'end') if search_entry.get() == "Search macros..." else None)
        search_entry.bind("<FocusOut>", lambda e: search_entry.insert(0, "Search macros...") if not search_entry.get() else None)
        
        # Right Controls
        controls_frame = tk.Frame(header_frame, bg=COLOR_BG)
        controls_frame.grid(row=0, column=2, sticky="e")
        
        bell_lbl = tk.Label(controls_frame, text="🔔", fg=COLOR_TEXT_MUTED, bg=COLOR_BG, font=("Segoe UI", 12), cursor="hand2")
        bell_lbl.pack(side="left", padx=15)
        bell_lbl.bind("<Enter>", lambda e: bell_lbl.configure(fg=COLOR_TEXT_MAIN))
        bell_lbl.bind("<Leave>", lambda e: bell_lbl.configure(fg=COLOR_TEXT_MUTED))
        
        help_lbl = tk.Label(controls_frame, text="❓", fg=COLOR_TEXT_MUTED, bg=COLOR_BG, font=("Segoe UI", 12), cursor="hand2")
        help_lbl.pack(side="left", padx=10)
        help_lbl.bind("<Enter>", lambda e: help_lbl.configure(fg=COLOR_TEXT_MAIN))
        help_lbl.bind("<Leave>", lambda e: help_lbl.configure(fg=COLOR_TEXT_MUTED))
        help_lbl.bind("<Button-1>", lambda e: self.show_page("about"))
        
        updates_btn = tk.Label(controls_frame, text="Check Updates", fg=COLOR_TEXT_MAIN, bg=COLOR_ACCENT, padx=14, pady=6, font=("Segoe UI", 9, "bold"), cursor="hand2")
        updates_btn.pack(side="left", padx=(15, 0))
        
        def on_update_enter(e): updates_btn.configure(bg=COLOR_ACCENT_HOVER)
        def on_update_leave(e): updates_btn.configure(bg=COLOR_ACCENT)
        def on_update_click(e): 
            self.add_log("Update Checked", "Check complete. Running latest version.", "info")
            messagebox.showinfo("Check Updates", "KeyLoop is currently up to date!\nVersion: v1.0.4")
            
        updates_btn.bind("<Enter>", on_update_enter)
        updates_btn.bind("<Leave>", on_update_leave)
        updates_btn.bind("<Button-1>", on_update_click)

    def build_pages(self):
        """Instantiate panels for Macros dashboard, History, Settings, and About."""
        pages_container = tk.Frame(self.main_container, bg=COLOR_BG)
        pages_container.grid(row=1, column=0, sticky="nsew")
        pages_container.columnconfigure(0, weight=1)
        pages_container.rowconfigure(0, weight=1)
        
        # 1. Macros Page
        macros_frame = tk.Frame(pages_container, bg=COLOR_BG)
        self.pages["macros"] = macros_frame
        self.build_macros_page(macros_frame)
        
        # 2. History Page
        history_frame = tk.Frame(pages_container, bg=COLOR_BG)
        self.pages["history"] = history_frame
        self.build_history_page(history_frame)
        
        # 3. Settings Page
        settings_frame = tk.Frame(pages_container, bg=COLOR_BG)
        self.pages["settings"] = settings_frame
        self.build_settings_page(settings_frame)
        
        # 4. About Page
        about_frame = tk.Frame(pages_container, bg=COLOR_BG)
        self.pages["about"] = about_frame
        self.build_about_page(about_frame)

    def build_macros_page(self, parent):
        """Assemble layout grid."""
        parent.columnconfigure(0, weight=3) 
        parent.columnconfigure(1, weight=2) 
        parent.rowconfigure(0, weight=1)
        
        # LEFT AREA
        left_area = tk.Frame(parent, bg=COLOR_BG)
        left_area.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_area.columnconfigure(0, weight=1)
        left_area.rowconfigure(0, weight=0) 
        left_area.rowconfigure(1, weight=0) 
        
        # Card 1: Configuration
        config_card = tk.Frame(left_area, bg=COLOR_CARD, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1)
        config_card.grid(row=0, column=0, sticky="ew", pady=(0, 15), padx=2)
        self.build_config_card(config_card)
        
        # Card 2: Actions
        active_settings = self.config.get_active_settings()
        actions_frame = tk.Frame(left_area, bg=COLOR_BG)
        actions_frame.grid(row=1, column=0, sticky="ew", pady=5)
        actions_frame.columnconfigure(0, weight=1)
        actions_frame.columnconfigure(1, weight=1)
        
        self.start_card = CustomActionButton(
            actions_frame, 
            title="Start Engine", 
            subtitle=f"HOTKEY: {active_settings['start_hotkey'].upper()}", 
            icon="▶", 
            icon_color=COLOR_GREEN, 
            hover_color="#182728",
            command=self.start_macro_engine
        )
        self.start_card.grid(row=0, column=0, sticky="w", padx=(0, 8))
        
        self.stop_card = CustomActionButton(
            actions_frame, 
            title="Stop Engine", 
            subtitle=f"HOTKEY: {active_settings['stop_hotkey'].upper()}", 
            icon="■", 
            icon_color=COLOR_RED, 
            hover_color="#27181c",
            command=self.stop_macro_engine
        )
        self.stop_card.grid(row=0, column=1, sticky="e", padx=(8, 0))
        
        # RIGHT AREA
        right_area = tk.Frame(parent, bg=COLOR_BG)
        right_area.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_area.columnconfigure(0, weight=1)
        right_area.rowconfigure(0, weight=0) 
        right_area.rowconfigure(1, weight=1) 
        
        # Card 3: Live Performance
        perf_card = tk.Frame(right_area, bg=COLOR_CARD, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1)
        perf_card.grid(row=0, column=0, sticky="ew", pady=(0, 15), padx=2)
        self.build_performance_card(perf_card)
        
        # Card 4: Recent Activity
        log_card = tk.Frame(right_area, bg=COLOR_CARD, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1)
        log_card.grid(row=1, column=0, sticky="nsew", pady=5, padx=2)
        self.build_log_card(log_card)

    def build_config_card(self, parent):
        """Construct config options with Saved Macro selection dropdown and manual Save/New/Delete buttons."""
        header_frame = tk.Frame(parent, bg=COLOR_CARD, pady=15)
        header_frame.pack(fill="x", padx=20)
        
        header_frame.columnconfigure(0, weight=1)
        header_frame.columnconfigure(1, weight=0)
        
        left_h = tk.Frame(header_frame, bg=COLOR_CARD)
        left_h.grid(row=0, column=0, sticky="w")
        
        title = tk.Label(left_h, text="Macro Configuration", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 13, "bold"))
        title.pack(anchor="w")
        
        subtitle = tk.Label(left_h, text="Configure your repeating keystroke parameters.", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 9))
        subtitle.pack(anchor="w")
        
        # Saved Macro Selector Frame
        profile_frame = tk.Frame(header_frame, bg=COLOR_CARD)
        profile_frame.grid(row=0, column=1, sticky="e")
        
        tk.Label(profile_frame, text="Saved Macro: ", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 4))
        
        self.profile_combo = ttk.Combobox(profile_frame, state="readonly", width=14, font=("Segoe UI", 9))
        self.profile_combo.pack(side="left", padx=(0, 8))
        self.update_profile_dropdown()
        self.profile_combo.bind("<<ComboboxSelected>>", self.on_profile_selected)
        
        # Save Button (💾 Save)
        self.save_prof_btn = tk.Label(profile_frame, text=" 💾 Save ", fg=COLOR_TEXT_MAIN, bg=COLOR_ACCENT, relief="flat", padx=6, pady=2, font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.save_prof_btn.pack(side="left", padx=2)
        self.save_prof_btn.bind("<Button-1>", lambda e: self.save_current_profile_manually() if not self.ui_locked else None)
        
        # Add Profile Button (➕ New)
        self.add_prof_btn = tk.Label(profile_frame, text=" ➕ New ", fg=COLOR_TEXT_MAIN, bg=COLOR_GREEN, relief="flat", padx=6, pady=2, font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.add_prof_btn.pack(side="left", padx=2)
        self.add_prof_btn.bind("<Button-1>", lambda e: self.create_profile_dialog() if not self.ui_locked else None)
        
        # Delete Profile Button (🗑 Delete)
        self.del_prof_btn = tk.Label(profile_frame, text=" 🗑 Delete ", fg=COLOR_TEXT_MAIN, bg=COLOR_RED, relief="flat", padx=6, pady=2, font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.del_prof_btn.pack(side="left", padx=2)
        self.del_prof_btn.bind("<Button-1>", lambda e: self.delete_profile_confirm() if not self.ui_locked else None)
        
        # Bind hovers for premium feel
        def on_btn_enter(lbl, color):
            if not self.ui_locked:
                lbl.configure(bg=color)
        def on_btn_leave(lbl, color):
            if not self.ui_locked:
                lbl.configure(bg=color)
            
        self.save_prof_btn.bind("<Enter>", lambda e: on_btn_enter(self.save_prof_btn, COLOR_ACCENT_HOVER))
        self.save_prof_btn.bind("<Leave>", lambda e: on_btn_leave(self.save_prof_btn, COLOR_ACCENT))
        
        self.add_prof_btn.bind("<Enter>", lambda e: on_btn_enter(self.add_prof_btn, COLOR_GREEN_HOVER))
        self.add_prof_btn.bind("<Leave>", lambda e: on_btn_leave(self.add_prof_btn, COLOR_GREEN))
        
        self.del_prof_btn.bind("<Enter>", lambda e: on_btn_enter(self.del_prof_btn, COLOR_RED_HOVER))
        self.del_prof_btn.bind("<Leave>", lambda e: on_btn_leave(self.del_prof_btn, COLOR_RED))
        
        # Columns Frame
        cols_frame = tk.Frame(parent, bg=COLOR_CARD)
        cols_frame.pack(fill="x", padx=20, pady=5)
        cols_frame.columnconfigure(0, weight=1) 
        cols_frame.columnconfigure(1, weight=1) 
        
        active_settings = self.config.get_active_settings()
        
        # 1. Global Triggers
        triggers_frame = tk.Frame(cols_frame, bg=COLOR_CARD)
        triggers_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        tk.Label(triggers_frame, text="GLOBAL TRIGGERS", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 8))
        
        # Start Hotkey Box
        start_hk_frame = tk.Frame(triggers_frame, bg=COLOR_CARD, pady=4)
        start_hk_frame.pack(fill="x", pady=4)
        shf_border = tk.Frame(start_hk_frame, bg=COLOR_CARD_BORDER, padx=8, pady=4)
        shf_border.pack(fill="x")
        shf_border.configure(bg=COLOR_INPUT_BG)
        
        tk.Label(shf_border, text="Start Hotkey", fg=COLOR_TEXT_MAIN, bg=COLOR_INPUT_BG, font=("Segoe UI", 9)).pack(side="left")
        
        self.start_key_btn = CustomHotkeyButton(shf_border, initial_val=active_settings["start_hotkey"], on_capture_callback=lambda val: self.save_hotkey("start_hotkey", val))
        self.start_key_btn.pack(side="right")
        
        # Stop Hotkey Box
        stop_hk_frame = tk.Frame(triggers_frame, bg=COLOR_CARD, pady=4)
        stop_hk_frame.pack(fill="x", pady=4)
        sthf_border = tk.Frame(stop_hk_frame, bg=COLOR_CARD_BORDER, padx=8, pady=4)
        sthf_border.pack(fill="x")
        sthf_border.configure(bg=COLOR_INPUT_BG)
        
        tk.Label(sthf_border, text="Stop Hotkey", fg=COLOR_TEXT_MAIN, bg=COLOR_INPUT_BG, font=("Segoe UI", 9)).pack(side="left")
        
        self.stop_key_btn = CustomHotkeyButton(sthf_border, initial_val=active_settings["stop_hotkey"], on_capture_callback=lambda val: self.save_hotkey("stop_hotkey", val))
        self.stop_key_btn.pack(side="right")
        
        # 2. Behavior
        behavior_frame = tk.Frame(cols_frame, bg=COLOR_CARD)
        behavior_frame.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
        
        tk.Label(behavior_frame, text="BEHAVIOR", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 8))
        
        # Key to Repeat Row
        rep_key_frame = tk.Frame(behavior_frame, bg=COLOR_CARD, pady=2)
        rep_key_frame.pack(fill="x")
        
        tk.Label(rep_key_frame, text="Key(s) to Repeat", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 9)).pack(side="left")
        
        # Input Box supporting combinations
        self.macro_key_btn = CustomHotkeyButton(rep_key_frame, initial_val=active_settings["macro_keys"], on_capture_callback=lambda val: self.save_macro_key(val), multi_key=True)
        self.macro_key_btn.pack(side="right")
        
        # Delay Slider Row
        delay_frame = tk.Frame(behavior_frame, bg=COLOR_CARD, pady=6)
        delay_frame.pack(fill="x", pady=(8, 0))
        
        delay_labels = tk.Frame(delay_frame, bg=COLOR_CARD)
        delay_labels.pack(fill="x")
        
        tk.Label(delay_labels, text="Delay (ms)", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 9)).pack(side="left")
        self.delay_val_lbl = tk.Label(delay_labels, text=f"{active_settings['delay_ms']}ms", fg=COLOR_ACCENT, bg=COLOR_CARD, font=("Segoe UI", 9, "bold"))
        self.delay_val_lbl.pack(side="right")
        
        style = ttk.Style()
        style.theme_use('default')
        style.configure("KeyLoop.Horizontal.TScale", background=COLOR_CARD, troughcolor=COLOR_INPUT_BG, borderwidth=0, sliderwidth=12)
        style.map("KeyLoop.Horizontal.TScale", background=[('active', COLOR_ACCENT)])
        
        self.delay_slider = ttk.Scale(
            delay_frame, 
            from_=1, 
            to=2000, 
            orient="horizontal", 
            value=active_settings["delay_ms"], 
            command=self.on_delay_slide,
            style="KeyLoop.Horizontal.TScale"
        )
        self.delay_slider.pack(fill="x", pady=(4, 0))
        
        # Repeat Infinitely controls
        bottom_frame = tk.Frame(parent, bg=COLOR_CARD, pady=15)
        bottom_frame.pack(fill="x", padx=20)
        
        switch_container = tk.Frame(bottom_frame, bg=COLOR_CARD)
        switch_container.pack(side="left")
        
        self.repeat_switch = CustomSwitch(
            switch_container, 
            initial_state=active_settings["repeat_infinitely"], 
            command=self.on_repeat_switch_toggle
        )
        self.repeat_switch.pack(side="left", padx=(0, 10))
        
        tk.Label(switch_container, text="Repeat infinitely", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 9)).pack(side="left")
        
        # Repeat Limit count
        count_container = tk.Frame(bottom_frame, bg=COLOR_CARD)
        count_container.pack(side="right")
        
        tk.Label(count_container, text="Repeat Count:  ", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 9)).pack(side="left")
        
        vcmd = (self.root.register(self.validate_number), '%P')
        self.count_entry = tk.Entry(
            count_container, 
            width=6, 
            bg=COLOR_INPUT_BG, 
            fg=COLOR_TEXT_MAIN, 
            bd=1, 
            relief="solid", 
            highlightthickness=0, 
            insertbackground="white", 
            font=("Segoe UI", 9),
            justify="center",
            validate="key",
            validatecommand=vcmd
        )
        self.count_entry.pack(side="left")
        self.count_entry.insert(0, str(active_settings["repeat_count"]))
        
        self.update_count_entry_state(active_settings["repeat_infinitely"])
        
        self.count_entry.bind("<FocusOut>", lambda e: self.save_repeat_count())
        self.count_entry.bind("<Return>", lambda e: self.save_repeat_count())

    def build_performance_card(self, parent):
        """Construct the Live Performance KPI layout and dynamic graph."""
        header_frame = tk.Frame(parent, bg=COLOR_CARD, pady=10)
        header_frame.pack(fill="x", padx=15)
        
        tk.Label(header_frame, text="LIVE PERFORMANCE", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        
        # KPI boxes
        kpi_frame = tk.Frame(parent, bg=COLOR_CARD, pady=2)
        kpi_frame.pack(fill="x", padx=15)
        kpi_frame.columnconfigure(0, weight=1)
        kpi_frame.columnconfigure(1, weight=1)
        
        # CPS Box
        cps_border = tk.Frame(kpi_frame, bg=COLOR_CARD_BORDER, padx=1, pady=1)
        cps_border.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        cps_bg = tk.Frame(cps_border, bg=COLOR_INPUT_BG, padx=12, pady=8)
        cps_bg.pack(fill="both", expand=True)
        
        tk.Label(cps_bg, text="CPS", fg=COLOR_TEXT_MUTED, bg=COLOR_INPUT_BG, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.cps_val_lbl = tk.Label(cps_bg, text="0.0", fg=COLOR_TEXT_MAIN, bg=COLOR_INPUT_BG, font=("Segoe UI", 18, "bold"))
        self.cps_val_lbl.pack(anchor="w", pady=(2, 0))
        
        # Total Box
        total_border = tk.Frame(kpi_frame, bg=COLOR_CARD_BORDER, padx=1, pady=1)
        total_border.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        total_bg = tk.Frame(total_border, bg=COLOR_INPUT_BG, padx=12, pady=8)
        total_bg.pack(fill="both", expand=True)
        
        tk.Label(total_bg, text="Total", fg=COLOR_TEXT_MUTED, bg=COLOR_INPUT_BG, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.total_val_lbl = tk.Label(total_bg, text="0", fg=COLOR_TEXT_MAIN, bg=COLOR_INPUT_BG, font=("Segoe UI", 18, "bold"))
        self.total_val_lbl.pack(anchor="w", pady=(2, 0))
        
        # Graph
        graph_border = tk.Frame(parent, bg=COLOR_CARD_BORDER, padx=1, pady=1)
        graph_border.pack(fill="x", padx=15, pady=(15, 12))
        
        self.perf_graph = PerformanceGraph(graph_border, height=80)
        self.perf_graph.pack(fill="both", expand=True)

    def build_log_card(self, parent):
        """Construct the scrolling Recent Activity list panel."""
        header_frame = tk.Frame(parent, bg=COLOR_CARD, pady=12)
        header_frame.pack(fill="x", padx=15)
        
        tk.Label(header_frame, text="Recent Activity", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 11, "bold")).pack(side="left")
        
        clear_lbl = tk.Label(header_frame, text="Clear Log", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 9), cursor="hand2")
        clear_lbl.pack(side="right")
        clear_lbl.bind("<Enter>", lambda e: clear_lbl.configure(fg=COLOR_TEXT_MAIN))
        clear_lbl.bind("<Leave>", lambda e: clear_lbl.configure(fg=COLOR_TEXT_MUTED))
        clear_lbl.bind("<Button-1>", lambda e: self.clear_logs())
        
        log_border = tk.Frame(parent, bg=COLOR_CARD_BORDER, padx=1, pady=1)
        log_border.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.log_canvas = tk.Canvas(log_border, bg=COLOR_INPUT_BG, highlightthickness=0, bd=0)
        self.log_scrollbar = ttk.Scrollbar(log_border, orient="vertical", command=self.log_canvas.yview)
        
        self.log_frame = tk.Frame(self.log_canvas, bg=COLOR_INPUT_BG)
        self.log_frame.bind(
            "<Configure>", 
            lambda e: self.log_canvas.configure(scrollregion=self.log_canvas.bbox("all"))
        )
        
        self.log_window = self.log_canvas.create_window((0, 0), window=self.log_frame, anchor="nw")
        self.log_canvas.configure(yscrollcommand=self.log_scrollbar.set)
        
        self.log_canvas.pack(side="left", fill="both", expand=True)
        self.log_scrollbar.pack(side="right", fill="y")
        
        self.log_canvas.bind("<Configure>", self._on_log_canvas_configure)
        self.log_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_log_canvas_configure(self, event):
        self.log_canvas.itemconfig(self.log_window, width=event.width)

    def _on_mousewheel(self, event):
        if self.active_page == "macros":
            self.log_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def build_history_page(self, parent):
        """Construct the macro execution history statistics view."""
        header_frame = tk.Frame(parent, bg=COLOR_BG, pady=15)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Macro Execution History", fg=COLOR_TEXT_MAIN, bg=COLOR_BG, font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(header_frame, text="View logs and historical performance trends of your macros.", fg=COLOR_TEXT_MUTED, bg=COLOR_BG, font=("Segoe UI", 10)).pack(anchor="w")
        
        container = tk.Frame(parent, bg=COLOR_CARD, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1, padx=25, pady=25)
        container.pack(fill="both", expand=True, pady=10)
        
        tk.Label(container, text="📊 Session Report Summaries", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 15))
        
        table_frame = tk.Frame(container, bg=COLOR_CARD)
        table_frame.pack(fill="both", expand=True)
        table_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        headers = ["Session Timestamp", "Macro Keys Triggered", "Average CPS Peak", "Total Simulation count"]
        for col, val in enumerate(headers):
            lbl = tk.Label(table_frame, text=val, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 9, "bold"), anchor="w")
            lbl.grid(row=0, column=col, sticky="ew", pady=(0, 10))
            
        demo_rows = [
            ("2026-06-18 21:44:20", "Space", "20.1 CPS", "4,120 presses"),
            ("2026-06-18 19:12:00", "F (Key)", "40.5 CPS", "8,202 presses"),
            ("2026-06-18 15:30:11", "Mouse Left", "12.0 CPS", "80 presses")
        ]
        for row_idx, data in enumerate(demo_rows):
            for col_idx, val in enumerate(data):
                lbl = tk.Label(table_frame, text=val, fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 9), anchor="w")
                lbl.grid(row=row_idx+1, column=col_idx, sticky="ew", pady=6)
                
        bottom_note = tk.Label(container, text="* Historical logs are stored locally inside the project environment structure.", fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 8, "italic"))
        bottom_note.pack(anchor="w", pady=(20, 0))

    def build_settings_page(self, parent):
        """Construct page for additional utility configurations."""
        header_frame = tk.Frame(parent, bg=COLOR_BG, pady=15)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Application Settings", fg=COLOR_TEXT_MAIN, bg=COLOR_BG, font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(header_frame, text="Configure global preferences, system integration, and advanced properties.", fg=COLOR_TEXT_MUTED, bg=COLOR_BG, font=("Segoe UI", 10)).pack(anchor="w")
        
        container = tk.Frame(parent, bg=COLOR_CARD, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1, padx=25, pady=25)
        container.pack(fill="both", expand=True, pady=10)
        
        tk.Label(container, text="⚙ Hardware & Safety Preferences", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 15))
        
        def create_option_row(parent, title, desc, command, initial_val=True):
            row = tk.Frame(parent, bg=COLOR_CARD, pady=12)
            row.pack(fill="x")
            
            text_f = tk.Frame(row, bg=COLOR_CARD)
            text_f.pack(side="left")
            tk.Label(text_f, text=title, fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 10, "bold")).pack(anchor="w")
            tk.Label(text_f, text=desc, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, font=("Segoe UI", 9)).pack(anchor="w")
            
            sw = CustomSwitch(row, command=command, initial_state=initial_val)
            sw.pack(side="right")
            return sw
            
        create_option_row(container, "Run as Elevated Admin on Startup", "Injects macros directly into privileged administrative games/apps on launch.", lambda s: self.add_log("Settings updated", f"Run as admin toggled to {s}", "info"), False)
        create_option_row(container, "Auto-Save Configurations", "Updates config.json settings file instantly on modification.", lambda s: self.add_log("Settings updated", f"Auto-save toggled to {s}", "info"), True)
        create_option_row(container, "Background Safety Lockout", "Automatically suspends macros when keyboard input or active windows shift focus.", lambda s: self.add_log("Settings updated", f"Safety lockout toggled to {s}", "info"), True)

    def build_about_page(self, parent):
        """Construct the about information page."""
        header_frame = tk.Frame(parent, bg=COLOR_BG, pady=15)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="About KeyLoop", fg=COLOR_TEXT_MAIN, bg=COLOR_BG, font=("Segoe UI", 14, "bold")).pack(anchor="w")
        
        container = tk.Frame(parent, bg=COLOR_CARD, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1, padx=25, pady=25)
        container.pack(fill="both", expand=True, pady=10)
        
        tk.Label(container, text="🎛 KEYLOOP", fg=COLOR_ACCENT, bg=COLOR_CARD, font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=(0, 10))
        tk.Label(container, text="Macro Automation & Loop Simulating Utility Engine\nVersion: 1.0.4 - Release Stable", fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 10, "bold"), justify="left").pack(anchor="w")
        
        desc_text = (
            "\nKeyLoop is built using pure Python, Tkinter, and standard hardware libraries. "
            "It executes simulation operations using low-level key bindings.\n\n"
            "Key Features:\n"
            "• Infinite Saved Profiles with dynamic swapping.\n"
            "• Multi-Key simultaneous repetition support.\n"
            "• Dynamic hotkey re-binding and capture.\n"
            "• Thread-safe automation loops to prevent UI freezes.\n"
            "• Wavy performance monitors drawing real-time statistics.\n"
            "• Hardcoded emergency panic interrupts."
        )
        tk.Label(container, text=desc_text, fg=COLOR_TEXT_MAIN, bg=COLOR_CARD, font=("Segoe UI", 9), justify="left").pack(anchor="w")
        
        panic_frame = tk.Frame(container, bg="#27181c", highlightbackground=COLOR_RED, highlightthickness=1, padx=15, pady=12)
        panic_frame.pack(fill="x", pady=25)
        
        tk.Label(panic_frame, text="🚨 Hardcoded Emergency Panic Shortcut", fg=COLOR_RED, bg="#27181c", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(panic_frame, text="If you lose control of the macro engine, press Ctrl+Shift+P or Ctrl+Alt+Shift+P globally at any time to instantly kill the background engine loops.", fg=COLOR_TEXT_MAIN, bg="#27181c", font=("Segoe UI", 9), justify="left").pack(anchor="w", pady=(4, 0))

    def add_log(self, title, subtitle, level="info"):
        """Add chronological log rows inside scrolling viewport panel."""
        row_frame = tk.Frame(self.log_frame, bg=COLOR_INPUT_BG, pady=6)
        row_frame.pack(fill="x", padx=10, pady=3)
        row_frame.columnconfigure(0, weight=0) 
        row_frame.columnconfigure(1, weight=1) 
        row_frame.columnconfigure(2, weight=0) 
        
        dot_color = COLOR_TEXT_MAIN
        if level == "error" or level == "panic":
            dot_color = COLOR_RED
        elif level == "start":
            dot_color = COLOR_GREEN
        elif level == "setting":
            dot_color = COLOR_ACCENT
            
        dot_canvas = tk.Canvas(row_frame, width=8, height=8, bg=COLOR_INPUT_BG, highlightthickness=0)
        dot_canvas.grid(row=0, column=0, padx=(10, 12))
        dot_canvas.create_oval(0, 0, 8, 8, fill=dot_color, outline="")
        
        text_sub_frame = tk.Frame(row_frame, bg=COLOR_INPUT_BG)
        text_sub_frame.grid(row=0, column=1, sticky="w")
        
        title_lbl = tk.Label(text_sub_frame, text=title, fg=COLOR_TEXT_MAIN, bg=COLOR_INPUT_BG, font=("Segoe UI", 9, "bold"))
        title_lbl.pack(anchor="w")
        
        sub_lbl = tk.Label(text_sub_frame, text=subtitle, fg=COLOR_TEXT_MUTED, bg=COLOR_INPUT_BG, font=("Segoe UI", 8))
        sub_lbl.pack(anchor="w")
        
        time_str = time.strftime("%H:%M:%S")
        time_lbl = tk.Label(row_frame, text=time_str, fg=COLOR_TEXT_MUTED, bg=COLOR_INPUT_BG, font=("Segoe UI", 8))
        time_lbl.grid(row=0, column=2, padx=(0, 12), sticky="e")
        
        self.log_entries.append(row_frame)
        self.root.update_idletasks()
        self.log_canvas.yview_moveto(1.0)

    def clear_logs(self):
        for entry in self.log_entries:
            entry.destroy()
        self.log_entries.clear()
        self.add_log("Logs Cleared", "Session activity log refreshed", "info")

    def validate_number(self, value):
        if value == "":
            return True
        try:
            val = int(value)
            return val >= 0
        except ValueError:
            return False

    def update_count_entry_state(self, infinite):
        if infinite:
            self.count_entry.configure(state="disabled", fg=COLOR_TEXT_MUTED)
        else:
            self.count_entry.configure(state="normal", fg=COLOR_TEXT_MAIN)

    def update_profile_dropdown(self):
        """Populate profile names into combobox selector."""
        if self.profile_combo:
            profiles = self.config.get_all_profiles()
            self.profile_combo["values"] = profiles
            self.profile_combo.set(self.config.get_active_profile_name())

    def on_profile_selected(self, event):
        """Handle Combobox selection events, stopping engine and loading config values."""
        selected = self.profile_combo.get()
        if selected:
            # Stop macro running before switching to avoid key collision
            self.engine.stop()
            self.config.set_active_profile(selected)
            self.reload_active_profile_settings()
            self.add_log("Profile Loaded", f"Switched to active profile: [{selected}]", "setting")

    def reload_active_profile_settings(self):
        """Repopulate GUI elements with active configuration profile settings."""
        settings = self.config.get_active_settings()
        
        self.start_key_btn.set_value(settings["start_hotkey"])
        self.stop_key_btn.set_value(settings["stop_hotkey"])
        self.macro_key_btn.set_value(settings["macro_keys"])
        self.delay_slider.set(settings["delay_ms"])
        self.delay_val_lbl.configure(text=f"{settings['delay_ms']}ms")
        self.repeat_switch.set_state(settings["repeat_infinitely"])
        
        self.count_entry.configure(state="normal")
        self.count_entry.delete(0, 'end')
        self.count_entry.insert(0, str(settings["repeat_count"]))
        self.update_count_entry_state(settings["repeat_infinitely"])
        
        # Update Start/Stop engine card subtitles
        self.start_card.subtitle = f"HOTKEY: {settings['start_hotkey'].upper()}"
        self.start_card.draw()
        self.stop_card.subtitle = f"HOTKEY: {settings['stop_hotkey'].upper()}"
        self.stop_card.draw()
        
        # Reload engine hotkey listeners
        self.engine.update_hotkeys()

    def create_profile_dialog(self):
        """Open modal dark popup for macro save creation."""
        dialog = DarkEntryDialog(self.root, "New Macro Save", "Enter Macro Name:")
        if dialog.result:
            name = dialog.result
            success, msg = self.config.create_profile(name)
            if success:
                self.engine.stop()
                self.update_profile_dropdown()
                self.reload_active_profile_settings()
                self.add_log("Macro Created", f"Successfully created macro: [{name}]", "setting")
            else:
                messagebox.showerror("Error", msg)

    def delete_profile_confirm(self):
        """Open confirm modal for macro save deletion."""
        active = self.config.get_active_profile_name()
        if len(self.config.get_all_profiles()) <= 1:
            messagebox.showwarning("Warning", "Cannot delete the only remaining macro save!")
            return
            
        dialog = DarkConfirmDialog(self.root, "Delete Macro Save", f"Are you sure you want to delete macro save '{active}'?")
        if dialog.result:
            self.engine.stop()
            success, msg = self.config.delete_profile(active)
            if success:
                self.update_profile_dropdown()
                self.reload_active_profile_settings()
                self.add_log("Macro Deleted", f"Successfully deleted macro save: [{active}]", "panic")
            else:
                messagebox.showerror("Error", msg)

    def save_current_profile_manually(self):
        """Manually trigger save config to disk and show confirmation log and messagebox."""
        active = self.config.get_active_profile_name()
        self.save_repeat_count()
        success = self.config.save()
        if success:
            self.add_log("Macro Saved", f"Successfully saved settings for macro: [{active}]", "setting")
            messagebox.showinfo("Success", f"Settings for macro '{active}' saved successfully!")
        else:
            self.add_log("Save Error", f"Failed to save settings for [{active}]", "error")
            messagebox.showerror("Error", f"Failed to save settings for '{active}'.")

    def on_repeat_switch_toggle(self, state):
        self.config.update_active_setting("repeat_infinitely", state)
        self.update_count_entry_state(state)
        self.add_log("Profile Saved", f"Repeat mode changed to: {'Infinite' if state else 'Counted'}", "setting")

    def save_repeat_count(self):
        val_str = self.count_entry.get().strip()
        if val_str:
            try:
                val = int(val_str)
                if val <= 0:
                    val = 1
                self.config.update_active_setting("repeat_count", val)
                self.count_entry.delete(0, 'end')
                self.count_entry.insert(0, str(val))
                self.add_log("Profile Saved", f"Repeat limit count set to {val}", "setting")
            except Exception:
                pass

    def on_delay_slide(self, val):
        delay = int(float(val))
        self.delay_val_lbl.configure(text=f"{delay}ms")
        if hasattr(self, "_save_delay_id") and self._save_delay_id:
            self.root.after_cancel(self._save_delay_id)
        self._save_delay_id = self.root.after(400, self._save_delay_value, delay)

    def _save_delay_value(self, delay):
        self.config.update_active_setting("delay_ms", delay)
        self.add_log("Profile Saved", f"New delay value set to {delay}ms", "setting")

    def save_hotkey(self, setting_name, key_name):
        self.config.update_active_setting(setting_name, key_name)
        self.add_log("Profile Saved", f"{setting_name.replace('_', ' ').capitalize()} updated: [{key_name}]", "setting")
        
        if setting_name == "start_hotkey":
            self.start_card.subtitle = f"HOTKEY: {key_name.upper()}"
            self.start_card.draw()
        elif setting_name == "stop_hotkey":
            self.stop_card.subtitle = f"HOTKEY: {key_name.upper()}"
            self.stop_card.draw()
            
        self.engine.update_hotkeys()

    def save_macro_key(self, key_names):
        self.config.update_active_setting("macro_keys", key_names)
        # Format list to A + B format
        keys_str = " + ".join([k.upper() for k in key_names]) if isinstance(key_names, list) else str(key_names).upper()
        self.add_log("Profile Saved", f"Keys to repeat set to [{keys_str}]", "setting")

    def start_macro_engine(self):
        self.engine.start()

    def stop_macro_engine(self):
        self.engine.stop()

    def update_status_badge(self, is_running):
        if is_running:
            self.status_pill.configure(bg="#221316") 
            self.status_dot.configure(bg="#221316")
            self.status_dot.delete("all")
            self.status_dot.create_oval(0, 0, 8, 8, fill=COLOR_RED, outline="")
            self.status_text_label.configure(text="ENGINE RUNNING", fg=COLOR_RED, bg="#221316")
        else:
            self.status_pill.configure(bg="#132420") 
            self.status_dot.configure(bg="#132420")
            self.status_dot.delete("all")
            self.status_dot.create_oval(0, 0, 8, 8, fill=COLOR_GREEN, outline="")
            self.status_text_label.configure(text="SYSTEM READY", fg=COLOR_GREEN, bg="#132420")

    def engine_callback(self, event_type, message):
        self.root.after(0, self._handle_engine_event, event_type, message)

    def set_ui_interactive(self, interactive):
        """Enable or disable all configuration inputs, dropdowns, and buttons to prevent overlapping/interference during execution."""
        self.ui_locked = not interactive
        
        # Determine colors based on state
        if self.ui_locked:
            self.save_prof_btn.configure(bg="#1b2336", fg=COLOR_TEXT_MUTED)
            self.add_prof_btn.configure(bg="#1b2336", fg=COLOR_TEXT_MUTED)
            self.del_prof_btn.configure(bg="#1b2336", fg=COLOR_TEXT_MUTED)
            self.profile_combo.configure(state="disabled")
            
            self.start_key_btn.set_enabled(False)
            self.stop_key_btn.set_enabled(False)
            self.macro_key_btn.set_enabled(False)
            self.delay_slider.configure(state="disabled")
            self.repeat_switch.set_enabled(False)
            self.count_entry.configure(state="disabled")
        else:
            self.save_prof_btn.configure(bg=COLOR_ACCENT, fg=COLOR_TEXT_MAIN)
            self.add_prof_btn.configure(bg=COLOR_GREEN, fg=COLOR_TEXT_MAIN)
            self.del_prof_btn.configure(bg=COLOR_RED, fg=COLOR_TEXT_MAIN)
            self.profile_combo.configure(state="readonly")
            
            self.start_key_btn.set_enabled(True)
            self.stop_key_btn.set_enabled(True)
            self.macro_key_btn.set_enabled(True)
            self.delay_slider.configure(state="normal")
            self.repeat_switch.set_enabled(True)
            # Restore repeat count state based on checkbox
            settings = self.config.get_active_settings()
            self.update_count_entry_state(settings["repeat_infinitely"])

    def _handle_engine_event(self, event_type, message):
        if event_type == "start":
            self.update_status_badge(True)
            self.add_log("Engine Running", "Macro repeating loop started", "start")
            self.perf_graph.start_animation()
            self.set_ui_interactive(False)
            
        elif event_type == "stop":
            self.update_status_badge(False)
            self.add_log("Engine Stopped", "Repeating loop halted successfully", "info")
            self.perf_graph.stop_animation()
            self.cps_val_lbl.configure(text="0.0")
            self.set_ui_interactive(True)
            
        elif event_type == "panic":
            self.update_status_badge(False)
            self.add_log("Emergency Stop", "Macro halted via panic shortcut", "panic")
            self.perf_graph.stop_animation()
            self.cps_val_lbl.configure(text="0.0")
            self.set_ui_interactive(True)
            messagebox.showwarning("Emergency Stop", "Macro engine halted immediately via Panic Hotkey!")
            
        elif event_type == "error":
            self.update_status_badge(False)
            self.add_log("Engine Error", message, "error")
            self.perf_graph.stop_animation()
            self.cps_val_lbl.configure(text="0.0")
            self.set_ui_interactive(True)
            messagebox.showerror("Macro Engine Error", f"An error occurred:\n{message}")
            
        elif event_type == "finished":
            self.update_status_badge(False)
            self.add_log("Engine Finished", "Loop session completed", "info")
            self.perf_graph.stop_animation()
            self.cps_val_lbl.configure(text="0.0")
            self.set_ui_interactive(True)
            
        elif event_type == "stats":
            try:
                parts = message.split("|")
                cps_part = parts[0].replace("CPS:", "").strip()
                total_part = parts[1].replace("Total:", "").strip()
                
                self.cps_val_lbl.configure(text=cps_part)
                total_num = int(total_part)
                self.total_val_lbl.configure(text=f"{total_num:,}")
                
                cps_float = float(cps_part)
                self.perf_graph.add_data_point(cps_float)
            except Exception as e:
                logger.error(f"Failed parsing stats message '{message}': {e}")

    def show_docs_message(self):
        messagebox.showinfo(
            "Help & Documentation",
            "KeyLoop Macro Automation Utility\n\n"
            "1. Profiles: Create infinite macro saves. Switch via dropdown. Switching stops execution preventing conflicts.\n"
            "2. Multi-Key: Click 'Keys to Repeat', type multiple keys sequentially to combine them, then click again to save.\n"
            "3. Global hotkeys: Click Start/Stop hotkey button, press one key, and it records instantly.\n"
            "4. Panic Stop: Press Ctrl+Shift+P at any time to instantly kill macro engines.\n"
            "5. Administration: Run as Admin if macros do not register inside games."
        )

    def quit_application(self):
        if messagebox.askokcancel("Exit", "Are you sure you want to close KeyLoop?"):
            self.engine.cleanup()
            self.root.destroy()
