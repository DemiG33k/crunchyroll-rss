# Crunchyroll Episodes RSS (unofficial)

Crunchyroll's own episodes feed (https://www.crunchyroll.com/rss/anime)
stopped updating on 3 Oct 2026. This rebuilds a live equivalent:

- Source: LiveChart.me recent-episodes RSS (https://www.livechart.me/feeds/episodes)
- Filter: only titles whose LiveChart page links to a Crunchyroll series page
- Output: `feed.xml`, linking each episode to its Crunchyroll series page
- Items accumulate across runs in `items.json` (LiveChart only carries the last few)

Run: `python3 build_feed.py` — run it hourly (cron) to keep `feed.xml` fresh,
then serve `feed.xml` from any static host (GitHub Pages, your own server, etc.)
and subscribe to that URL in your RSS reader.
