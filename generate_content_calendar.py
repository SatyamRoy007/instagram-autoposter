"""
Instagram Content Calendar Generator for @ideleo007
--------------------------------------------------
Generates 1 Full Year (365 days x 8 posts/day = 2,920 posts) at 8 distinct daily times (IST):
  Slot 1 - 09:00 AM : Educational Carousels (8 slides)
  Slot 2 - 11:00 AM : Quotes & Motivation
  Slot 3 - 01:00 PM : Memes & Relatable Humor
  Slot 4 - 03:00 PM : Fashion, Travel & Aesthetic
  Slot 5 - 05:30 PM : Educational Carousels (8 slides)
  Slot 6 - 07:00 PM : Quotes & Motivation
  Slot 7 - 08:30 PM : Memes & Relatable Humor
  Slot 8 - 10:00 PM : Fashion, Travel & Aesthetic

Total per topic: 730 posts each (2/day x 365 days) = 2,920 posts.
"""

import argparse
import csv
import json
import os
from datetime import datetime, timedelta, timezone

from content_catalogs import (
    EDUCATIONAL_CAROUSELS,
    FASHION_TRAVEL_AESTHETIC,
    MEMES_HUMOR,
    QUOTES_MOTIVATION,
)

DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(DIR, "posts_database.json")
CSV_FILE = os.path.join(DIR, "schedule_ready.csv")

IST = timezone(timedelta(hours=5, minutes=30))

DAILY_SCHEDULE = [
    (1, "09:00 AM", "09:00", "educational_carousel", "s1"),
    (2, "11:00 AM", "11:00", "quotes_motivation", "s2"),
    (3, "01:00 PM", "13:00", "memes_humor", "s3"),
    (4, "03:00 PM", "15:00", "fashion_travel_aesthetic", "s4"),
    (5, "05:30 PM", "17:30", "educational_carousel", "s5"),
    (6, "07:00 PM", "19:00", "quotes_motivation", "s6"),
    (7, "08:30 PM", "20:30", "memes_humor", "s7"),
    (8, "10:00 PM", "22:00", "fashion_travel_aesthetic", "s8"),
]


def build_carousel_post(item: dict, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    bullets = "\n".join(f"{i}. {title}: {body}" for i, (title, body) in enumerate(item["slides"], 1))
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"{item['hook']}\n\n"
        f"{bullets}\n\n"
        f"Which point hit closest (1–5)? Drop it below 👇\n\n"
        f"👉 {item['cta']}\n\n"
        f"{item['hashtags']}"
    )
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "educational_carousel",
        "pillar": "Educational Carousels",
        "subtopic": item["subtopic"],
        "media_type": "CAROUSEL",
        "topic": item["title"] if edition == 1 else f"{item['title']} (Vol. {edition})",
        "caption": caption,
        "hashtags": item["hashtags"],
        "alt_text": item["alt_text"],
        "render_data": {
            "accent": item["accent"],
            "subtopic": item["subtopic"],
            "title": item["title"],
            "hook": item["hook"],
            "slides": item["slides"],
            "cta": item["cta"],
            "edition": edition,
        },
        "image_files": [f"images/{post_id}_slide_{i}.png" for i in range(1, 9)],
    }


def build_quote_post(item: dict, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    themes = ["warm_paper", "midnight_gold", "sage_linen", "terracotta"]
    theme = item["theme"] if edition == 1 else themes[(themes.index(item["theme"]) + edition - 1) % len(themes)]
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"\"{item['quote']}\"\n\n"
        f"{item['sub_caption']}\n\n"
        f"Save this for tough days & follow @ideleo007 for daily clarity.\n\n"
        f"{item['hashtags']}"
    )
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "quotes_motivation",
        "pillar": "Quotes & Motivation",
        "subtopic": item["subtopic"],
        "media_type": "IMAGE",
        "topic": f"{item['subtopic']}: {item['quote'][:58]}...",
        "caption": caption,
        "hashtags": item["hashtags"],
        "alt_text": item["alt_text"],
        "render_data": {
            "subtopic": item["subtopic"],
            "theme": theme,
            "quote": item["quote"],
            "author": item["author"],
            "sub_caption": item["sub_caption"],
            "edition": edition,
        },
        "image_files": [f"images/{post_id}.png"],
    }


def build_meme_post(item: dict, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"{item['caption']}\n\n"
        f"Send to 1 friend who needs to see this & follow @ideleo007 for daily laughs.\n\n"
        f"{item['hashtags']}"
    )
    title_preview = item.get("top_text") or f"{item.get('left_label', '')} vs {item.get('right_label', '')}"
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "memes_humor",
        "pillar": "Memes & Relatable Humor",
        "subtopic": item["subtopic"],
        "media_type": "IMAGE",
        "topic": f"{item['subtopic']}: {title_preview[:56]}",
        "caption": caption,
        "hashtags": item["hashtags"],
        "alt_text": item["alt_text"],
        "render_data": {
            **item,
            "edition": edition,
        },
        "image_files": [f"images/{post_id}.png"],
    }


def build_aesthetic_post(item: dict, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"{item['caption']}\n\n"
        f"Feed Palette: {' • '.join(item['notes'])}\n"
        f"Save this inspo & follow @ideleo007 for cohesive daily aesthetics.\n\n"
        f"{item['hashtags']}"
    )
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "fashion_travel_aesthetic",
        "pillar": "Fashion, Travel & Aesthetic",
        "subtopic": item["subtopic"],
        "media_type": "IMAGE",
        "topic": item["title"] if edition == 1 else f"{item['title']} (Edit {edition})",
        "caption": caption,
        "hashtags": item["hashtags"],
        "alt_text": item["alt_text"],
        "render_data": {
            **item,
            "edition": edition,
        },
        "image_files": [f"images/{post_id}.png"],
    }


def generate_calendar(start_date_str: str, total_days: int) -> list:
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    posts = []
    indices = {
        "educational_carousel": 0,
        "quotes_motivation": 0,
        "memes_humor": 0,
        "fashion_travel_aesthetic": 0,
    }

    for day_idx in range(total_days):
        cur_date = start_date + timedelta(days=day_idx)
        date_str = cur_date.strftime("%Y-%m-%d")
        day_num = day_idx + 1

        for slot_num, time_str, time_24, pillar_key, code in DAILY_SCHEDULE:
            idx = indices[pillar_key]
            post_id = f"ig_d{day_num:03d}_{code}"

            if pillar_key == "educational_carousel":
                item = EDUCATIONAL_CAROUSELS[idx % len(EDUCATIONAL_CAROUSELS)]
                ed = (idx // len(EDUCATIONAL_CAROUSELS)) + 1
                posts.append(build_carousel_post(item, post_id, day_num, date_str, slot_num, time_str, time_24, ed))
            elif pillar_key == "quotes_motivation":
                item = QUOTES_MOTIVATION[idx % len(QUOTES_MOTIVATION)]
                ed = (idx // len(QUOTES_MOTIVATION)) + 1
                posts.append(build_quote_post(item, post_id, day_num, date_str, slot_num, time_str, time_24, ed))
            elif pillar_key == "memes_humor":
                item = MEMES_HUMOR[idx % len(MEMES_HUMOR)]
                ed = (idx // len(MEMES_HUMOR)) + 1
                posts.append(build_meme_post(item, post_id, day_num, date_str, slot_num, time_str, time_24, ed))
            else:
                item = FASHION_TRAVEL_AESTHETIC[idx % len(FASHION_TRAVEL_AESTHETIC)]
                ed = (idx // len(FASHION_TRAVEL_AESTHETIC)) + 1
                posts.append(build_aesthetic_post(item, post_id, day_num, date_str, slot_num, time_str, time_24, ed))

            indices[pillar_key] += 1

    return posts


def main():
    parser = argparse.ArgumentParser(description="Generate 1-Year Instagram 8-posts/day SEO content calendar.")
    parser.add_argument("--days", type=int, default=365, help="Number of days to generate (default: 365 = 2,920 posts)")
    parser.add_argument("--start-date", type=str, default=datetime.now(IST).strftime("%Y-%m-%d"), help="YYYY-MM-DD")
    args = parser.parse_args()

    posts = generate_calendar(args.start_date, args.days)

    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, indent=2, ensure_ascii=False)

    with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Day", "Date", "Slot", "Time", "Pillar", "Subtopic", "MediaType", "Topic", "Caption", "AltText", "ImageFiles"])
        for p in posts:
            writer.writerow([
                p["id"], p["day_number"], p["date"], p["slot_num"], p["time"],
                p["pillar"], p["subtopic"], p["media_type"], p["topic"],
                p["caption"], p.get("alt_text", ""), ";".join(p["image_files"])
            ])

    print(f"Generated {len(posts)} SEO-optimized Instagram posts ({args.days} days x 8 distinct times/day) for @ideleo007.")


if __name__ == "__main__":
    main()
