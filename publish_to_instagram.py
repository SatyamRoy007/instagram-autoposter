"""
Instagram Auto-Poster Script
----------------------------
Publishes 8 scheduled posts daily across 4 pillars:
  - Morning batch (09:00 AM): 4 posts (1 Carousel, 1 Quote, 1 Meme, 1 Aesthetic)
  - Evening batch (05:30 PM): 4 posts (1 Carousel, 1 Quote, 1 Meme, 1 Aesthetic)

Reads credentials from credentials.json (or env vars).
Generates visual assets on-demand via render_images.py.
Serves local PNGs via PublicImageSession (cloudflared / cloudinary / imgbb).
Tracks published IDs in published_history.json and logs to posting_log.txt.
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

from image_host import PublicImageSession
from render_images import DEFAULT_HANDLE, render_post_images

DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_FILE = os.path.join(DIR, "posts_database.json")
CREDS_FILE = os.path.join(DIR, "credentials.json")
HISTORY_FILE = os.path.join(DIR, "published_history.json")
LOG_FILE = os.path.join(DIR, "posting_log.txt")

DEFAULT_API_BASE = "https://graph.facebook.com/v21.0"
IST = timezone(timedelta(hours=5, minutes=30))


def log(msg: str):
    timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")
    formatted = f"[{timestamp}] {msg}"
    print(formatted)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
    except Exception:
        pass


def load_credentials() -> dict:
    creds = {}
    if os.path.exists(CREDS_FILE):
        try:
            with open(CREDS_FILE, "r", encoding="utf-8") as f:
                creds = json.load(f)
        except Exception as e:
            log(f"Warning loading credentials.json: {e}")

    creds["access_token"] = os.environ.get("IG_ACCESS_TOKEN") or creds.get("access_token", "")
    creds["ig_user_id"] = os.environ.get("IG_USER_ID") or creds.get("ig_user_id", "")
    creds["ig_handle"] = os.environ.get("IG_HANDLE") or creds.get("ig_handle") or DEFAULT_HANDLE
    creds["api_base"] = (creds.get("api_base") or DEFAULT_API_BASE).rstrip("/")
    creds["cloudinary_cloud_name"] = os.environ.get("CLOUDINARY_CLOUD_NAME") or creds.get("cloudinary_cloud_name", "")
    creds["cloudinary_upload_preset"] = os.environ.get("CLOUDINARY_UPLOAD_PRESET") or creds.get("cloudinary_upload_preset", "")
    creds["imgbb_api_key"] = os.environ.get("IMGBB_API_KEY") or creds.get("imgbb_api_key", "")
    if os.environ.get("IG_IMAGE_HOST"):
        creds["image_host"] = os.environ["IG_IMAGE_HOST"]
    elif creds["cloudinary_cloud_name"] and creds["cloudinary_upload_preset"]:
        creds["image_host"] = "cloudinary"
    elif creds["imgbb_api_key"]:
        creds["image_host"] = "imgbb"
    return creds


def load_history() -> list:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_history(record: dict):
    history = load_history()
    history.append(record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def load_posts() -> list:
    with open(DATABASE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _current_ist_slot(now_ist: datetime) -> int:
    # 8 daily slots (IST): 09:00, 11:00, 13:00, 15:00, 17:30, 19:00, 20:30, 22:00
    minutes = now_ist.hour * 60 + now_ist.minute
    cutoffs = [
        (1, 10 * 60),       # before 10:00 -> Slot 1 (09:00 AM)
        (2, 12 * 60),       # 10:00..11:59 -> Slot 2 (11:00 AM)
        (3, 14 * 60),       # 12:00..13:59 -> Slot 3 (01:00 PM)
        (4, 16 * 60 + 15),  # 14:00..16:14 -> Slot 4 (03:00 PM)
        (5, 18 * 60 + 15),  # 16:15..18:14 -> Slot 5 (05:30 PM)
        (6, 19 * 60 + 45),  # 18:15..19:44 -> Slot 6 (07:00 PM)
        (7, 21 * 60 + 15),  # 19:45..21:14 -> Slot 7 (08:30 PM)
        (8, 24 * 60),       # 21:15..23:59 -> Slot 8 (10:00 PM)
    ]
    for slot_num, cutoff in cutoffs:
        if minutes < cutoff:
            return slot_num
    return 8


def select_batch_posts(slot_override: int | None = None, post_id: str | None = None, limit: int = 1) -> list:
    posts = load_posts()
    history = load_history()
    published_ids = {h["id"] for h in history}

    if post_id:
        for p in posts:
            if p["id"] == post_id:
                return [p]
        return []

    now_ist = datetime.now(IST)
    today_str = now_ist.strftime("%Y-%m-%d")
    target_slot = slot_override if slot_override is not None else _current_ist_slot(now_ist)

    # Priority 1: Today's matching time slot (if unposted)
    today_matches = [
        p for p in posts
        if p["id"] not in published_ids and p["date"] == today_str and p.get("slot_num") == target_slot
    ]
    if today_matches:
        return today_matches[:limit]

    # Priority 2: Next sequential unposted post (guarantees 2,920 posts finish cleanly even after missed cron)
    remaining = [p for p in posts if p["id"] not in published_ids]
    return remaining[:limit]


def wait_for_container(api_base: str, container_id: str, access_token: str, timeout_sec: int = 90):
    deadline = time.time() + timeout_sec
    url = f"{api_base}/{container_id}"
    while time.time() < deadline:
        resp = requests.get(
            url,
            params={"fields": "status_code,status", "access_token": access_token},
            timeout=20,
        )
        data = resp.json()
        status = data.get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Container {container_id} failed: {json.dumps(data)}")
        time.sleep(3)
    raise TimeoutError(f"Timed out waiting for Instagram media container {container_id} to finish processing.")


def publish_single_image(api_base: str, ig_user_id: str, access_token: str, image_url: str, caption: str, alt_text: str = "") -> dict:
    # Step 1: Create media container (include alt_text when supported, fallback safely)
    payload = {
        "image_url": image_url,
        "caption": caption,
        "access_token": access_token,
    }
    if alt_text:
        payload["alt_text"] = alt_text[:1000]

    create_resp = requests.post(f"{api_base}/{ig_user_id}/media", data=payload, timeout=30)
    create_data = create_resp.json()
    if (not create_resp.ok or "id" not in create_data) and "alt_text" in payload:
        payload.pop("alt_text", None)
        create_resp = requests.post(f"{api_base}/{ig_user_id}/media", data=payload, timeout=30)
        create_data = create_resp.json()

    if not create_resp.ok or "id" not in create_data:
        raise RuntimeError(f"Media container creation failed: {json.dumps(create_data)}")

    creation_id = create_data["id"]
    wait_for_container(api_base, creation_id, access_token)

    # Step 2: Publish container
    pub_resp = requests.post(
        f"{api_base}/{ig_user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": access_token},
        timeout=30,
    )
    pub_data = pub_resp.json()
    if not pub_resp.ok or "id" not in pub_data:
        raise RuntimeError(f"Media publish failed: {json.dumps(pub_data)}")
    return pub_data


def publish_carousel(api_base: str, ig_user_id: str, access_token: str, image_urls: list[str], caption: str) -> dict:
    child_ids = []
    for idx, url in enumerate(image_urls, 1):
        resp = requests.post(
            f"{api_base}/{ig_user_id}/media",
            data={
                "image_url": url,
                "is_carousel_item": "true",
                "access_token": access_token,
            },
            timeout=30,
        )
        data = resp.json()
        if not resp.ok or "id" not in data:
            raise RuntimeError(f"Carousel slide {idx} container failed: {json.dumps(data)}")
        child_id = data["id"]
        wait_for_container(api_base, child_id, access_token)
        child_ids.append(child_id)

    parent_resp = requests.post(
        f"{api_base}/{ig_user_id}/media",
        data={
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": caption,
            "access_token": access_token,
        },
        timeout=30,
    )
    parent_data = parent_resp.json()
    if not parent_resp.ok or "id" not in parent_data:
        raise RuntimeError(f"Carousel parent container failed: {json.dumps(parent_data)}")

    carousel_id = parent_data["id"]
    wait_for_container(api_base, carousel_id, access_token)

    pub_resp = requests.post(
        f"{api_base}/{ig_user_id}/media_publish",
        data={"creation_id": carousel_id, "access_token": access_token},
        timeout=30,
    )
    pub_data = pub_resp.json()
    if not pub_resp.ok or "id" not in pub_data:
        raise RuntimeError(f"Carousel publish failed: {json.dumps(pub_data)}")
    return pub_data


def main():
    parser = argparse.ArgumentParser(description="Instagram 8-Posts/Day Auto-Poster (2,920 Posts / 1 Year)")
    parser.add_argument("--dry-run", action="store_true", help="Render images and simulate without posting")
    parser.add_argument("--slot", type=int, choices=range(1, 9), help="Force slot 1..8")
    parser.add_argument("--post-id", type=str, help="Publish one specific post ID")
    parser.add_argument("--limit", type=int, default=1, help="Posts per run (default: 1 for staggered 8x/day runs)")
    args = parser.parse_args()

    creds = load_credentials()
    batch = select_batch_posts(slot_override=args.slot, post_id=args.post_id, limit=args.limit)

    if not batch:
        log("All scheduled Instagram posts have been published (or post ID not found)!")
        return

    log("=" * 68)
    log(f"Starting Instagram Batch: {len(batch)} post(s) | Slot: {batch[0]['slot']} | Day {batch[0]['day_number']}")

    rendered_map: dict[str, list[str]] = {}
    for post in batch:
        local_paths = render_post_images(post, handle=creds["ig_handle"])
        rendered_map[post["id"]] = local_paths
        log("-" * 55)
        log(f"[{post['pillar']}] ID={post['id']} | Type={post['media_type']} | Slides={len(local_paths)}")
        log(f"Topic: {post['topic']}")
        log(f"Files: {', '.join(os.path.basename(p) for p in local_paths)}")
        log(f"Caption preview: {post['caption'][:140].replace(chr(10), ' ')}...")

    if args.dry_run:
        log("-" * 55)
        log("[DRY RUN] Rendered all visuals and verified batch without publishing.")
        return

    if not creds["access_token"] or not creds["ig_user_id"]:
        log("[SETUP REQUIRED] Missing 'access_token' or 'ig_user_id' in credentials.json. Run auth_helper.py first.")
        sys.exit(1)

    had_error = False
    with PublicImageSession(creds) as host:
        for i, post in enumerate(batch):
            local_paths = rendered_map[post["id"]]
            public_urls = [host.get_url(p) for p in local_paths]
            log(f"Publishing {post['id']} ({post['media_type']}) via {host.mode}...")

            try:
                if post["media_type"] == "CAROUSEL":
                    res = publish_carousel(
                        creds["api_base"],
                        creds["ig_user_id"],
                        creds["access_token"],
                        public_urls,
                        post["caption"],
                    )
                else:
                    res = publish_single_image(
                        creds["api_base"],
                        creds["ig_user_id"],
                        creds["access_token"],
                        public_urls[0],
                        post["caption"],
                        alt_text=post.get("alt_text", ""),
                    )

                log(f"Published live to Instagram! Media ID: {res.get('id')}")
                save_history({
                    "id": post["id"],
                    "published_at": datetime.now(IST).isoformat(),
                    "ig_user_id": creds["ig_user_id"],
                    "pillar": post["pillar"],
                    "media_type": post["media_type"],
                    "topic": post["topic"],
                    "slot": post["slot"],
                    "response": res,
                })
            except Exception as exc:
                had_error = True
                log(f"Failed to publish {post['id']}: {exc}")

            if i < len(batch) - 1:
                time.sleep(5)

    if had_error:
        sys.exit(1)


if __name__ == "__main__":
    main()
