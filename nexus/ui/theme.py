"""Theme — Catppuccin Mocha palette."""

COLORS = {
    "bg": "#1e1e2e",
    "surface": "#181825",
    "overlay": "#313244",
    "text": "#cdd6f4",
    "subtext": "#a6adc8",
    "blue": "#89b4fa",
    "green": "#a6e3a1",
    "red": "#f38ba8",
    "yellow": "#f9e2af",
    "purple": "#cba6f7",
    "teal": "#94e2d5",
}

STYLESHEET = f"""
QMainWindow {{ background: {COLORS['bg']}; }}
QWidget {{ background: {COLORS['bg']}; color: {COLORS['text']}; }}
QLineEdit {{
    background: {COLORS['overlay']}; color: {COLORS['text']};
    border: 1px solid {COLORS['blue']}; border-radius: 8px;
    padding: 6px 10px; font-size: 13px;
}}
QPushButton {{
    background: {COLORS['blue']}; color: {COLORS['bg']}; border: none;
    border-radius: 8px; padding: 6px 14px; font-weight: bold;
}}
QPushButton:hover {{ background: {COLORS['teal']}; }}
QTextEdit {{
    background: {COLORS['surface']}; color: {COLORS['text']};
    border: 1px solid {COLORS['overlay']}; border-radius: 8px;
    padding: 6px; font-size: 13px;
}}
QLabel {{ color: {COLORS['text']}; }}
"""
