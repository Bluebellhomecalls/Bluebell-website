#!/usr/bin/env python3
"""Fetch Bluebell's latest Google reviews and merge them into reviews-live.json.

Needs env GOOGLE_PLACES_API_KEY (Places API (New) enabled). Google returns only the
5 most recent reviews per call, so each run adds any new ones to the saved file;
reviews already saved are kept.
"""
import json, os, sys, urllib.request

KEY = os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
if not KEY:
    sys.exit("GOOGLE_PLACES_API_KEY is not set")
CID = "1662165196387972833"  # Bluebell Home Calls (the listing with the reviews)
OUT = os.path.join(os.path.dirname(__file__), "..", "reviews-live.json")
# Reviews already shown as the fixed set in index.html (matched on their opening words)
STATIC_STARTS = ["first let me say that 5 stars", "when my family and moved", "bluebell cared for a family member",
    "bluebell has been excellent in supporting my auntie", "we have enjoyed the services", "we have been using bluebell",
    "bluebell have been wonderful in supporting", "can’t recommend bluebells", "excellent service, the whole team",
    "when my partner was diagnosed", "i contacted bluebell", "very helpful, efficient"]

def call(url, body=None, fields=""):
    h = {"X-Goog-Api-Key": KEY, "X-Goog-FieldMask": fields, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

place_id = os.environ.get("PLACE_ID", "").strip() or "ChIJN7dnxs7nAYsR4fa4iHAyERc"  # derived from the listing's Maps feature id
if not place_id:
    cands, seen = [], set()
    for q in ["Bluebell Home Calls Macclesfield", "Bluebell Home Calls", "Bluebell Home Calls 01625 267227",
              "bluebellhomecalls.co.uk", "home care Macclesfield Bluebell Home Calls Cheshire",
              "Bluebell Home Calls Bollington", "Bluebell Home Calls Prestbury", "Bluebell Home Calls Wilmslow"]:
        try:
            res = call("https://places.googleapis.com/v1/places:searchText", {"textQuery": q, "pageSize": 20},
                       "places.id,places.displayName,places.googleMapsUri,places.userRatingCount,places.formattedAddress,places.nationalPhoneNumber")
        except Exception as e:
            print("query failed:", q, e); continue
        for p in res.get("places", []):
            if p["id"] not in seen:
                seen.add(p["id"]); cands.append(p)
                print("candidate:", p.get("displayName", {}).get("text"), p.get("userRatingCount"),
                      p.get("nationalPhoneNumber"), p.get("googleMapsUri", "")[:48])
    exact = [p for p in cands if "cid=" + CID in p.get("googleMapsUri", "")]
    named = [p for p in cands if "bluebell home calls" in p.get("displayName", {}).get("text", "").lower()]
    pick = exact or sorted(named, key=lambda p: p.get("userRatingCount", 0), reverse=True)
    if not pick or not pick[0].get("userRatingCount"):
        sys.exit("Could not find the Bluebell listing with reviews")
    place_id = pick[0]["id"]

d = call("https://places.googleapis.com/v1/places/" + place_id, fields="rating,userRatingCount,reviews")

try:
    old = json.load(open(OUT, encoding="utf-8"))
except Exception:
    old = {"reviews": []}
have = {r["id"]: r for r in old.get("reviews", [])}

def short(name):
    parts = (name or "").split()
    return parts[0] + (" " + parts[-1][0] + "." if len(parts) > 1 else "") if parts else "Google reviewer"

for r in d.get("reviews", []):
    text = ((r.get("originalText") or r.get("text") or {}).get("text") or "").strip()
    if not text or any(text.lower().startswith(s) for s in STATIC_STARTS):
        continue
    rid = r.get("name") or (r.get("authorAttribution", {}).get("displayName", "") + r.get("publishTime", ""))
    have[rid] = {"id": rid, "name": short(r.get("authorAttribution", {}).get("displayName")),
                 "rating": r.get("rating", 5), "text": text, "time": r.get("publishTime", "")}

out = {"rating": d.get("rating"), "count": d.get("userRatingCount"),
       "reviews": sorted(have.values(), key=lambda x: x["time"], reverse=True)}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rating", out["rating"], "count", out["count"], "saved reviews", len(out["reviews"]))
