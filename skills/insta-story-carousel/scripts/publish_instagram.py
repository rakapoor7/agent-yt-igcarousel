#!/usr/bin/env python3
"""Publish a finished carousel folder to Instagram (@karmpaath) as one carousel post.

Two steps, because Instagram fetches images from a public URL:

  1) prepare:  python publish_instagram.py prepare 03_output/09-some-slug
     Writes ig/01.jpg ... ig/06.jpg (Instagram's API accepts JPEG only).
     Then commit and push them to main, so they appear on raw.githubusercontent.com.

  Reel:        python make_reel.py 03_output/09-some-slug   (writes ig/reel.mp4), push, then
               python publish_instagram.py publish-reel 03_output/09-some-slug

  2) publish:  python publish_instagram.py publish 03_output/09-some-slug
     Creates one container per slide, then the carousel container with the caption
     from caption.md, waits until Instagram has processed it, publishes it, and
     writes ig_post.json (media id + permalink) into the folder.

The access token is never in this repo or in an environment variable: the cloud
environment's network proxy adds it to requests to graph.facebook.com.
Add --dry-run to publish to check everything without posting.
"""
import argparse, glob, json, os, re, subprocess, sys, time, urllib.parse

API = "https://graph.facebook.com/v23.0"
IG_USER = "17841457983995916"  # @karmpaath
FB_PAGE = "1444208098786886"   # Karm Paath Facebook Page (posts there too; never the owner's personal profile)
RAW = "https://raw.githubusercontent.com/rakapoor7/agent-yt-igcarousel/main"


WAITS = [20, 60, 120, 240, 300]  # 5 retries per call: Instagram sometimes drops a request or times out


class IGError(Exception):
    pass


def _once(method, path, params):
    url = f"{API}/{path}"
    cmd = ["curl", "-sS", "-m", "120", "-X", method]
    if method == "GET" and params:
        url += "?" + urllib.parse.urlencode(params)
    elif params:
        for k, v in params.items():
            cmd += ["--data-urlencode", f"{k}={v}"]
    out = subprocess.run(cmd + [url], capture_output=True, text=True).stdout
    try:
        return json.loads(out), out
    except json.JSONDecodeError:
        return None, out


def _just_published(since):
    """After a lost reply to media_publish: did the post go live anyway? Never publish twice."""
    data, _ = _once("GET", f"{IG_USER}/media", {"fields": "id,timestamp", "limit": 1})
    for m in (data or {}).get("data", []):
        ts = time.mktime(time.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
        if ts >= since - 120:
            return {"id": m["id"]}
    return None


def call(method, path, params=None):
    start = time.time()
    for attempt in range(len(WAITS) + 1):
        data, out = _once(method, path, params)
        err = (data or {}).get("error")
        if data is not None and not err:
            return data
        transient = data is None or err.get("is_transient") or err.get("code") in (1, 2, 4, 17, 32, 613, -1, -2)
        if path.endswith("media_publish"):
            done = _just_published(start)
            if done:
                return done
        what = (f"{err.get('message')} (code {err.get('code')}, subcode {err.get('error_subcode')})" if err
                else f"no proper reply: {out[:300] or '(empty)'}")
        print(f"  Instagram said on {path} (try {attempt + 1}): {what}", flush=True)
        if not transient or attempt == len(WAITS):
            raise IGError(f"{path}: {what}")
        wait = WAITS[attempt] * (3 if err and err.get("code") in (4, 17, 32, 613) else 1)  # rate limit: wait longer
        print(f"  retrying in {wait}s", flush=True)
        time.sleep(wait)


def slides(folder):
    return sorted(f for f in glob.glob(os.path.join(folder, "[0-9][0-9].png")))


def prepare(folder):
    from PIL import Image
    pngs = slides(folder)
    if not 2 <= len(pngs) <= 10:
        sys.exit(f"{folder}: found {len(pngs)} slides; a carousel needs 2-10")
    os.makedirs(os.path.join(folder, "ig"), exist_ok=True)
    for p in pngs:
        out = os.path.join(folder, "ig", os.path.basename(p)[:-4] + ".jpg")
        Image.open(p).convert("RGB").save(out, "JPEG", quality=92, optimize=True)
        print(out)


def caption_text(folder, reel=False):
    """The carousel's caption.md; a Reel uses reel_caption.md when the folder has one (voiceover Reels have their own)."""
    name = "reel_caption.md" if reel and os.path.exists(os.path.join(folder, "reel_caption.md")) else "caption.md"
    t = open(os.path.join(folder, name), encoding="utf-8").read()
    t = re.sub(r"^#.*\n+", "", t).strip()  # drop the "# Instagram caption" heading
    if len(t) > 2200:
        sys.exit("caption.md is longer than Instagram's 2200 characters")
    if len(re.findall(r"#\w", t)) > 30:
        sys.exit("caption.md has more than 30 hashtags")
    return t


def wait_ready(cid, what):
    for _ in range(30):
        s = call("GET", cid, {"fields": "status_code"}).get("status_code")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            raise IGError(f"Instagram could not process {what} (status {s})")
        time.sleep(5)
    raise IGError(f"Instagram took too long to process {what}")


def publish_reel(folder, dry):
    """Post <folder>/ig/reel.mp4 (made by make_reel.py --music) as a Reel, also shown in the feed.
    Same safety as carousels: retries, image-link fallback, and a duplicate check on the account first."""
    if os.path.exists(os.path.join(folder, "ig_reel.json")):
        sys.exit(f"{folder}: Reel already posted (ig_reel.json exists); not posting twice")
    mp4 = os.path.join(folder, "ig", "reel.mp4")
    if not os.path.exists(mp4):
        sys.exit("make the Reel first (make_reel.py --music), then commit and push ig/reel.mp4")
    rel = os.path.relpath(os.path.abspath(folder), os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
    good = [u for u in (f"{b}/{urllib.parse.quote(rel)}/ig/reel.mp4" for b in bases())
            if subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-m", "60", u],
                              capture_output=True, text=True).stdout == "200"]
    if not good:
        sys.exit("Reel video not public on GitHub yet (commit and push it first)")
    cap = caption_text(folder, reel=True)
    acct = call("GET", IG_USER, {"fields": "username"})
    print(f"account: @{acct.get('username')}  reel: {good[0]}  caption: {len(cap)} chars")
    if dry:
        print("dry run: nothing posted;", "duplicate already on account" if already_posted(cap) else "no duplicate")
        return
    last = None
    for attempt in range(3):
        dup = already_posted(cap)
        if dup:
            print("already on Instagram (not posting again):", dup[1])
            return record(folder, *dup, name="ig_reel.json")
        try:
            cid = call("POST", f"{IG_USER}/media", {"media_type": "REELS", "video_url": good[attempt % len(good)],
                                                     "caption": cap, "share_to_feed": "true"})["id"]
            for _ in range(60):  # video processing takes longer than images
                st = call("GET", cid, {"fields": "status_code,status"})
                if st.get("status_code") == "FINISHED":
                    break
                if st.get("status_code") in ("ERROR", "EXPIRED"):
                    raise IGError(f"Instagram could not process the Reel: {st.get('status')}")
                time.sleep(10)
            else:
                raise IGError("Instagram took too long to process the Reel")
            media = call("POST", f"{IG_USER}/media_publish", {"creation_id": cid})["id"]
            link = call("GET", media, {"fields": "permalink"}).get("permalink", "")
            return record(folder, media, link, name="ig_reel.json")
        except IGError as e:
            last = e
            print(f"upload attempt {attempt + 1} failed: {e}. Starting a fresh upload in 60s.", flush=True)
            time.sleep(60)
    dup = already_posted(cap)
    if dup:
        return record(folder, *dup, name="ig_reel.json")
    sys.exit(f"NOT POSTED after 3 full attempts. Last Instagram error: {last}")


def already_posted(cap):
    """Duplicate guard: is a post with this caption already on the account? Returns (id, permalink) or None."""
    key = re.sub(r"\s+", " ", cap)[:80]
    data, _ = _once("GET", f"{IG_USER}/media", {"fields": "id,caption,permalink", "limit": 30})
    if data is None or "error" in data:
        raise IGError("could not read the account's posts to check for duplicates")
    for m in data.get("data", []):
        if re.sub(r"\s+", " ", m.get("caption") or "")[:80] == key:
            return m["id"], m.get("permalink", "")
    return None


def bases():
    """Image URL bases to try: the exact pushed commit first (never a cached 404), then the branch."""
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    subprocess.run(["git", "-C", root, "fetch", "-q", "origin", "main"], capture_output=True)
    sha = subprocess.run(["git", "-C", root, "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
    return ([RAW.replace("/main", "/" + sha)] if sha else []) + [RAW]


def record(folder, media, link, name="ig_post.json"):
    json.dump({"media_id": media, "permalink": link, "posted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(os.path.join(folder, name), "w"), indent=2)
    print(link)


def publish(folder, dry):
    if os.path.exists(os.path.join(folder, "ig_post.json")):
        sys.exit(f"{folder} is already posted (ig_post.json exists); not posting twice")
    jpgs = sorted(glob.glob(os.path.join(folder, "ig", "[0-9][0-9].jpg")))
    if not jpgs:
        sys.exit("run `prepare` first, then commit and push the ig/ images")
    rel = os.path.relpath(os.path.abspath(folder), os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
    good = []
    for base in bases():  # keep the URL bases where Instagram can fetch every image
        urls = [f"{base}/{urllib.parse.quote(rel)}/ig/{os.path.basename(j)}" for j in jpgs]
        codes = [subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-m", "30", u],
                                capture_output=True, text=True).stdout for u in urls]
        if all(c == "200" for c in codes):
            good.append(urls)
    if not good:
        sys.exit("images not public on GitHub yet (commit and push ig/ first)")
    cap = caption_text(folder)
    acct = call("GET", IG_USER, {"fields": "username"})
    print(f"account: @{acct.get('username')}  slides: {len(jpgs)}  caption: {len(cap)} chars")
    if dry:
        print("dry run: nothing posted;", "duplicate already on account" if already_posted(cap) else "no duplicate")
        return
    last = None
    for attempt in range(3):  # whole upload, fresh containers each time
        dup = already_posted(cap)
        if dup:
            print("already on Instagram (not posting again):", dup[1])
            return record(folder, *dup)
        urls = good[attempt % len(good)]
        try:
            kids = []
            for u in urls:
                cid = call("POST", f"{IG_USER}/media", {"image_url": u, "is_carousel_item": "true"})["id"]
                wait_ready(cid, u)
                kids.append(cid)
            car = call("POST", f"{IG_USER}/media",
                       {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": cap})["id"]
            wait_ready(car, "the carousel")
            media = call("POST", f"{IG_USER}/media_publish", {"creation_id": car})["id"]
            link = call("GET", media, {"fields": "permalink"}).get("permalink", "")
            return record(folder, media, link)
        except IGError as e:
            last = e
            print(f"upload attempt {attempt + 1} failed: {e}. Starting a fresh upload in 60s.", flush=True)
            time.sleep(60)
    dup = already_posted(cap)
    if dup:
        return record(folder, *dup)
    sys.exit(f"NOT POSTED after 3 full attempts. Last Instagram error: {last}")


# ---- Facebook Page: Reels only (same Reel, after Instagram). Never fails the Instagram run. ----
# Carousels are NOT posted to Facebook: a multi-photo Page post shows as a grid that people open in any order,
# which breaks the story sequence (the user's decision, 25 Dec 2026).

def page_token():
    """The Page's own token, fetched with the proxy-injected user token. Kept in memory only, never printed."""
    return call("GET", FB_PAGE, {"fields": "access_token"})["access_token"]


def fb_already(pt, cap, kind):
    """Duplicate guard on the Page: a post/video whose text starts like this caption."""
    key = re.sub(r"\s+", " ", cap)[:80]
    path, field = (f"{FB_PAGE}/videos", "description") if kind == "reel" else (f"{FB_PAGE}/posts", "message")
    data, _ = _once("GET", path, {"fields": f"id,{field}", "limit": 30, "access_token": pt})
    if data is None or "error" in data:
        return None  # cannot tell; the fb_*.json record is the main guard
    for m in data.get("data", []):
        if re.sub(r"\s+", " ", m.get(field) or "")[:80] == key:
            return m["id"]
    return None


def publish_fb(folder, kind, dry=False):
    """Post the folder's carousel (kind='carousel') or Reel (kind='reel') to the Karm Paath Page."""
    name = "fb_reel.json" if kind == "reel" else "fb_post.json"
    if os.path.exists(os.path.join(folder, name)):
        print(f"Facebook: already posted ({name} exists)")
        return
    rel = os.path.relpath(os.path.abspath(folder), os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
    base = bases()[0]
    cap = caption_text(folder, reel=(kind == "reel"))
    pt = page_token()
    page = call("GET", FB_PAGE, {"fields": "name", "access_token": pt}).get("name")
    if kind == "reel":
        files = [f"{base}/{urllib.parse.quote(rel)}/ig/reel.mp4"]
    else:
        files = [f"{base}/{urllib.parse.quote(rel)}/ig/{os.path.basename(j)}"
                 for j in sorted(glob.glob(os.path.join(folder, "ig", "[0-9][0-9].jpg")))]
    print(f"Facebook Page: {page}  {kind}: {len(files)} file(s)")
    if dry:
        print("Facebook dry run: nothing posted;", "duplicate on Page" if fb_already(pt, cap, kind) else "no duplicate")
        return
    dup = fb_already(pt, cap, kind)
    if dup:
        print("Facebook: already on the Page, not posting again")
        return record(folder, dup, f"https://www.facebook.com/{dup}", name=name)
    if kind == "reel":
        vid = call("POST", f"{FB_PAGE}/videos", {"file_url": files[0], "description": cap, "access_token": pt})["id"]
        return record(folder, vid, f"https://www.facebook.com/{FB_PAGE}/videos/{vid}", name=name)
    ids = [call("POST", f"{FB_PAGE}/photos", {"url": u, "published": "false", "access_token": pt})["id"] for u in files]
    params = {"message": cap, "access_token": pt}
    for i, x in enumerate(ids):
        params[f"attached_media[{i}]"] = json.dumps({"media_fbid": x})
    post = call("POST", f"{FB_PAGE}/feed", params)["id"]
    return record(folder, post, f"https://www.facebook.com/{post}", name=name)


def also_facebook(folder, kind):
    try:
        publish_fb(folder, kind)
    except (IGError, KeyError, SystemExit) as e:
        print(f"FACEBOOK NOT POSTED (Instagram is fine): {e}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["prepare", "publish", "publish-reel", "publish-fb-reel"])
    ap.add_argument("folder")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.step == "prepare":
        prepare(a.folder)
        sys.exit(0)
    try:
        if a.step == "publish":
            publish(a.folder, a.dry_run)  # carousels stay on Instagram only: Facebook shows photos as a grid, out of order
        elif a.step == "publish-reel":
            publish_reel(a.folder, a.dry_run)
            if a.dry_run:
                publish_fb(a.folder, "reel", dry=True)
            elif os.path.exists(os.path.join(a.folder, "ig_reel.json")):
                also_facebook(a.folder, "reel")
        else:  # retry Facebook alone for a Reel already on Instagram
            publish_fb(a.folder, "reel", a.dry_run)
    except IGError as e:
        sys.exit(f"NOT POSTED. Instagram error: {e}")
