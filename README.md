# Instagram Auto-Poster (8 Posts Daily • 2 Per Topic)

Automated Instagram publishing system modeled after `linkedin-poster`, tailored for Instagram's 4 highest-reach visual formats at **09:00 AM** and **05:30 PM** daily (4 posts per batch = **8 posts/day**).

## Daily Posting Cadence (8 Posts / Day)
Every day publishes **2 posts for each of the 4 topics** (1 in the 09:00 AM Morning batch, 1 in the 05:30 PM Evening batch):
1. **Educational Carousels** (`1080x1350`, 6 swipeable slides) — finance tips, study notes, career advice, tech tricks, and "5 mistakes to avoid" lists.
2. **Quotes & Motivation Graphics** (`1080x1350`) — clean Canva-style editorial templates across 4 themes (`warm_paper`, `midnight_gold`, `sage_linen`, `terracotta`).
3. **Memes & Relatable Humor** (`1080x1080`) — punchy `tweet_card`, `two_panel`, and `top_caption` templates about everyday life, work, college, exams, and relationships.
4. **Fashion, Travel & Aesthetic Photography** (`1080x1350`) — cohesive warm-film editorial moodboards, OR drop your own photos into `assets/photos/` (or `assets/photos/outfit_ideas/`, `travel_spots/`, `lifestyle_aesthetic/`) to auto-crop & apply a unified warm film color grade.

## Quick Start
1. **Connect your Instagram Professional account:**
   ```powershell
   python auth_helper.py
   ```
   (Or copy `credentials.example.json` to `credentials.json` and fill in `ig_user_id`, `access_token`, and `ig_handle`.)
2. **Preview & dry-run:**
   ```powershell
   python publish_to_instagram.py --dry-run --slot morning
   python publish_to_instagram.py --dry-run --slot evening
   ```
3. **Open the visual dashboard:**
   Open `dashboard.html` in your browser to inspect rendered slides, filter by topic/slot, and copy captions.
4. **Register daily 09:00 AM & 05:30 PM Windows Task Scheduler jobs:**
   ```powershell
   powershell -ExecutionPolicy Bypass -File setup_scheduler.ps1
   ```
