from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "app_store_screenshots"
OUT_DIR.mkdir(exist_ok=True)

TARGET_SIZE = (1284, 2778)
SCREEN_WIDTH = 1040
TOP_MARGIN = 84
TEXT_LEFT = 88
SCREEN_TOP = 500

FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REGULAR = "/System/Library/Fonts/Supplemental/Arial.ttf"

TITLE_FONT = ImageFont.truetype(FONT_BOLD, 82)
SUBTITLE_FONT = ImageFont.truetype(FONT_REGULAR, 38)
BADGE_FONT = ImageFont.truetype(FONT_BOLD, 28)

ASSETS = [
    {
        "source": "/Users/robfog1/Library/Messages/Attachments/ff/15/5ADE7BC7-ED28-4216-9371-1F66B44EF234/IMG_4741.PNG",
        "output": "01_aircomm_push_to_talk.png",
        "badge": "AirComm",
        "title": "Make AirPlay speakers an intercom",
        "subtitle": "Pick a room, hold the mic, and send your voice through the speaker you already own.",
    },
    {
        "source": "/Users/robfog1/Library/Messages/Attachments/c6/06/CD934DAF-BBAD-446F-A80F-A80CB6F71B84/IMG_4742.PNG",
        "output": "02_aircomm_playback_status.png",
        "badge": "Voice",
        "title": "Hear announcements in the room",
        "subtitle": "AirComm records your message and plays it through the selected AirPlay output.",
    },
    {
        "source": "/Users/robfog1/Library/Messages/Attachments/db/11/CD66B837-C661-4109-A276-AAB773BFFD4C/IMG_4743.PNG",
        "output": "03_aircomm_typed_announcements.png",
        "badge": "Text",
        "title": "Typed announcements, spoken aloud",
        "subtitle": "Send typed announcements to your selected HomePod, Sonos, or AirPlay speaker.",
    },
]


def rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def gradient_background(size):
    width, height = size
    top = (18, 18, 19)
    bottom = (33, 24, 18)
    image = Image.new("RGB", size, top)
    pixels = image.load()
    for y in range(height):
        t = y / max(height - 1, 1)
        for x in range(width):
            warm = max(0, 1 - ((x - width * 0.18) ** 2 + (y - height * 0.06) ** 2) ** 0.5 / 900)
            green = max(0, 1 - ((x - width * 0.86) ** 2 + (y - height * 0.08) ** 2) ** 0.5 / 860)
            base = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
            r = min(255, int(base[0] + 34 * warm))
            g = min(255, int(base[1] + 12 * warm + 10 * green))
            b = min(255, int(base[2] + 4 * warm + 5 * green))
            pixels[x, y] = (r, g, b)
    return image.convert("RGBA")


def fit_screenshot(path):
    source = Image.open(path).convert("RGBA")
    scale = SCREEN_WIDTH / source.width
    height = round(source.height * scale)
    return source.resize((SCREEN_WIDTH, height), Image.LANCZOS)


def draw_multiline(draw, text, xy, font, fill, max_chars, line_spacing):
    x, y = xy
    for line in wrap(text, max_chars):
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((x, y), line, font=font)
        y += bbox[3] - bbox[1] + line_spacing
    return y


def make_card(asset):
    canvas = gradient_background(TARGET_SIZE)
    draw = ImageDraw.Draw(canvas)

    badge_w = draw.textlength(asset["badge"], font=BADGE_FONT) + 42
    rounded_rect(
        draw,
        (TEXT_LEFT, TOP_MARGIN, TEXT_LEFT + badge_w, TOP_MARGIN + 48),
        14,
        fill=(219, 110, 46, 36),
        outline=(219, 110, 46, 86),
        width=2,
    )
    draw.text((TEXT_LEFT + 20, TOP_MARGIN + 8), asset["badge"], font=BADGE_FONT, fill=(255, 176, 130))

    title_y = TOP_MARGIN + 78
    draw_multiline(draw, asset["title"], (TEXT_LEFT, title_y), TITLE_FONT, (255, 255, 255), 24, 8)
    draw_multiline(draw, asset["subtitle"], (TEXT_LEFT, title_y + 190), SUBTITLE_FONT, (214, 207, 202), 44, 7)

    screenshot = fit_screenshot(asset["source"])
    screen_x = (TARGET_SIZE[0] - screenshot.width) // 2

    shadow = Image.new("RGBA", (screenshot.width + 72, screenshot.height + 72), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    rounded_rect(shadow_draw, (36, 36, screenshot.width + 36, screenshot.height + 36), 34, fill=(0, 0, 0, 110))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)), (screen_x - 36, SCREEN_TOP - 12))

    border = Image.new("RGBA", (screenshot.width + 18, screenshot.height + 18), (0, 0, 0, 0))
    border_draw = ImageDraw.Draw(border)
    rounded_rect(border_draw, (0, 0, border.width - 1, border.height - 1), 34, fill=(255, 255, 255, 28), outline=(255, 255, 255, 44), width=2)
    canvas.alpha_composite(border, (screen_x - 9, SCREEN_TOP - 9))
    canvas.alpha_composite(screenshot, (screen_x, SCREEN_TOP))

    # Crop the long screenshot tail inside the final accepted canvas while keeping the actual UI large.
    return canvas.crop((0, 0, TARGET_SIZE[0], TARGET_SIZE[1])).convert("RGB")


def main():
    for asset in ASSETS:
        image = make_card(asset)
        out = OUT_DIR / asset["output"]
        image.save(out, "PNG", optimize=True)
        print(f"{out} {image.width}x{image.height}")


if __name__ == "__main__":
    main()
