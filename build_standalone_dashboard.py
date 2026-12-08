"""
Builds standalone interactive dashboard.html for the Instagram Auto-Poster.
Supports filtering by all 4 content pillars, Morning/Evening slot, Live/Queued,
day jumping, carousel slide previewing, and 1-click caption copy.
"""

import json
import os

DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(DIR, "posts_database.json")
HISTORY_FILE = os.path.join(DIR, "published_history.json")
DASHBOARD_FILE = os.path.join(DIR, "dashboard.html")

with open(DB_FILE, "r", encoding="utf-8") as f:
    posts = json.load(f)

history = []
if os.path.exists(HISTORY_FILE):
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
    except Exception:
        history = []

total_days = max((p["day_number"] for p in posts), default=0)
posts_json_str = json.dumps(posts, ensure_ascii=False)
history_json_str = json.dumps(history, ensure_ascii=False)

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Instagram Automation Hub ({total_days} Days / {len(posts)} Posts • 8/Day)</title>
  <style>
    :root {{
      --ig-grad: linear-gradient(45deg, #f09433 0%, #e6683c 25%, #dc2743 50%, #cc2366 75%, #bc1888 100%);
      --primary: #e1306c;
      --bg: #fafafa;
      --card-bg: #ffffff;
      --text: #1c1e21;
      --subtext: #65676b;
      --border: #dbdbdb;
      --success: #0f7b4c;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ background: var(--bg); color: var(--text); padding: 24px; }}
    header {{ background: var(--card-bg); padding: 24px; border-radius: 16px; border: 1px solid var(--border); margin-bottom: 24px; box-shadow: 0 2px 10px rgba(0,0,0,0.04); position: sticky; top: 12px; z-index: 100; }}
    h1 {{ font-size: 23px; margin-bottom: 6px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
    .ig-badge {{ background: var(--ig-grad); color: white; padding: 4px 12px; border-radius: 10px; font-size: 14px; font-weight: 700; }}
    .status-badge {{ background: #e8f5e9; color: var(--success); font-weight: 600; padding: 4px 12px; border-radius: 16px; font-size: 13px; }}
    .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 14px; margin-top: 16px; }}
    .stat-card {{ background: #f8f9fb; border: 1px solid var(--border); padding: 14px; border-radius: 10px; }}
    .stat-card .num {{ font-size: 22px; font-weight: 700; color: var(--primary); }}
    .stat-card .lbl {{ font-size: 12px; color: var(--subtext); margin-top: 2px; }}
    .controls {{ display: flex; gap: 8px; margin-top: 18px; flex-wrap: wrap; align-items: center; }}
    .filter-btn {{ background: white; border: 1px solid var(--border); padding: 6px 14px; border-radius: 20px; font-size: 13px; cursor: pointer; transition: 0.15s; }}
    .filter-btn:hover {{ border-color: var(--primary); }}
    .filter-btn.active {{ background: var(--ig-grad); color: white; border-color: transparent; font-weight: 600; }}
    .search-input {{ padding: 6px 14px; border-radius: 20px; border: 1px solid var(--border); font-size: 13px; width: 220px; outline: none; }}
    .day-selector {{ padding: 6px 12px; border-radius: 20px; border: 1px solid var(--border); font-size: 13px; outline: none; background: white; }}
    .counter-info {{ font-size: 13px; font-weight: 600; color: var(--subtext); margin-left: auto; }}
    .posts-container {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(390px, 1fr)); gap: 20px; }}
    .post-card {{ background: var(--card-bg); border-radius: 14px; border: 1px solid var(--border); padding: 18px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }}
    .post-card.published {{ border-top: 4px solid var(--success); }}
    .post-card.queued {{ border-top: 4px solid var(--primary); }}
    .card-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 10px; }}
    .slot-pill {{ font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 12px; display: inline-block; }}
    .slot-morning {{ background: #fff3e0; color: #d84315; }}
    .slot-evening {{ background: #ede7f6; color: #4527a0; }}
    .pillar-tag {{ font-size: 11px; background: #fce4ec; color: #ad1457; padding: 3px 9px; border-radius: 6px; font-weight: 600; margin-top: 6px; display: inline-block; }}
    .type-badge {{ font-size: 11px; background: #e3f2fd; color: #1565c0; padding: 3px 8px; border-radius: 6px; font-weight: 600; margin-left: 4px; }}
    .preview-box {{ position: relative; background: #f2f2f2; border-radius: 10px; overflow: hidden; margin: 10px 0; min-height: 220px; display: flex; align-items: center; justify-content: center; border: 1px solid #eaeaea; }}
    .preview-box img {{ width: 100%; max-height: 360px; object-fit: contain; display: block; }}
    .preview-placeholder {{ font-size: 12px; color: var(--subtext); padding: 24px; text-align: center; }}
    .slide-nav {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; font-size: 12px; color: var(--subtext); }}
    .slide-btn {{ background: #f1f3f5; border: 1px solid #d0d7de; padding: 3px 10px; border-radius: 12px; cursor: pointer; font-size: 12px; }}
    .post-body {{ font-size: 13px; line-height: 1.48; white-space: pre-wrap; background: #fafafa; border: 1px solid #efefef; border-radius: 8px; padding: 12px; max-height: 185px; overflow-y: auto; margin-bottom: 12px; color: #333; }}
    .card-footer {{ display: flex; gap: 8px; justify-content: space-between; align-items: center; }}
    .btn {{ background: var(--ig-grad); color: white; border: none; padding: 7px 14px; border-radius: 18px; font-weight: 600; cursor: pointer; font-size: 12px; text-decoration: none; }}
    .btn-secondary {{ background: white; color: var(--primary); border: 1px solid var(--primary); }}
  </style>
</head>
<body>
  <header>
    <h1>
      <span class="ig-badge">@IDELEO007 INSTAGRAM HUB</span>
      <span>1-Year Auto-Poster ({total_days} Days / {len(posts)} Posts)</span>
      <span class="status-badge">8 Staggered Times Daily (IST)</span>
    </h1>
    <p style="color: var(--subtext); font-size: 14px;">
      2x Educational Carousels • 2x Quotes &amp; Motivation • 2x Memes &amp; Humor • 2x Fashion, Travel &amp; Aesthetic daily
    </p>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="num">{len(posts)}</div>
        <div class="lbl">1-Year Total ({total_days} Days)</div>
      </div>
      <div class="stat-card">
        <div class="num" style="color: var(--success);">{len(history)}</div>
        <div class="lbl">Published Live</div>
      </div>
      <div class="stat-card">
        <div class="num">{len(posts) - len(history)}</div>
        <div class="lbl">Remaining in Queue</div>
      </div>
      <div class="stat-card">
        <div class="num" style="color: #833ab4;">8 / day</div>
        <div class="lbl">09:00 to 22:00 IST</div>
      </div>
    </div>

    <div class="controls">
      <button class="filter-btn active" onclick="filterPosts('All', this)">All ({len(posts)})</button>
      <button class="filter-btn" onclick="filterPosts('LIVE', this)">Live ({len(history)})</button>
      <button class="filter-btn" onclick="filterPosts('QUEUED', this)">Queued ({len(posts) - len(history)})</button>
      <button class="filter-btn" onclick="filterPosts('Daytime', this)">Daytime (09:00–15:00)</button>
      <button class="filter-btn" onclick="filterPosts('Evening', this)">Evening (17:30–22:00)</button>
      <button class="filter-btn" onclick="filterPosts('educational_carousel', this)">Carousels</button>
      <button class="filter-btn" onclick="filterPosts('quotes_motivation', this)">Quotes</button>
      <button class="filter-btn" onclick="filterPosts('memes_humor', this)">Memes</button>
      <button class="filter-btn" onclick="filterPosts('fashion_travel_aesthetic', this)">Fashion &amp; Travel</button>

      <input type="text" id="searchInput" class="search-input" placeholder="Search topic, caption, date..." oninput="applyFilterAndSearch()" />
      <select class="day-selector" id="dayJump" onchange="jumpToDay(this.value)">
        <option value="">Jump to Day...</option>
      </select>
      <span class="counter-info" id="showingCount">Showing 0 posts</span>
    </div>
  </header>

  <div class="posts-container" id="postsContainer"></div>

  <script>
    const allPosts = {posts_json_str};
    const historyList = {history_json_str};
    const historyMap = new Set(historyList.map(h => h.id));
    const slideState = {{}};
    let currentFilter = 'All';
    let renderLimit = 48;
    let currentFiltered = allPosts;

    document.addEventListener("DOMContentLoaded", () => {{
      const daySelect = document.getElementById('dayJump');
      for (let i = 1; i <= {total_days}; i++) {{
        const opt = document.createElement('option');
        opt.value = i;
        const firstForDay = allPosts.find(p => p.day_number === i);
        opt.textContent = `Day ${{i}} (${{firstForDay ? firstForDay.date : ''}})`;
        daySelect.appendChild(opt);
      }}
      applyFilterAndSearch();
    }});

    function renderPosts(posts) {{
      const container = document.getElementById('postsContainer');
      const visible = posts.slice(0, renderLimit);
      document.getElementById('showingCount').textContent = `Showing ${{visible.length}} of ${{posts.length}} matching posts`;

      if (posts.length === 0) {{
        container.innerHTML = "<p style='padding:20px;color:var(--subtext);'>No posts match your filter.</p>";
        return;
      }}

      let html = visible.map(p => {{
        const isLive = historyMap.has(p.id);
        const isMorning = (p.slot_num || 1) <= 4;
        const pillClass = isMorning ? 'slot-morning' : 'slot-evening';
        const cardClass = isLive ? 'published' : 'queued';
        const slides = p.image_files || [];
        const sIdx = slideState[p.id] || 0;
        const activeImg = slides[sIdx] || '';

        return `
          <div class="post-card ${{cardClass}}" id="card_${{p.id}}">
            <div>
              <div class="card-header">
                <div>
                  <span class="slot-pill ${{pillClass}}">${{p.date}} • ${{p.time}}</span>
                  <div>
                    <span class="pillar-tag">${{p.pillar}}</span>
                    <span class="type-badge">${{p.media_type}}${{slides.length > 1 ? ` (${{slides.length}} slides)` : ''}}</span>
                  </div>
                </div>
                <strong style="font-size:12px;color:var(--subtext);">Day ${{p.day_number}}</strong>
              </div>
              <h3 style="font-size:15px;margin:6px 0;">${{escapeHtml(p.topic)}}</h3>

              ${{slides.length > 1 ? `
                <div class="slide-nav">
                  <button class="slide-btn" onclick="stepSlide('${{p.id}}', -1)">← Prev</button>
                  <span id="lbl_${{p.id}}">Slide ${{sIdx + 1}} / ${{slides.length}}</span>
                  <button class="slide-btn" onclick="stepSlide('${{p.id}}', 1)">Next →</button>
                </div>
              ` : ''}}

              <div class="preview-box">
                <img id="img_${{p.id}}" src="${{activeImg}}" alt="${{escapeHtml(p.topic)}}"
                     onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';" />
                <div class="preview-placeholder" style="display:none;flex-direction:column;gap:8px;width:100%;height:100%;padding:20px;text-align:left;background:linear-gradient(135deg,#181c28,#262d40);color:#f8fafc;">
                  <span style="font-size:11px;font-weight:700;color:#f59e0b;letter-spacing:0.6px;">${{escapeHtml(p.pillar.toUpperCase())}} • ${{escapeHtml(p.subtopic)}}</span>
                  <strong style="font-size:16px;line-height:1.3;">${{escapeHtml(p.topic)}}</strong>
                  <span style="font-size:12px;color:#cbd5e1;">${{escapeHtml((p.render_data && (p.render_data.hook || p.render_data.quote || p.render_data.top_text || p.render_data.subtitle)) || '')}}</span>
                  <span style="font-size:11px;color:#94a3b8;margin-top:auto;">Renders PNG automatically on publish • or run: <code>python render_images.py --days ${{p.day_number}}</code></span>
                </div>
              </div>

              <div class="post-body">${{escapeHtml(p.caption)}}</div>
              ${{p.alt_text ? `<div style="font-size:11px;color:var(--subtext);background:#f5f6f8;border:1px dashed #dcdcdc;border-radius:6px;padding:8px;margin-bottom:10px;"><strong>ALT:</strong> ${{escapeHtml(p.alt_text)}}</div>` : ''}}
            </div>
            <div class="card-footer">
              <span style="font-size:11px;font-weight:700;color:${{isLive ? 'var(--success)' : '#0369a1'}};">
                ${{isLive ? 'PUBLISHED LIVE' : 'QUEUED'}}
              </span>
              <div style="display:flex;gap:6px;">
                ${{p.alt_text ? `<button class="btn btn-secondary" onclick="copyAlt('${{p.id}}')">Copy Alt</button>` : ''}}
                <button class="btn btn-secondary" onclick="copyPost('${{p.id}}')">Copy Caption</button>
              </div>
            </div>
          </div>
        `;
      }}).join('');

      if (posts.length > renderLimit) {{
        html += `<div style="grid-column:1/-1;text-align:center;padding:16px;">
          <button class="btn" onclick="loadMore()">Load More (+48)</button>
        </div>`;
      }}
      container.innerHTML = html;
    }}

    function loadMore() {{
      renderLimit += 48;
      renderPosts(currentFiltered);
    }}

    function stepSlide(postId, delta) {{
      const post = allPosts.find(p => p.id === postId);
      if (!post || !post.image_files.length) return;
      const total = post.image_files.length;
      const next = ((slideState[postId] || 0) + delta + total) % total;
      slideState[postId] = next;
      const img = document.getElementById(`img_${{postId}}`);
      const lbl = document.getElementById(`lbl_${{postId}}`);
      if (img) {{
        img.style.display = 'block';
        img.nextElementSibling.style.display = 'none';
        img.src = post.image_files[next];
      }}
      if (lbl) lbl.textContent = `Slide ${{next + 1}} / ${{total}}`;
    }}

    function filterPosts(type, btn) {{
      currentFilter = type;
      renderLimit = 48;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      applyFilterAndSearch();
    }}

    function jumpToDay(dayNum) {{
      if (!dayNum) return;
      const num = parseInt(dayNum, 10);
      renderLimit = Math.max(renderLimit, num * 8);
      currentFilter = 'All';
      document.querySelectorAll('.filter-btn').forEach((b, idx) => b.classList.toggle('active', idx === 0));
      applyFilterAndSearch();
      setTimeout(() => {{
        const target = allPosts.find(p => p.day_number === num);
        if (target) {{
          const card = document.getElementById(`card_${{target.id}}`);
          if (card) card.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        }}
      }}, 60);
    }}

    function applyFilterAndSearch() {{
      const q = document.getElementById('searchInput').value.toLowerCase();
      let filtered = allPosts;

      if (currentFilter === 'LIVE') {{
        filtered = filtered.filter(p => historyMap.has(p.id));
      }} else if (currentFilter === 'QUEUED') {{
        filtered = filtered.filter(p => !historyMap.has(p.id));
      }} else if (currentFilter === 'Daytime') {{
        filtered = filtered.filter(p => (p.slot_num || 1) <= 4);
      }} else if (currentFilter === 'Evening') {{
        filtered = filtered.filter(p => (p.slot_num || 1) >= 5);
      }} else if (currentFilter !== 'All') {{
        filtered = filtered.filter(p => p.pillar_key === currentFilter);
      }}

      if (q) {{
        filtered = filtered.filter(p =>
          p.topic.toLowerCase().includes(q) ||
          p.caption.toLowerCase().includes(q) ||
          p.subtopic.toLowerCase().includes(q) ||
          p.date.includes(q)
        );
      }}

      currentFiltered = filtered;
      renderPosts(filtered);
    }}

    function copyPost(id) {{
      const post = allPosts.find(p => p.id === id);
      if (post) {{
        navigator.clipboard.writeText(post.caption).then(() => {{
          alert('Caption copied to clipboard!');
        }});
      }}
    }}

    function copyAlt(id) {{
      const post = allPosts.find(p => p.id === id);
      if (post && post.alt_text) {{
        navigator.clipboard.writeText(post.alt_text).then(() => {{
          alert('Alt text copied to clipboard!');
        }});
      }}
    }}

    function escapeHtml(text) {{
      return (text || '')
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
    }}
  </script>
</body>
</html>
"""

with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Dashboard updated ({len(posts)} posts) at: {DASHBOARD_FILE}")
