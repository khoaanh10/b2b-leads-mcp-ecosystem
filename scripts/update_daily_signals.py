#!/usr/bin/env python3
"""24/7 Autonomous Daily B2B Signals Generator for GitHub Pages + RSS Feed.
Runs on GitHub Actions every morning with zero external pip dependencies (Python stdlib only).
Fetches fresh public preview slices and updates docs/live-daily-signals.html & docs/daily-signals.xml.
"""

from __future__ import annotations

import html
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://khoaanh10.github.io/b2b-leads-mcp-ecosystem"
APIFY_PROFILE = "https://apify.com/murmuring_booth"
UA = "b2b-leads-daily-signals/1.0 (+https://github.com/khoaanh10/b2b-leads-mcp-ecosystem)"


def fetch_text(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def fetch_remote_jobs() -> list[dict]:
    out = []
    try:
        data = json.loads(fetch_text("https://remotive.com/api/remote-jobs?limit=8"))
        for j in (data.get("jobs") or [])[:8]:
            out.append({
                "title": j.get("title", ""),
                "org": j.get("company_name", ""),
                "meta": f"{j.get('category', '')} · {j.get('candidate_required_location', 'Remote')}",
                "url": j.get("url", ""),
                "date": str(j.get("publication_date", ""))[:10],
            })
    except Exception:
        pass
    return out


def fetch_hn_launches() -> list[dict]:
    out = []
    try:
        data = json.loads(
            fetch_text("https://hn.algolia.com/api/v1/search_by_date?tags=show_hn&hitsPerPage=8")
        )
        for h in (data.get("hits") or [])[:8]:
            obj_id = h.get("objectID", "")
            out.append({
                "title": h.get("title", ""),
                "org": f"by {h.get('author', 'founder')}",
                "meta": f"{h.get('points', 0)} pts · {h.get('num_comments', 0)} comments",
                "url": h.get("url") or f"https://news.ycombinator.com/item?id={obj_id}",
                "date": str(h.get("created_at", ""))[:10],
            })
    except Exception:
        pass
    return out


def fetch_clinical_trials() -> list[dict]:
    out = []
    try:
        data = json.loads(
            fetch_text(
                "https://clinicaltrials.gov/api/v2/studies?filter.overallStatus=RECRUITING&pageSize=8"
            )
        )
        for s in (data.get("studies") or [])[:8]:
            ps = s.get("protocolSection") or {}
            ident = ps.get("identificationModule") or {}
            spons = (ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}
            design = ps.get("designModule") or {}
            nct = ident.get("nctId", "")
            phases = ", ".join(design.get("phases") or ["N/A"])
            out.append({
                "title": ident.get("briefTitle", nct),
                "org": f"{spons.get('name', 'Sponsor')} ({spons.get('class', 'OTHER')})",
                "meta": f"{nct} · Phase: {phases}",
                "url": f"https://clinicaltrials.gov/study/{nct}",
                "date": (ps.get("statusModule") or {}).get("startDateStruct", {}).get("date", ""),
            })
    except Exception:
        pass
    return out


def fetch_google_news_funding() -> list[dict]:
    out = []
    try:
        xml_txt = fetch_text(
            "https://news.google.com/rss/search?q=startup+funding+series+seed+when:7d&hl=en-US&gl=US&ceid=US:en"
        )
        root = ET.fromstring(xml_txt)
        for item in root.findall("./channel/item")[:8]:
            raw_title = (item.findtext("title") or "").strip()
            src = item.find("source")
            pub = src.text.strip() if src is not None and src.text else "News"
            if raw_title.endswith(f" - {pub}"):
                raw_title = raw_title[: -(len(pub) + 3)]
            out.append({
                "title": raw_title,
                "org": pub,
                "meta": (item.findtext("pubDate") or "")[:16],
                "url": (item.findtext("link") or "").strip(),
                "date": (item.findtext("pubDate") or "")[:16],
            })
    except Exception:
        pass
    return out


def render_section(heading: str, badge: str, actor_slug: str, price: str, rows: list[dict]) -> str:
    items_html = []
    for r in rows:
        t = html.escape(r["title"][:120])
        org = html.escape(r["org"][:80])
        meta = html.escape(r["meta"][:90])
        u = html.escape(r["url"])
        items_html.append(
            f"""<tr>
              <td><a href="{u}" target="_blank" rel="noopener noreferrer">{t}</a></td>
              <td>{org}</td>
              <td><span class="badge">{meta}</span></td>
            </tr>"""
        )
    if not items_html:
        items_html.append('<tr><td colspan="3">Refreshing on next scheduled run...</td></tr>')
    return f"""
    <section class="panel" style="margin-bottom:24px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:12px;">
        <div>
          <span class="badge">{html.escape(badge)}</span>
          <h2 style="margin:6px 0 0;">{html.escape(heading)}</h2>
        </div>
        <a class="btn btn-primary" href="{APIFY_PROFILE}/{actor_slug}" target="_blank" rel="noopener noreferrer">
          Unlock Full API ({html.escape(price)}/1k) &rarr;
        </a>
      </div>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Signal / Title</th><th>Organization / Source</th><th>Metadata</th></tr></thead>
          <tbody>{''.join(items_html)}</tbody>
        </table>
      </div>
    </section>"""


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    docs_dir = repo_root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    now_iso = now.strftime("%Y-%m-%d %H:%M UTC")
    now_rfc = now.strftime("%a, %d %b %Y %H:%M:%S GMT")

    jobs = fetch_remote_jobs()
    hn = fetch_hn_launches()
    trials = fetch_clinical_trials()
    news = fetch_google_news_funding()
    total = len(jobs) + len(hn) + len(trials) + len(news)

    sections = "\n".join([
        render_section("Fresh Startup Funding Headlines (Last 7 Days)", "Google News PR Monitor", "google-news-pr-monitor", "$1.00", news),
        render_section("Latest Remote Tech Hiring Signals", "Remote Jobs Mega-Feed", "remote-jobs-mega-feed", "$1.20", jobs),
        render_section("New Show HN Startup Launches", "HN Hiring & Launches", "hn-hiring-launch-leads", "$1.80", hn),
        render_section("Actively Recruiting Biotech Clinical Trials", "ClinicalTrials.gov Leads", "clinical-trials-sponsor-leads", "$2.50", trials),
    ])

    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "Daily Live B2B Signals Preview (Funding, Remote Jobs, Show HN & Clinical Trials)",
        "description": "Auto-updated daily preview of live B2B market signals powered by 25 pure-HTTP Apify Store Actors.",
        "url": f"{BASE_URL}/live-daily-signals.html",
        "dateModified": now.isoformat(),
        "creator": {"@type": "Organization", "name": "Murmuring Booth B2B Data Suite", "url": APIFY_PROFILE},
    })

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Live Daily B2B Signals Feed — Auto-Updated Free Preview | Murmuring Booth</title>
  <meta name="description" content="Auto-updated daily B2B signals feed: startup funding news, remote tech jobs, Show HN launches, and recruiting clinical trials. Unlock 10,000+ enriched leads on Apify Store." />
  <link rel="stylesheet" href="assets/style.css" />
  <link rel="alternate" type="application/rss+xml" title="Daily B2B Signals RSS" href="daily-signals.xml" />
  <script type="application/ld+json">{json_ld}</script>
</head>
<body>
  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand" href="index.html">Murmuring Booth B2B Suite</a>
      <nav class="nav-links">
        <a href="index.html">25 Actors</a>
        <a href="live-daily-signals.html">Live Daily Feed</a>
        <a href="mcp-config-generator.html">MCP Generator</a>
        <a href="roi-calculator.html">ROI Calculator</a>
        <a class="btn btn-primary" href="{APIFY_PROFILE}" target="_blank" rel="noopener noreferrer">Apify Store &rarr;</a>
      </nav>
    </div>
  </header>
  <main class="container" style="padding:32px 20px 64px;">
    <div class="hero" style="margin-bottom:28px;">
      <span class="badge">Auto-Updated Every 24h via GitHub Actions · {now_iso}</span>
      <h1>Live Daily B2B Market Signals ({total} Fresh Previews Today)</h1>
      <p>This free feed refreshes automatically every morning. Want 1,000 to 100,000+ filtered records with verified emails, tech stacks, DMARC audits, and Clay/n8n/MCP webhooks? Run any of our 25 pure-HTTP Actors on Apify Store for <strong>$0.80–$2.50 / 1,000 items</strong>.</p>
      <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:14px;">
        <a class="btn btn-primary" href="{APIFY_PROFILE}" target="_blank" rel="noopener noreferrer">Explore All 25 Live APIs &rarr;</a>
        <a class="btn" href="daily-signals.xml">Subscribe via RSS</a>
        <a class="btn" href="https://github.com/khoaanh10/b2b-leads-mcp-ecosystem" target="_blank" rel="noopener noreferrer">GitHub MCP &amp; n8n Templates</a>
      </div>
    </div>
    {sections}
  </main>
</body>
</html>
"""
    (docs_dir / "live-daily-signals.html").write_text(page_html, encoding="utf-8")

    # Generate valid RSS 2.0 feed
    rss_items = []
    for label, rows, slug in [
        ("Funding News", news, "google-news-pr-monitor"),
        ("Remote Job", jobs, "remote-jobs-mega-feed"),
        ("Show HN", hn, "hn-hiring-launch-leads"),
        ("Clinical Trial", trials, "clinical-trials-sponsor-leads"),
    ]:
        for r in rows[:5]:
            rss_items.append(
                f"""    <item>
      <title>[{html.escape(label)}] {html.escape(r['title'][:120])}</title>
      <link>{html.escape(r['url'])}</link>
      <description>{html.escape(r['org'])} — {html.escape(r['meta'])}. Full API: {APIFY_PROFILE}/{slug}</description>
      <pubDate>{now_rfc}</pubDate>
    </item>"""
            )

    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Murmuring Booth Daily Live B2B Signals</title>
    <link>{BASE_URL}/live-daily-signals.html</link>
    <description>Daily auto-updated B2B signals: startup funding, remote jobs, Show HN launches, and clinical trials.</description>
    <lastBuildDate>{now_rfc}</lastBuildDate>
{chr(10).join(rss_items)}
  </channel>
</rss>
"""
    (docs_dir / "daily-signals.xml").write_text(rss_xml, encoding="utf-8")
    print(f"[OK] Updated live-daily-signals.html ({total} live signals) & daily-signals.xml at {now_iso}")


if __name__ == "__main__":
    main()
