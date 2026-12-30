#!/usr/bin/env python3
"""Build a Crunchyroll episodes RSS feed.
Source: LiveChart.me recent episodes RSS, filtered to titles whose
LiveChart page links to a Crunchyroll series page.
"""
import json, re, sys, urllib.request, xml.etree.ElementTree as ET
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

BASE = Path(__file__).parent
CACHE = BASE / "crunchyroll_links.json"
OUT = BASE / "feed.xml"
STATE = BASE / "items.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; CrunchyrollEpisodesRSS/1.0)"}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def crunchyroll_link(anime_id, cache):
    if anime_id in cache:
        return cache[anime_id]
    html = fetch(f"https://www.livechart.me/anime/{anime_id}").decode("utf-8", "ignore")
    m = re.search(r'https://www\.crunchyroll\.com/series/[A-Z0-9]+', html)
    cache[anime_id] = m.group(0) if m else None
    return cache[anime_id]

def main():
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    root = ET.fromstring(fetch("https://www.livechart.me/feeds/episodes"))
    items = []
    for item in root.findall(".//item"):
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        pub = item.findtext("pubDate") or ""
        m = re.search(r"/anime/(\d+)", link)
        if not m:
            continue
        cr = crunchyroll_link(m.group(1), cache)
        if not cr:
            continue
        items.append((title, cr, pub, link))
    CACHE.write_text(json.dumps(cache, indent=1))
    # Accumulate across runs: LiveChart's feed only carries the last few episodes.
    old = json.loads(STATE.read_text()) if STATE.exists() else []
    seen = {(t, pub) for t, cr, pub, lc in old}
    items = items + [tuple(x) for x in old if (x[0], x[2]) not in {(t, pub) for t, cr, pub, lc in items}]
    items.sort(key=lambda x: x[2], reverse=True)
    items = items[:100]
    STATE.write_text(json.dumps(items, indent=1))
    now = format_datetime(datetime.now(timezone.utc))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0"><channel>',
           '<title>Crunchyroll Episodes (unofficial)</title>',
           '<link>https://www.crunchyroll.com</link>',
           '<description>Latest anime episodes available on Crunchyroll, via LiveChart.me airing data filtered to Crunchyroll-linked series.</description>',
           f'<lastBuildDate>{now}</lastBuildDate>']
    for title, cr, pub, lc in items:
        out += ['<item>',
                f'<title>{escape(title)}</title>',
                f'<link>{escape(cr)}</link>',
                f'<guid isPermaLink="false">{escape(lc)}#{escape(title)}</guid>',
                f'<pubDate>{escape(pub)}</pubDate>',
                f'<description>{escape(title)} — watch on Crunchyroll: {escape(cr)}</description>',
                '</item>']
    out += ['</channel></rss>']
    OUT.write_text("\n".join(out))
    print(f"Wrote {OUT} with {len(items)} Crunchyroll episodes")
    for t, cr, pub, _ in items:
        print(pub, "|", t, "|", cr)

if __name__ == "__main__":
    main()
