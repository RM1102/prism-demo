"""Turn Prism's live map data into a text-free snapshot for the public demo.

Reads the map (/api/field) and counts (/api/status) from a running Prism engine and writes snapshot.json,
the file Prism's web app reads in its read-only snapshot mode. What survives: dot positions, colours,
dates, links between dots, and the broad area names. What does not: every session title, project name
and summary. Private sources (privacy "local-only": chats, mail, journal, credentials and so on) are
dropped completely, so not even their dots leave the Mac.

Usage: python3 sanitize.py <out/snapshot.json> [engine URL, default http://127.0.0.1:8765]
"""
import json
import sys
import urllib.request
from collections import Counter

PLACEHOLDER = "Hidden in this demo"
PRIVATE_SOURCES = {"whatsapp", "email", "journal", "credentials", "calendar", "mail"}


def day(ts):
    """Keep the date only (YYYY-MM-DD), never the time of day."""
    return ts[:10] if ts else None


def fetch(base, path):
    with urllib.request.urlopen(f"{base}/{path}", timeout=300) as r:
        return json.load(r)


def main():
    out = sys.argv[1]
    base = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8765"
    field, status = fetch(base, "api/field"), fetch(base, "api/status")

    # sections: keep the shareable ones, remember old index -> new index
    keep_sec, sections = {}, []
    for i, s in enumerate(field["sections"]):
        if s.get("privacy") == "local-only":
            continue
        keep_sec[i] = len(sections)
        sections.append({"id": s["id"], "name": s["name"], "color": s["color"], "privacy": s["privacy"], "count": 0})

    P = field["points"]
    keep_pt = {}
    pts = {k: [] for k in ("id", "s", "sec", "top", "t", "kind", "w")}
    for i in range(len(P["id"])):
        sec = P["sec"][i]
        src = field["sessions"].get(str(P["s"][i]), {}).get("source", "")
        if sec not in keep_sec or src in PRIVATE_SOURCES:
            continue
        keep_pt[i] = len(pts["id"])
        for k in pts:
            pts[k].append(keep_sec[sec] if k == "sec" else P[k][i])
        sections[keep_sec[sec]]["count"] += 1

    # topics: keep only those still used, renumbered
    used = sorted(set(pts["top"]))
    top_map = {old: new for new, old in enumerate(used)}
    topics = [{"name": field["topics"][old]["name"]} for old in used]
    pts["top"] = [top_map[t] for t in pts["top"]]

    links = [[keep_pt[a], keep_pt[b], k, w] for a, b, k, w in field["links"] if a in keep_pt and b in keep_pt]

    sessions = {}
    for sid in set(pts["s"]):
        m = field["sessions"].get(str(sid), {})
        sessions[str(sid)] = {"title": PLACEHOLDER, "source": m.get("source", ""), "project": "",
                              "started": day(m.get("started")), "ended": day(m.get("ended"))}

    per_source = Counter(v["source"] for v in sessions.values())
    latest = {s["source"]: s.get("latest") for s in status.get("sources", [])}
    st = {
        "memories": len(pts["id"]), "sessions": len(sessions), "archived_sessions": 0,
        "embedded": len(pts["id"]), "last_capture": status.get("last_capture"), "new_this_week": 0,
        "review_open": 0,
        "sources": [{"source": s, "n": n, "n_indexed": n, "latest": latest.get(s)} for s, n in per_source.most_common()],
    }
    snap = {
        "version": 1, "generated": field.get("generated"),
        "field": {"sections": sections, "topics": topics, "sessions": sessions, "points": pts, "links": links,
                  "link_kinds": field.get("link_kinds"), "generated": field.get("generated")},
        "status": st, "summaries": {}, "alias": {},
    }
    with open(out, "w") as f:
        json.dump(snap, f, separators=(",", ":"))
    print(f"{len(pts['id'])} dots, {len(links)} links, {len(sessions)} sessions, "
          f"{len(sections)} areas, {len(topics)} topics -> {out}")


if __name__ == "__main__":
    main()
