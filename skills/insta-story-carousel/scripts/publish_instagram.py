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
RAW = "https://raw.githubusercontent.com/rakapoor7/agent-yt-igcarousel/main"


WAITS = [20, 60, 120, 240]  # seconds between retries: Instagram sometimes drops a request or times out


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
        if not transient or attempt == len(WAITS):
            what = err.get("message") if err else f"unexpected reply: {out[:300] or '(empty)'}"
            sys.exit(f"Instagram API error on {path} after {attempt + 1} tries: {what}")
        print(f"  Instagram didn't answer properly on {path} (try {attempt + 1}); retrying in {WAITS[attempt]}s",
              flush=True)
        time.sleep(WAITS[attempt])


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


def caption_text(folder):
    t = open(os.path.join(folder, "caption.md"), encoding="utf-8").read()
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
            sys.exit(f"Instagram could not process {what} (status {s})")
        time.sleep(5)
    sys.exit(f"Instagram took too long to process {what}")


def publish_reel(folder, dry):
    """Post <folder>/ig/reel.mp4 (made by make_reel.py) as a Reel, with the same caption; also shown in the feed."""
    if os.path.exists(os.path.join(folder, "ig_reel.json")):
        sys.exit(f"{folder}: Reel already posted (ig_reel.json exists); not posting twice")
    mp4 = os.path.join(folder, "ig", "reel.mp4")
    if not os.path.exists(mp4):
        sys.exit("make the Reel first (make_reel.py), then commit and push ig/reel.mp4")
    rel = os.path.relpath(os.path.abspath(folder), os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
    url = f"{RAW}/{urllib.parse.quote(rel)}/ig/reel.mp4"
    code = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-m", "60", url],
                          capture_output=True, text=True).stdout
    if code != "200":
        sys.exit(f"Reel video not public yet ({code}): {url}  (commit and push it first)")
    cap = caption_text(folder)
    acct = call("GET", IG_USER, {"fields": "username"})
    print(f"account: @{acct.get('username')}  reel: {url}  caption: {len(cap)} chars")
    if dry:
        print("dry run: nothing posted")
        return
    cid = call("POST", f"{IG_USER}/media", {"media_type": "REELS", "video_url": url, "caption": cap,
                                             "share_to_feed": "true"})["id"]
    for _ in range(60):  # video processing takes longer than images
        st = call("GET", cid, {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram could not process the Reel: {st.get('status')}")
        time.sleep(10)
    else:
        sys.exit("Instagram took too long to process the Reel")
    media = call("POST", f"{IG_USER}/media_publish", {"creation_id": cid})["id"]
    link = call("GET", media, {"fields": "permalink"}).get("permalink", "")
    json.dump({"media_id": media, "permalink": link, "posted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(os.path.join(folder, "ig_reel.json"), "w"), indent=2)
    print(link)


def publish(folder, dry):
    if os.path.exists(os.path.join(folder, "ig_post.json")):
        sys.exit(f"{folder} is already posted (ig_post.json exists); not posting twice")
    jpgs = sorted(glob.glob(os.path.join(folder, "ig", "*.jpg")))
    if not jpgs:
        sys.exit("run `prepare` first, then commit and push the ig/ images")
    rel = os.path.relpath(os.path.abspath(folder), os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
    urls = [f"{RAW}/{urllib.parse.quote(rel)}/ig/{os.path.basename(j)}" for j in jpgs]
    for u in urls:  # Instagram must be able to fetch every image
        code = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-m", "30", u],
                              capture_output=True, text=True).stdout
        if code != "200":
            sys.exit(f"image not public yet ({code}): {u}  (commit and push ig/ first)")
    cap = caption_text(folder)
    acct = call("GET", IG_USER, {"fields": "username"})
    print(f"account: @{acct.get('username')}  slides: {len(urls)}  caption: {len(cap)} chars")
    if dry:
        print("dry run: nothing posted")
        return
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
    json.dump({"media_id": media, "permalink": link, "posted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(os.path.join(folder, "ig_post.json"), "w"), indent=2)
    print(link)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["prepare", "publish", "publish-reel"])
    ap.add_argument("folder")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.step == "prepare":
        prepare(a.folder)
    elif a.step == "publish":
        publish(a.folder, a.dry_run)
    else:
        publish_reel(a.folder, a.dry_run)
