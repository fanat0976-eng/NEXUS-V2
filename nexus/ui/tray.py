"""System tray — dynamic icon with NEXUS status."""
import pystray
from PIL import Image, ImageDraw, ImageFont


def create_icon(state: str = "ready"):
    """Create tray icon. States: ready, thinking, error."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    colors = {
        "ready": (166, 227, 161),    # green
        "thinking": (137, 180, 250),  # blue
        "error": (243, 139, 168),     # red
    }
    color = colors.get(state, colors["ready"])

    # Rounded rect
    draw.rounded_rectangle([4, 4, 60, 60], radius=12, fill=color)

    # Letter "N"
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), "N", font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(((64 - tw) // 2, (64 - th) // 2 - 2), "N", fill="#1e1e2e", font=font)

    return img


def make_menu(items: list) -> pystray.Menu:
    """Build tray menu from items list."""
    return pystray.Menu(*items)
