#!/usr/bin/env python3
"""Fetch the public GitHub contribution calendar using only the Python stdlib."""
import json, re, urllib.request
from datetime import date, timedelta
from html import unescape
from pathlib import Path

USERNAME = "Mukuldubey07427"
URL = f"https://github.com/users/{USERNAME}/contributions"
OUT = Path(__file__).resolve().parents[1] / "data" / "contributions.json"


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; profile-readme/1.0)"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def parse(html):
    # GitHub marks each contribution day with data-date and data-level.
    days = {}
    for tag in re.findall(r'<td\b[^>]*>', html, re.I):
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        if not dm:
            continue
        lm = re.search(r'data-level="(\d)"', tag)
        cm = re.search(r'data-count="(\d+)"', tag)
        count = int(cm.group(1)) if cm else 0
        days[dm.group(1)] = {"date": dm.group(1), "count": count, "level": int(lm.group(1)) if lm else 0}
    # Tooltips are the most reliable count source in current contribution markup.
    for tip in re.findall(r'<tool-tip\b[^>]*>(.*?)</tool-tip>', html, re.I | re.S):
        txt = unescape(re.sub(r'<[^>]+>', ' ', tip)).strip()
        m = re.search(r'(\d[\d,]*) contributions? on ([A-Z][a-z]+ \d{1,2}, \d{4})', txt, re.I)
        if m:
            from datetime import datetime
            try:
                d = datetime.strptime(m.group(2), "%B %d, %Y").date().isoformat()
                n = int(m.group(1).replace(',', ''))
                if d in days: days[d]["count"] = n
                else: days[d] = {"date": d, "count": n, "level": min(4, n)}
            except ValueError: pass
    if not days:
        raise RuntimeError("Could not parse GitHub contribution calendar; GitHub may have changed its HTML.")
    ordered = sorted(days.values(), key=lambda x: x["date"])
    total = sum(x["count"] for x in ordered)
    active = [x for x in ordered if x["count"] > 0]
    # Include missing dates so streak calculations cannot bridge gaps.
    start, end = date.fromisoformat(ordered[0]["date"]), date.fromisoformat(ordered[-1]["date"])
    bydate = {x["date"]: x for x in ordered}
    full = []
    cur = start
    while cur <= end:
        full.append(bydate.get(cur.isoformat(), {"date": cur.isoformat(), "count": 0, "level": 0}))
        cur += timedelta(days=1)
    def streaks(rows):
        best = run = 0; best_start = best_end = None; run_start = None
        for x in rows:
            if x["count"]:
                if not run: run_start = x["date"]
                run += 1
                if run > best: best, best_start, best_end = run, run_start, x["date"]
            else: run = 0
        current = 0; current_start = None; current_end = None
        for x in reversed(rows):
            if x["count"]:
                current += 1; current_start = x["date"]
                if current == 1: current_end = x["date"]
            else: break
        return ({"length": current, "start": current_start, "end": current_end}, {"length": best, "start": best_start, "end": best_end})
    current, longest = streaks(full)
    monthly = {}
    for x in full: monthly[x["date"][:7]] = monthly.get(x["date"][:7], 0) + x["count"]
    best_day = max(full, key=lambda x: x["count"])
    return {"username": USERNAME, "total_contributions": total, "active_days": len(active),
            "avg_per_active_day": round(total / len(active), 2) if active else 0,
            "current_streak": current, "longest_streak": longest,
            "best_day": best_day, "monthly": monthly, "days": full}

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = parse(fetch())
    OUT.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(data['days'])} days, {data['total_contributions']} contributions)")
