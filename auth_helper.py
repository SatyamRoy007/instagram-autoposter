"""
Instagram Graph API Authentication & Setup Helper
-------------------------------------------------
Helps you connect your Instagram Professional (Business/Creator) account:
  1. Exchanges a short-lived Meta Graph API token for a 60-day long-lived token
  2. Auto-discovers the linked Instagram Business Account ID (ig_user_id) & @username
  3. Saves everything cleanly to credentials.json

Usage:
  python auth_helper.py            # Interactive setup wizard
  python auth_helper.py --verify   # Verify current credentials.json token
"""

import argparse
import json
import os
import requests

DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_FILE = os.path.join(DIR, "credentials.json")
EXAMPLE_FILE = os.path.join(DIR, "credentials.example.json")
API_BASE = "https://graph.facebook.com/v21.0"


def load_existing() -> dict:
    if os.path.exists(CREDS_FILE):
        with open(CREDS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    if os.path.exists(EXAMPLE_FILE):
        with open(EXAMPLE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def exchange_long_lived_token(app_id: str, app_secret: str, short_token: str) -> str:
    resp = requests.get(
        f"{API_BASE}/oauth/access_token",
        params={
            "grant_type": "fb_exchange_token",
            "client_id": app_id,
            "client_secret": app_secret,
            "fb_exchange_token": short_token,
        },
        timeout=20,
    )
    data = resp.json()
    if not resp.ok or "access_token" not in data:
        raise RuntimeError(f"Token exchange failed: {json.dumps(data)}")
    return data["access_token"]


def discover_ig_account(access_token: str) -> tuple[str, str]:
    resp = requests.get(
        f"{API_BASE}/me/accounts",
        params={
            "fields": "id,name,instagram_business_account{id,username}",
            "access_token": access_token,
        },
        timeout=20,
    )
    data = resp.json()
    if not resp.ok:
        raise RuntimeError(f"Failed fetching Facebook Pages: {json.dumps(data)}")

    for page in data.get("data", []):
        ig = page.get("instagram_business_account")
        if ig and ig.get("id"):
            username = ig.get("username", "")
            handle = f"@{username}" if username else "@instagram"
            return ig["id"], handle

    raise RuntimeError(
        "No linked Instagram Business/Creator account found on your Facebook Pages. "
        "Link your Instagram Professional account to a Facebook Page first."
    )


def verify_credentials():
    creds = load_existing()
    token = creds.get("access_token")
    ig_id = creds.get("ig_user_id")
    api_base = (creds.get("api_base") or API_BASE).rstrip("/")

    if not token or not ig_id:
        print("[ERROR] credentials.json is missing access_token or ig_user_id. Run: python auth_helper.py")
        return

    resp = requests.get(
        f"{api_base}/{ig_id}",
        params={"fields": "id,username,followers_count,media_count", "access_token": token},
        timeout=20,
    )
    data = resp.json()
    if resp.ok and "id" in data:
        print(f"[OK] Connected to @{data.get('username')} (ID: {data.get('id')})")
        print(f"     Followers: {data.get('followers_count', 'N/A')} | Media count: {data.get('media_count', 'N/A')}")
    else:
        print(f"[ERROR] Token verification failed: {json.dumps(data)}")


def interactive_setup(system_user: bool = False):
    print("=" * 68)
    print("INSTAGRAM GRAPH API SETUP WIZARD (@ideleo007)")
    print("=" * 68)
    print("Prerequisites:")
    print("  - Instagram account switched to Business or Creator (linked to a FB Page)")
    print("  - Meta Developer App with permissions:")
    print("    instagram_basic, instagram_content_publish, pages_show_list, pages_read_engagement")
    print()

    creds = load_existing()
    default_app_id = creds.get("app_id") or "40429074176737549"
    app_id = input(f"Meta App ID [{default_app_id}]: ").strip() or default_app_id

    if system_user:
        print("\n[SYSTEM USER MODE] Paste your non-expiring Business System User token.")
        final_token = input("Paste System User Access Token: ").strip()
        if not final_token:
            print("Aborted: no token entered.")
            return
        app_secret = creds.get("app_secret", "")
    else:
        app_secret = input(f"Meta App Secret [{'*' * 6 if creds.get('app_secret') else ''}]: ").strip() or creds.get("app_secret", "")
        short_token = input("Paste User Access Token (or System User Token): ").strip()
        if not short_token:
            print("Aborted: no token entered.")
            return
        final_token = short_token
        if app_id and app_secret:
            try:
                print("Exchanging for 60-day long-lived token (skipped if already non-expiring)...")
                final_token = exchange_long_lived_token(app_id, app_secret, short_token)
                print("[OK] Long-lived token acquired.")
            except Exception as e:
                print(f"[INFO] Keeping original token ({e}).")

    default_ig_id = creds.get("ig_user_id") or "17841455263671828"
    try:
        print("Discovering linked Instagram Business Account...")
        ig_user_id, handle = discover_ig_account(final_token)
    except Exception as e:
        print(f"[INFO] Auto-discovery skipped ({e}); verifying known IG ID {default_ig_id}...")
        r = requests.get(f"{API_BASE}/{default_ig_id}", params={"fields": "id,username", "access_token": final_token}, timeout=20).json()
        if "id" not in r:
            raise RuntimeError(f"Could not access IG account {default_ig_id}: {json.dumps(r)}")
        ig_user_id = r["id"]
        handle = f"@{r.get('username', 'ideleo007')}"

    print(f"[OK] Found {handle} (ig_user_id={ig_user_id})")

    creds.update({
        "app_id": app_id,
        "app_secret": app_secret,
        "access_token": final_token,
        "ig_user_id": ig_user_id,
        "ig_handle": handle,
        "api_base": API_BASE,
        "image_host": creds.get("image_host") or "cloudflared",
    })

    with open(CREDS_FILE, "w", encoding="utf-8") as f:
        json.dump(creds, f, indent=2)
    print(f"\nSaved credentials to {CREDS_FILE}")
    print("Remember to update GitHub Secret IG_ACCESS_TOKEN on SatyamRoy007/instagram-autoposter!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true", help="Verify existing credentials.json")
    parser.add_argument("--system-user", action="store_true", help="Save a non-expiring Meta Business System User token")
    args = parser.parse_args()
    if args.verify:
        verify_credentials()
    else:
        interactive_setup(system_user=args.system_user)
