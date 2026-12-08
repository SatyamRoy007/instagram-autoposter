"""
Canva-Grade Instagram Visual Renderer (Pillow)
----------------------------------------------
Generates crisp 1080x1350 (4:5 portrait) and 1080x1080 (1:1 square) graphics:
  1. Educational Carousels (6 swipeable 1080x1350 slides per post)
  2. Quotes & Motivation Graphics (4 curated editorial themes, 1080x1350)
  3. Memes & Relatable Humor (tweet_card, two_panel, top_caption, 1080x1080)
  4. Fashion, Travel & Aesthetic (consistent warm-film LUT on real photos in
     assets/photos/ OR layered minimalist editorial moodboards, 1080x1350)
"""

import os
import random
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(DIR, "images")
ASSETS_PHOTOS_DIR = os.path.join(DIR, "assets", "photos")
FONT_SEARCH_DIRS = [
    r"C:\Windows\Fonts",
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/freefont",
    "/usr/share/fonts/truetype",
]

os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(ASSETS_PHOTOS_DIR, exist_ok=True)

DEFAULT_HANDLE = "@ideleo007"


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for folder in FONT_SEARCH_DIRS:
        if not os.path.isdir(folder):
            continue
        for name in candidates:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def fonts_sans():
    return {
        "bold": ["segoeuib.ttf", "arialbd.ttf", "bahnschrift.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
        "reg": ["segoeui.ttf", "arial.ttf", "calibri.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
        "light": ["segoeuil.ttf", "calibril.ttf", "segoeui.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
        "black": ["ariblk.ttf", "impact.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    }


def fonts_serif():
    return {
        "bold": ["georgiab.ttf", "BOD_B.TTF", "BKANT.TTF", "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"],
        "reg": ["georgia.ttf", "BASKVILL.TTF", "BKANT.TTF", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"],
        "italic": ["georgiai.ttf", "BELLI.TTF", "georgia.ttf", "DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf"],
    }


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for w in words[1:]:
            test = f"{current} {w}"
            bbox = draw.textbbox((0, 0), test, font=font)
            if (bbox[2] - bbox[0]) <= max_width:
                current = test
            else:
                lines.append(current)
                current = w
        lines.append(current)
    return lines


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    max_width: int,
    line_spacing: int = 14,
    align: str = "left",
) -> int:
    lines = wrap_text(draw, text, font, max_width)
    x, y = xy
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        lh = (bbox[3] - bbox[1]) or font.size
        if align == "center":
            lx = x - lw // 2
        elif align == "right":
            lx = x - lw
        else:
            lx = x
        draw.text((lx, y), line, font=font, fill=fill)
        y += lh + line_spacing
    return y


def make_vertical_gradient(size: tuple[int, int], top_rgb: tuple[int, int, int], bottom_rgb: tuple[int, int, int]) -> Image.Image:
    w, h = size
    base = Image.new("RGB", (w, h), top_rgb)
    draw = ImageDraw.Draw(base)
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top_rgb[0] + (bottom_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bottom_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bottom_rgb[2] - top_rgb[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return base


def draw_pagination_dots(draw: ImageDraw.ImageDraw, cx: int, y: int, total: int, active_idx: int, active_color, inactive_color):
    gap = 26
    start_x = cx - ((total - 1) * gap) // 2
    for i in range(total):
        r = 8 if i == active_idx else 5
        color = active_color if i == active_idx else inactive_color
        px = start_x + i * gap
        draw.ellipse([px - r, y - r, px + r, y + r], fill=color)


# ---------------------------------------------------------------------------
# 1. EDUCATIONAL CAROUSELS (6 slides, 1080x1350)
# ---------------------------------------------------------------------------

CAROUSEL_PALETTES = {
    "finance": ((12, 22, 36), (20, 38, 56), (16, 185, 129), (248, 250, 252)),     # Emerald Finance
    "study": ((24, 20, 44), (42, 32, 74), (167, 139, 250), (248, 250, 252)),      # Violet Study
    "career": ((17, 24, 39), (30, 41, 59), (56, 189, 248), (248, 250, 252)),      # Sky Career
    "tech": ((10, 15, 28), (22, 33, 62), (245, 158, 11), (248, 250, 252)),        # Amber Tech
    "mistakes": ((32, 14, 22), (55, 22, 34), (244, 63, 94), (248, 250, 252)),     # Rose Alert
}


def render_carousel(post: dict, handle: str = DEFAULT_HANDLE) -> list[str]:
    rd = post["render_data"]
    accent_key = rd.get("accent", "career")
    top_bg, bot_bg, accent, text_white = CAROUSEL_PALETTES.get(accent_key, CAROUSEL_PALETTES["career"])
    muted = (176, 188, 204)
    card_bg = (255, 255, 255, 18)

    sans = fonts_sans()
    f_pill = load_font(sans["bold"], 26)
    f_title = load_font(sans["bold"], 68)
    f_slide_title = load_font(sans["bold"], 54)
    f_hook = load_font(sans["reg"], 38)
    f_body = load_font(sans["reg"], 40)
    f_num = load_font(sans["black"], 52)
    f_footer = load_font(sans["bold"], 26)

    w, h = 1080, 1350
    saved_paths = []
    slides_data = rd["slides"]
    total_slides = 3 + len(slides_data)  # Cover + 5 points + Quick Recap + Follow/Save CTA = 8

    for idx in range(total_slides):
        img = make_vertical_gradient((w, h), top_bg, bot_bg).convert("RGBA")
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)

        # Subtle decorative accent orb
        odraw.ellipse([w - 380, -140, w + 180, 420], fill=(*accent, 34))
        odraw.ellipse([-180, h - 380, 320, h + 120], fill=(*accent, 24))

        # Outer editorial frame
        odraw.rounded_rectangle([46, 46, w - 46, h - 46], radius=34, outline=(*accent, 90), width=2)
        img = Image.alpha_composite(img, overlay).convert("RGB")
        draw = ImageDraw.Draw(img)

        # Header pill
        pill_text = f"  {rd['subtopic'].upper()}  "
        pb = draw.textbbox((0, 0), pill_text, font=f_pill)
        pw = (pb[2] - pb[0]) + 34
        draw.rounded_rectangle([90, 96, 90 + pw, 152], radius=28, fill=accent)
        draw.text((107, 108), pill_text.strip(), font=f_pill, fill=(12, 16, 24))

        # Slide counter top right
        counter_txt = f"0{idx + 1} / 0{total_slides}"
        cb = draw.textbbox((0, 0), counter_txt, font=f_footer)
        draw.text((w - 90 - (cb[2] - cb[0]), 110), counter_txt, font=f_footer, fill=muted)

        if idx == 0:
            # Slide 1: Under-8-word Hook Cover
            y_end = draw_wrapped_text(draw, (90, 270), rd["title"], f_title, text_white, w - 180, line_spacing=18)
            draw.line([90, y_end + 36, 260, y_end + 36], fill=accent, width=6)
            draw_wrapped_text(draw, (90, y_end + 78), rd["hook"], f_hook, muted, w - 180, line_spacing=16)

            swipe_txt = "SWIPE TO LEARN  ›"
            sw_b = draw.textbbox((0, 0), swipe_txt, font=f_footer)
            sw_w = (sw_b[2] - sw_b[0]) + 84
            draw.rounded_rectangle([90, 1060, 90 + sw_w, 1142], radius=40, fill=accent)
            draw.text((90 + 42, 1084), swipe_txt, font=f_footer, fill=(12, 16, 24))

        elif 1 <= idx <= len(slides_data):
            # Slides 2..6: Individual Teaching Points
            pt_title, pt_body = slides_data[idx - 1]
            draw.rounded_rectangle([90, 250, 210, 355], radius=24, fill=accent)
            num_str = f"0{idx}"
            nb = draw.textbbox((0, 0), num_str, font=f_num)
            draw.text((150 - (nb[2] - nb[0]) // 2, 272), num_str, font=f_num, fill=(12, 16, 24))

            y_title_end = draw_wrapped_text(draw, (90, 405), pt_title, f_slide_title, text_white, w - 180, line_spacing=14)
            card_top = max(y_title_end + 42, 560)
            draw.rounded_rectangle([90, card_top, w - 90, 1080], radius=28, fill=bot_bg, outline=accent, width=2)
            draw_wrapped_text(draw, (135, card_top + 60), pt_body, f_body, (232, 238, 246), w - 270, line_spacing=20)

        elif idx == len(slides_data) + 1:
            # Slide 7: 5-Item Quick Recap Checklist
            draw_wrapped_text(draw, (90, 215), "Quick Recap — Save This", f_slide_title, accent, w - 180, line_spacing=12)
            y_cursor = 325
            for i, (pt_title, _) in enumerate(slides_data, 1):
                draw.rounded_rectangle([90, y_cursor, w - 90, y_cursor + 114], radius=20, fill=bot_bg, outline=muted, width=1)
                draw.text((125, y_cursor + 37), f"0{i}.  {pt_title}", font=load_font(sans["bold"], 31), fill=text_white)
                y_cursor += 136

        else:
            # Slide 8: Dedicated Save, Share & Follow CTA Slide
            draw_wrapped_text(draw, (w // 2, 260), "Found This Helpful?", load_font(sans["bold"], 62), text_white, w - 180, align="center", line_spacing=12)
            draw.line([w // 2 - 90, 370, w // 2 + 90, 370], fill=accent, width=6)

            actions = [
                ("SAVE THIS POST", "Bookmark to revisit before you need it."),
                ("SHARE WITH A FRIEND", "Send to 1 friend who should see this."),
                (f"FOLLOW {handle.upper()}", "Daily carousels, quotes, memes & aesthetics."),
            ]
            ay = 440
            for act_t, act_d in actions:
                draw.rounded_rectangle([110, ay, w - 110, ay + 165], radius=24, fill=bot_bg, outline=accent, width=2)
                draw.text((150, ay + 32), act_t, font=load_font(sans["bold"], 34), fill=accent)
                draw.text((150, ay + 90), act_d, font=load_font(sans["reg"], 28), fill=(226, 232, 240))
                ay += 195

            draw.rounded_rectangle([110, 1040, w - 110, 1158], radius=28, fill=accent)
            draw_wrapped_text(draw, (w // 2, 1062), rd["cta"], load_font(sans["bold"], 28), (12, 16, 24), w - 260, align="center", line_spacing=8)

        # Footer & Pagination
        draw.line([90, 1205, w - 90, 1205], fill=(70, 85, 105), width=2)
        draw.text((90, 1236), handle, font=f_footer, fill=muted)
        draw_pagination_dots(draw, w // 2, 1252, total_slides, idx, accent, (82, 95, 115))
        save_hint = "BOOKMARK"
        sb = draw.textbbox((0, 0), save_hint, font=f_footer)
        draw.text((w - 90 - (sb[2] - sb[0]), 1236), save_hint, font=f_footer, fill=accent)

        out_path = os.path.join(DIR, post["image_files"][idx])
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        img.save(out_path, quality=95)
        saved_paths.append(out_path)

    return saved_paths


# ---------------------------------------------------------------------------
# 2. QUOTES & MOTIVATION GRAPHICS (1080x1350)
# ---------------------------------------------------------------------------

QUOTE_THEMES = {
    "warm_paper": {
        "bg": (246, 241, 232),
        "card": (252, 249, 243),
        "text": (38, 32, 28),
        "accent": (164, 108, 67),
        "muted": (128, 116, 106),
    },
    "midnight_gold": {
        "bg": (18, 20, 26),
        "card": (26, 29, 37),
        "text": (245, 241, 234),
        "accent": (212, 175, 106),
        "muted": (156, 152, 146),
    },
    "sage_linen": {
        "bg": (233, 238, 230),
        "card": (244, 247, 241),
        "text": (34, 46, 38),
        "accent": (94, 124, 98),
        "muted": (110, 125, 112),
    },
    "terracotta": {
        "bg": (242, 226, 214),
        "card": (250, 240, 233),
        "text": (54, 30, 24),
        "accent": (188, 92, 62),
        "muted": (136, 98, 86),
    },
}


def render_quote(post: dict, handle: str = DEFAULT_HANDLE) -> list[str]:
    rd = post["render_data"]
    theme = QUOTE_THEMES.get(rd.get("theme", "warm_paper"), QUOTE_THEMES["warm_paper"])

    serif = fonts_serif()
    sans = fonts_sans()
    f_mark = load_font(serif["bold"], 170)
    f_quote = load_font(serif["reg"], 56)
    f_sub = load_font(sans["bold"], 26)
    f_author = load_font(serif["italic"], 34)
    f_handle = load_font(sans["reg"], 24)

    w, h = 1080, 1350
    img = Image.new("RGB", (w, h), theme["bg"])
    draw = ImageDraw.Draw(img)

    # Editorial double-frame card
    draw.rounded_rectangle([64, 64, w - 64, h - 64], radius=28, fill=theme["card"], outline=theme["accent"], width=2)
    draw.rounded_rectangle([84, 84, w - 84, h - 84], radius=20, outline=theme["muted"], width=1)

    # Top category badge
    cat = rd["subtopic"].upper()
    cb = draw.textbbox((0, 0), cat, font=f_sub)
    draw.text((w // 2 - (cb[2] - cb[0]) // 2, 145), cat, font=f_sub, fill=theme["accent"])

    # Large quote glyph
    draw.text((w // 2 - 42, 250), "“", font=f_mark, fill=theme["accent"])

    # Main quote text centered
    lines = wrap_text(draw, rd["quote"], f_quote, w - 260)
    total_h = len(lines) * 76
    start_y = max(430, (h - total_h) // 2 - 30)
    y_after = draw_wrapped_text(draw, (w // 2, start_y), rd["quote"], f_quote, theme["text"], w - 260, line_spacing=22, align="center")

    # Divider + Author / Theme Note
    div_y = y_after + 44
    draw.line([w // 2 - 60, div_y, w // 2 + 60, div_y], fill=theme["accent"], width=3)
    ab = draw.textbbox((0, 0), rd["author"], font=f_author)
    draw.text((w // 2 - (ab[2] - ab[0]) // 2, div_y + 28), rd["author"], font=f_author, fill=theme["muted"])

    # Footer handle & share cue
    hb = draw.textbbox((0, 0), handle, font=f_handle)
    draw.text((w // 2 - (hb[2] - hb[0]) // 2, h - 145), handle, font=f_handle, fill=theme["muted"])

    out_path = os.path.join(DIR, post["image_files"][0])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, quality=95)
    return [out_path]


# ---------------------------------------------------------------------------
# 3. MEMES & RELATABLE HUMOR (1080x1080)
# ---------------------------------------------------------------------------

def render_meme(post: dict, handle: str = DEFAULT_HANDLE) -> list[str]:
    rd = post["render_data"]
    tpl = rd.get("template", "tweet_card")

    sans = fonts_sans()
    f_badge = load_font(sans["bold"], 24)
    f_big = load_font(sans["bold"], 44)
    f_med = load_font(sans["reg"], 38)
    f_panel_lbl = load_font(sans["black"], 30)
    f_panel_txt = load_font(sans["bold"], 34)
    f_small = load_font(sans["reg"], 26)

    w, h = 1080, 1080

    if tpl == "two_panel":
        img = Image.new("RGB", (w, h), (245, 245, 247))
        draw = ImageDraw.Draw(img)

        # Top header bar
        draw.rectangle([0, 0, w, 120], fill=(20, 22, 28))
        draw.text((54, 42), rd["badge"], font=f_badge, fill=(250, 204, 21))
        hb = draw.textbbox((0, 0), handle, font=f_small)
        draw.text((w - 54 - (hb[2] - hb[0]), 42), handle, font=f_small, fill=(180, 186, 196))

        # Left Panel (Expectation / Before)
        draw.rounded_rectangle([42, 160, 524, 980], radius=28, fill=(255, 255, 255), outline=(220, 224, 230), width=2)
        draw.rounded_rectangle([72, 195, 494, 265], radius=16, fill=(224, 242, 254))
        draw_wrapped_text(draw, (283, 212), rd["left_label"], f_panel_lbl, (3, 105, 161), 390, align="center")
        draw_wrapped_text(draw, (80, 340), rd["left_text"], f_panel_txt, (30, 41, 59), 400, line_spacing=18)

        # Right Panel (Reality / After)
        draw.rounded_rectangle([556, 160, 1038, 980], radius=28, fill=(24, 24, 27))
        draw.rounded_rectangle([586, 195, 1008, 265], radius=16, fill=(254, 226, 226))
        draw_wrapped_text(draw, (797, 212), rd["right_label"], f_panel_lbl, (185, 28, 28), 390, align="center")
        draw_wrapped_text(draw, (594, 340), rd["right_text"], f_panel_txt, (248, 250, 252), 400, line_spacing=18)

        # VS circle
        draw.ellipse([w // 2 - 40, 530, w // 2 + 40, 610], fill=(250, 204, 21), outline=(245, 245, 247), width=4)
        vs_b = draw.textbbox((0, 0), "VS", font=f_badge)
        draw.text((w // 2 - (vs_b[2] - vs_b[0]) // 2, 570 - (vs_b[3] - vs_b[1]) // 2 - 2), "VS", font=f_badge, fill=(18, 18, 20))

    elif tpl == "top_caption":
        img = Image.new("RGB", (w, h), (255, 255, 255))
        draw = ImageDraw.Draw(img)

        # Top white meme caption block
        y_end = draw_wrapped_text(draw, (70, 75), rd["top_text"], f_big, (17, 24, 39), w - 140, line_spacing=16)

        # Punchline reaction panel below
        panel_top = max(y_end + 48, 360)
        draw.rounded_rectangle([54, panel_top, w - 54, h - 84], radius=30, fill=(24, 28, 38))

        # Accent badge inside reaction card
        draw.rounded_rectangle([94, panel_top + 48, 390, panel_top + 102], radius=24, fill=(250, 204, 21))
        draw.text((120, panel_top + 61), rd["badge"], font=f_badge, fill=(18, 20, 24))

        draw_wrapped_text(draw, (94, panel_top + 155), rd["bottom_text"], load_font(sans["bold"], 48), (248, 250, 252), w - 188, line_spacing=20)
        draw.text((94, h - 145), handle, font=f_small, fill=(148, 163, 184))

    else:
        # tweet_card
        img = make_vertical_gradient((w, h), (240, 244, 248), (226, 232, 240))
        draw = ImageDraw.Draw(img)

        # Centered crisp social card
        draw.rounded_rectangle([72, 140, w - 72, h - 140], radius=36, fill=(255, 255, 255), outline=(203, 213, 225), width=2)

        # Avatar circle + name
        draw.ellipse([128, 200, 214, 286], fill=(24, 24, 27))
        draw.text((151, 225), "XD", font=f_badge, fill=(250, 204, 21))
        draw.text((238, 208), "Relatable Daily", font=load_font(sans["bold"], 32), fill=(15, 23, 42))
        draw.text((238, 250), rd.get("handle", handle), font=f_small, fill=(100, 116, 139))

        # Setup + Punchline
        y_mid = draw_wrapped_text(draw, (128, 345), rd["top_text"], f_big, (15, 23, 42), w - 256, line_spacing=16)
        draw.rounded_rectangle([128, y_mid + 36, w - 128, y_mid + 290], radius=22, fill=(248, 250, 252), outline=(226, 232, 240), width=2)
        draw_wrapped_text(draw, (160, y_mid + 72), rd["bottom_text"], f_med, (51, 65, 85), w - 320, line_spacing=16)

        # Bottom reaction bar
        draw.line([128, h - 245, w - 128, h - 245], fill=(226, 232, 240), width=2)
        draw.text((128, h - 215), f"TAG A FRIEND   •   {rd['badge']}", font=f_badge, fill=(100, 116, 139))

    out_path = os.path.join(DIR, post["image_files"][0])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, quality=95)
    return [out_path]


# ---------------------------------------------------------------------------
# 4. FASHION, TRAVEL & AESTHETIC PHOTOGRAPHY (1080x1350)
# ---------------------------------------------------------------------------

def apply_consistent_warm_film_grade(photo: Image.Image) -> Image.Image:
    """Applies a cohesive Warm Editorial Portra-style color grade to any real photo."""
    photo = ImageOps.fit(photo.convert("RGB"), (1080, 1350), method=Image.Resampling.LANCZOS)
    # Warm color shift + slight lift in contrast & muted saturation for cohesive grid
    r, g, b = photo.split()
    r = r.point(lambda i: min(255, int(i * 1.05 + 6)))
    g = g.point(lambda i: min(255, int(i * 1.01 + 3)))
    b = b.point(lambda i: max(0, int(i * 0.93)))
    graded = Image.merge("RGB", (r, g, b))
    graded = ImageEnhance.Color(graded).enhance(0.88)
    graded = ImageEnhance.Contrast(graded).enhance(1.06)
    return graded


def find_local_aesthetic_photo(post: dict) -> str | None:
    rd = post.get("render_data", {})
    edition = rd.get("edition", 1)

    # 1. Exact curated photo for this item (primary edition)
    rel_photo = rd.get("photo_file")
    if rel_photo and edition == 1:
        abs_p = os.path.join(DIR, rel_photo)
        if os.path.exists(abs_p):
            return abs_p

    # 2. For repeat editions of travel items with a wiki_query, fetch a fresh Wikimedia photo
    wiki_q = rd.get("wiki_query")
    if wiki_q and edition > 1:
        try:
            import requests
            cache_path = os.path.join(ASSETS_PHOTOS_DIR, f"wiki_{post['id']}.jpg")
            if os.path.exists(cache_path):
                return cache_path
            r = requests.get(
                "https://commons.wikimedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": f"{wiki_q} filetype:bitmap",
                    "gsrnamespace": 6,
                    "gsrlimit": 10,
                    "prop": "imageinfo",
                    "iiprop": "url|mime",
                    "iiurlwidth": 1080,
                    "format": "json",
                },
                headers={"User-Agent": "iDeLeoPoster/1.0 (https://github.com/SatyamRoy007/instagram-autoposter)"},
                timeout=12,
            )
            if r.ok:
                pages = list((r.json().get("query", {}).get("pages", {}) or {}).values())
                valid = [
                    p.get("imageinfo", [{}])[0].get("thumburl") or p.get("imageinfo", [{}])[0].get("url")
                    for p in pages
                    if p.get("imageinfo", [{}])[0].get("mime", "").startswith("image/")
                ]
                valid = [u for u in valid if u]
                if valid:
                    pick = valid[(edition - 1) % len(valid)]
                    img_r = requests.get(pick, headers={"User-Agent": "iDeLeoPoster/1.0"}, timeout=15)
                    if img_r.ok:
                        with open(cache_path, "wb") as f:
                            f.write(img_r.content)
                        return cache_path
        except Exception:
            pass

    # 3. Fallback to curated photo_file (with edition-based crop/filter framing)
    if rel_photo:
        abs_p = os.path.join(DIR, rel_photo)
        if os.path.exists(abs_p):
            return abs_p

    sub_slug = post["subtopic"].lower().replace(" ", "_")
    candidate_dirs = [
        os.path.join(ASSETS_PHOTOS_DIR, sub_slug),
        ASSETS_PHOTOS_DIR,
    ]
    exts = (".jpg", ".jpeg", ".png", ".webp")
    for folder in candidate_dirs:
        if os.path.isdir(folder):
            files = sorted(f for f in os.listdir(folder) if f.lower().endswith(exts))
            if files:
                idx = (post["day_number"] - 1) % len(files)
                return os.path.join(folder, files[idx])
    return None


def render_aesthetic(post: dict, handle: str = DEFAULT_HANDLE) -> list[str]:
    rd = post["render_data"]
    palette_hex = rd.get("palette", ["#F5EFE6", "#D9C5B2", "#8C6249", "#2C221E"])
    c_light = hex_to_rgb(palette_hex[0])
    c_mid = hex_to_rgb(palette_hex[1])
    c_warm = hex_to_rgb(palette_hex[2])
    c_dark = hex_to_rgb(palette_hex[3])

    serif = fonts_serif()
    sans = fonts_sans()
    f_meta = load_font(sans["bold"], 22)
    f_title = load_font(serif["bold"], 50)
    f_sub = load_font(sans["reg"], 28)
    f_chip = load_font(sans["bold"], 21)

    w, h = 1080, 1350
    edition = rd.get("edition", 1)
    photo_path = find_local_aesthetic_photo(post)

    if photo_path:
        raw_img = Image.open(photo_path)
        graded = apply_consistent_warm_film_grade(raw_img)

        # Alternate framing across editions for feed variety while keeping 1 cohesive warm grade
        layout_mode = (post["day_number"] + edition) % 2
        if layout_mode == 0:
            # Full-bleed 4:5 editorial magazine overlay with dark gradient scrim at bottom
            img = graded.convert("RGBA")
            scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            sdraw = ImageDraw.Draw(scrim)
            for y in range(780, h):
                alpha = int(205 * ((y - 780) / (h - 780)) ** 1.15)
                sdraw.line([(0, y), (w, y)], fill=(18, 14, 12, alpha))
            # Subtle top gradient for metadata legibility
            for y in range(0, 150):
                alpha = int(125 * (1 - y / 150))
                sdraw.line([(0, y), (w, y)], fill=(18, 14, 12, alpha))
            img = Image.alpha_composite(img, scrim).convert("RGB")
            draw = ImageDraw.Draw(img)

            draw.text((64, 54), rd["location_or_tag"], font=f_meta, fill=(248, 244, 236))
            hb = draw.textbbox((0, 0), handle, font=f_meta)
            draw.text((w - 64 - (hb[2] - hb[0]), 54), handle, font=f_meta, fill=(248, 244, 236))

            y_end = draw_wrapped_text(draw, (64, 1020), rd["title"], f_title, (252, 249, 243), w - 128, line_spacing=10)
            draw_wrapped_text(draw, (64, min(y_end + 14, 1210)), rd["subtitle"], load_font(sans["reg"], 26), (228, 220, 208), w - 128, line_spacing=8)
        else:
            # Clean gallery mat frame showcasing the full real photograph + palette swatches
            img = Image.new("RGB", (w, h), c_light)
            framed = graded.resize((w - 108, 970), Image.Resampling.LANCZOS)
            mask = Image.new("L", (w - 108, 970), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 108, 970], radius=22, fill=255)
            img.paste(framed, (54, 102), mask)
            draw = ImageDraw.Draw(img)

            draw.text((56, 52), rd["location_or_tag"], font=f_meta, fill=c_warm)
            hb = draw.textbbox((0, 0), handle, font=f_meta)
            draw.text((w - 56 - (hb[2] - hb[0]), 52), handle, font=f_meta, fill=c_dark)

            # Swatches row right under photo
            sx = 56
            for hex_c in palette_hex:
                draw.rounded_rectangle([sx, 1094, sx + 42, 1130], radius=10, fill=hex_to_rgb(hex_c), outline=c_dark, width=1)
                sx += 54

            draw_wrapped_text(draw, (56, 1152), rd["title"], load_font(serif["bold"], 40), c_dark, w - 112, line_spacing=8)
            draw.text((56, 1272), f"{' • '.join(rd.get('notes', []))}   |   {handle}", font=f_meta, fill=c_warm)
    else:
        # Layered Minimalist Editorial Visual / Moodboard
        img = make_vertical_gradient((w, h), c_light, c_mid)

        # Gallery inner art frame (architectural horizon + sun arch composition) with clean rounded mask
        art_box = [80, 130, w - 80, 820]
        aw = art_box[2] - art_box[0]
        ah = art_box[3] - art_box[1]
        art_canvas = Image.new("RGB", (aw, ah), c_warm)
        adraw = ImageDraw.Draw(art_canvas)
        adraw.pieslice([110, 90, aw - 110, ah + 100], start=180, end=360, fill=c_mid)
        adraw.ellipse([aw // 2 - 110, 130, aw // 2 + 110, 350], fill=c_light)
        adraw.polygon([(0, ah), (0, 490), (300, 410), (660, 520), (aw, 430), (aw, ah)], fill=c_dark)

        mask = Image.new("L", (aw, ah), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, aw, ah], radius=28, fill=255)
        img.paste(art_canvas, (art_box[0], art_box[1]), mask)

        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(art_box, radius=28, outline=c_light, width=6)

        # Top editorial header
        draw.text((84, 70), rd["location_or_tag"], font=f_meta, fill=c_dark)
        hb = draw.textbbox((0, 0), handle, font=f_meta)
        draw.text((w - 84 - (hb[2] - hb[0]), 70), handle, font=f_meta, fill=c_warm)

        # Color palette swatches strip
        swatch_y = 855
        draw.text((84, swatch_y + 12), "FEED PALETTE", font=f_meta, fill=c_dark)
        sx = 310
        for hex_c in palette_hex:
            draw.rounded_rectangle([sx, swatch_y, sx + 54, swatch_y + 48], radius=12, fill=hex_to_rgb(hex_c), outline=c_dark, width=1)
            sx += 70

        # Title + Subtitle
        y_end = draw_wrapped_text(draw, (84, 940), rd["title"], f_title, c_dark, w - 168, line_spacing=12)
        draw_wrapped_text(draw, (84, y_end + 18), rd["subtitle"], f_sub, c_dark, w - 168, line_spacing=12)

        # Style notes pills along bottom
        nx = 84
        for note in rd.get("notes", []):
            nb = draw.textbbox((0, 0), note, font=f_chip)
            nw = (nb[2] - nb[0]) + 40
            if nx + nw < w - 84:
                draw.rounded_rectangle([nx, 1225, nx + nw, 1278], radius=24, fill=c_dark)
                draw.text((nx + 20, 1239), note, font=f_chip, fill=c_light)
                nx += nw + 16

    out_path = os.path.join(DIR, post["image_files"][0])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, quality=95)
    return [out_path]


# ---------------------------------------------------------------------------
# UNIFIED ENTRYPOINT
# ---------------------------------------------------------------------------

def render_post_images(post: dict, handle: str = DEFAULT_HANDLE, force: bool = False) -> list[str]:
    expected = [os.path.join(DIR, rel) for rel in post["image_files"]]
    if not force and all(os.path.exists(p) for p in expected):
        return expected

    pk = post["pillar_key"]
    if pk == "educational_carousel":
        return render_carousel(post, handle=handle)
    if pk == "quotes_motivation":
        return render_quote(post, handle=handle)
    if pk == "memes_humor":
        return render_meme(post, handle=handle)
    if pk == "fashion_travel_aesthetic":
        return render_aesthetic(post, handle=handle)
    raise ValueError(f"Unknown pillar_key: {pk}")


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Pre-render Instagram images for scheduled days.")
    parser.add_argument("--days", type=int, default=2, help="Number of days from start to pre-render (default: 2 = 16 posts)")
    parser.add_argument("--force", action="store_true", help="Re-render existing images")
    args = parser.parse_args()

    db_path = os.path.join(DIR, "posts_database.json")
    with open(db_path, "r", encoding="utf-8") as f:
        posts = json.load(f)

    rendered_count = 0
    for p in posts:
        if p["day_number"] <= args.days:
            paths = render_post_images(p, force=args.force)
            rendered_count += len(paths)
    print(f"Rendered {rendered_count} image files for the first {args.days} day(s).")
