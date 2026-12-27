#!/usr/bin/env python3
"""Refresh the "latest" grid of index.html from the channel's public Shorts.

    python3 tools/build.py            rewrite the grid between <!-- videos:start --> and <!-- videos:end -->
    python3 tools/build.py --check    only print what would be shown

Reads the channel's Shorts playlist through the YouTube API with the login of ~/kids-shorts/upload.py
(the macOS keychain). That playlist lists public Shorts only, so a film scheduled for later never shows here.
The page itself also embeds the same playlist, so new films appear even when this is not run."""
import html, os, re, sys

KIDS = os.environ.get("KIDS_SHORTS", os.path.expanduser("~/kids-shorts"))
sys.path.insert(0, KIDS)
import upload                                                             # noqa: E402  (token from the keychain)

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHORTS = "UUSH" + upload.CHANNEL[2:]                                      # the channel's public Shorts, newest first
SHOW = 8


def public_shorts():
    tok = upload.token()
    r = upload.api("playlistItems", tok, part="snippet,status", playlistId=SHORTS, maxResults=SHOW)
    out = []
    for it in r.get("items", []):
        if it["status"]["privacyStatus"] != "public":
            continue
        s = it["snippet"]
        out.append((s["resourceId"]["videoId"], s["title"]))
    return out


def card(vid, title):
    t = html.escape(title, quote=True)
    return (f'      <article class="short"><div class="frame"><button class="play" data-id="{vid}" '
            f'style="background-image:url(\'https://i.ytimg.com/vi/{vid}/hqdefault.jpg\')" aria-label="播放：{t}"></button></div>'
            f'<h3>{t}</h3></article>')


def main():
    vids = public_shorts()
    if not vids:
        sys.exit("no public Shorts found: the page is left as it is")
    for v, t in vids:
        print(v, t)
    if "--check" in sys.argv:
        return
    p = f"{SITE}/index.html"
    page = open(p, encoding="utf-8").read()
    grid = '<!-- videos:start -->\n    <div class="grid">\n' + "\n".join(card(v, t) for v, t in vids) + '\n    </div>\n    <!-- videos:end -->'
    new, n = re.subn(r"<!-- videos:start -->.*?<!-- videos:end -->", lambda m: grid, page, flags=re.S)
    if n != 1:
        sys.exit("index.html has no videos:start/end markers")
    if new == page:
        print("unchanged")
        return
    open(p, "w", encoding="utf-8").write(new)
    print(f"index.html: {len(vids)} films")


if __name__ == "__main__":
    main()
