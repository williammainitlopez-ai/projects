#!/usr/bin/env python3
"""Build William Lopez's portfolio as a static site.

Usage:  python build.py            -> writes docs/index.html and docs/style.css
        python build.py --serve    -> builds, then previews at http://localhost:8000

Uses only the Python standard library. GitHub Pages serves the docs/ folder.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import shutil
import sys
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

import content as c

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
ASSETS = ROOT / "assets"
VIDEOS = OUT / "videos"  # videos live only here (not copied) so the repo stores each file once
VIDEO_WARN_MB = 50  # GitHub warns at 50 MB and rejects files over 100 MB


def e(text: str) -> str:
    return escape(text, quote=True)


def domain(url: str) -> str:
    host = urlparse(url).netloc
    return host[4:] if host.startswith("www.") else host


def initials(name: str) -> str:
    words = [w for w in name.replace("-", " ").split() if w[0].isalnum()]
    return "".join(w[0] for w in words[:2]).upper()


def _series(seed: int, n: int, start: float, end: float, wobble: float) -> list[float]:
    """Deterministic jagged upward series (0..1), like a real-world line chart. Purely decorative."""
    import random
    rnd = random.Random(seed)
    vals, v = [], start
    for i in range(n):
        target = start + (end - start) * (i / (n - 1)) ** 1.3
        v += (target - v) * 0.35 + rnd.uniform(-wobble, wobble)
        if i in (n // 3, n // 3 + 1):  # a sharp jump, like the reference chart
            v += wobble * 2.2
        vals.append(min(max(v, 0.04), 0.96))
    return vals


def hero_bg() -> str:
    """Decorative two-line growth chart drawn behind the hero (aria-hidden). Animated by motion.js."""
    import json
    w, h, n = 1200, 600, 72
    top, bottom = 70, 560
    gap_from, gap_to = 16, 27  # dotted stretch, like missing data in the reference
    series = {
        "blue": _series(7, n, 0.14, 0.86, 0.035),
        "orange": _series(11, n, 0.08, 0.74, 0.03),
    }
    xs = [w * i / (n - 1) for i in range(n)]

    def y(v: float) -> float:
        return bottom - v * (bottom - top)

    def path(vals, a, b, straight=False):
        idx = [a, b] if straight else range(a, b + 1)
        return "M" + " L".join(f"{xs[i]:.1f} {y(vals[i]):.1f}" for i in idx)

    lines, data = [], {}
    for name, vals in series.items():
        lines.append(
            f'<g class="hb-series hb-{name}">'
            f'<path d="{path(vals, 0, gap_from)}"/>'
            f'<path class="hb-dotted" d="{path(vals, gap_from, gap_to, straight=True)}"/>'
            f'<path d="{path(vals, gap_to, n - 1)}"/>'
            f'<circle class="hb-head" r="7" cx="{xs[-1]:.1f}" cy="{y(vals[-1]):.1f}"/></g>'
        )
        data[name] = [round(y(v), 1) for v in vals]
    grid = "".join(f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}"/>' for gy in range(top, bottom + 1, 98))
    pts = e(json.dumps({"w": w, "n": n, **data}, separators=(",", ":")))
    return f"""<div class="hero-bg" aria-hidden="true">
      <svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" focusable="false" data-points="{pts}">
        <defs><clipPath id="hb-clip"><rect class="hb-wipe" x="0" y="0" width="{w}" height="{h}"/></clipPath></defs>
        <g class="hb-grid">{grid}</g>
        <g class="hb-lines" clip-path="url(#hb-clip)">{''.join(lines)}</g>
      </svg>
    </div>"""


def split_chars(text: str) -> str:
    """Wrap each letter for the GSAP intro. Screen readers use the h1's aria-label."""
    words = []
    for w in text.split(" "):
        chars = "".join(f'<span class="ch">{e(ch)}</span>' for ch in w)
        words.append(f'<span class="word" aria-hidden="true">{chars}</span>')
    return " ".join(words)


def counter(value: str) -> str:
    """'340+' -> a number that counts up visually; screen readers get the final value."""
    num = "".join(ch for ch in value if ch.isdigit())
    suffix = value[len(num):]
    return (f'<strong><span class="sr-only">{e(value)}</span>'
            f'<span class="count" aria-hidden="true" data-to="{num}" data-suffix="{e(suffix)}">{e(value)}</span></strong>')


def work_card(site: dict, kind: str, i: int = 0) -> str:
    url = site["url"]
    shot = f"https://s0.wp.com/mshots/v1/{quote(url, safe='')}?w=800&h=500"
    return f"""
      <article class="card work reveal" style="--i:{i}">
        <div class="thumb" aria-hidden="true">
          <span class="initials">{e(initials(site['name']))}</span>
          <img src="{e(shot)}" alt="" loading="lazy" width="800" height="500"
               onerror="this.remove()">
        </div>
        <div class="card-body">
          <p class="tag {kind}">{'Web development' if kind == 'web' else 'SEO'}</p>
          <h3>{e(site['name'])}</h3>
          <p>{e(site['blurb'])}</p>
          <a class="domain stretched" href="{e(url)}" target="_blank" rel="noopener">
            <span class="sr-only">Visit {e(site['name'])}: </span>{e(domain(url))}<span class="sr-only"> (opens in a new tab)</span><span aria-hidden="true"> &#8599;</span></a>
        </div>
      </article>"""


PLAY_ICON = ('<svg class="v-play" aria-hidden="true" focusable="false" viewBox="0 0 64 64" width="64" height="64">'
             '<circle cx="32" cy="32" r="31" fill="rgba(11,16,32,.72)" stroke="currentColor" stroke-width="2"/>'
             '<path fill="currentColor" d="M26 20v24l19-12z"/></svg>')


def embed_info(url: str) -> tuple[str, str, str]:
    """(provider, embed URL, thumbnail URL or '') for a YouTube or Vimeo link."""
    u = urlparse(url)
    host = u.netloc.lower().removeprefix("www.").removeprefix("m.")
    parts = [p for p in u.path.split("/") if p]
    if host == "youtu.be" and parts:
        vid = parts[0]
    elif host.endswith("youtube.com"):
        if parts and parts[0] in ("shorts", "embed", "live") and len(parts) > 1:
            vid = parts[1]
        else:
            vid = parse_qs(u.query).get("v", [""])[0]
    elif host.endswith("vimeo.com"):
        vid = next((p for p in reversed(parts) if p.isdigit()), "")
        if not vid:
            raise SystemExit(f"Can't read a Vimeo video id from {url}")
        return "Vimeo", f"https://player.vimeo.com/video/{vid}?autoplay=1&dnt=1", ""
    else:
        raise SystemExit(f"Video embeds support YouTube and Vimeo links only: {url}")
    if not vid:
        raise SystemExit(f"Can't read a YouTube video id from {url}")
    return ("YouTube", f"https://www.youtube-nocookie.com/embed/{vid}?autoplay=1&rel=0&playsinline=1",
            f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg")


def video_card(v: dict, i: int = 0) -> str:
    shape = "wide" if v.get("format") == "wide" else "vertical"
    title = v["title"]
    if v.get("file"):
        if not (VIDEOS / v["file"]).exists():
            raise SystemExit(f"Video file not found: docs/videos/{v['file']}")
        poster = f' poster="videos/{e(v["poster"])}"' if v.get("poster") else ""
        media = (f'<video controls playsinline preload="none"{poster} aria-label="{e(title)}">'
                 f'<source src="videos/{e(v["file"])}" type="video/mp4">'
                 f'<a href="videos/{e(v["file"])}">Download {e(title)}</a></video>')
    elif v.get("embed"):
        provider, src, thumb = embed_info(v["embed"])
        if v.get("poster"):
            thumb = f'videos/{v["poster"]}'
        img = f'<img src="{e(thumb)}" alt="" loading="lazy" onerror="this.remove()">' if thumb else ""
        media = (f'<a class="v-facade" href="{e(v["embed"])}" target="_blank" rel="noopener" '
                 f'data-embed="{e(src)}" data-title="{e(title)}">{img}{PLAY_ICON}'
                 f'<span class="sr-only">Play {e(title)} ({e(provider)} video)</span></a>')
    else:
        raise SystemExit(f'Video "{title}" needs a "file" or an "embed" link')
    platform = f'<p class="tag video">{e(v.get("platform") or "Video edit")}</p>'
    blurb = f'<p>{e(v["blurb"])}</p>' if v.get("blurb") else ""
    return f"""
      <article class="card video-card {shape} reveal" style="--i:{i}">
        <div class="v-media">{media}</div>
        <div class="card-body">{platform}<h3>{e(title)}</h3>{blurb}</div>
      </article>"""


def video_placeholder(i: int) -> str:
    return f"""
      <article class="card video-card vertical placeholder reveal" style="--i:{i}">
        <div class="v-media" aria-hidden="true">{PLAY_ICON}</div>
        <div class="card-body"><p class="tag video">Social media</p><h3>Video trailer coming soon</h3>
        <p>New edits are being added.</p></div>
      </article>"""


def video_section() -> str:
    cards = "".join(video_card(v, i % 4) for i, v in enumerate(c.VIDEO_EDITS))
    if not cards:
        cards = "".join(video_placeholder(i) for i in range(4))
    return f'<div class="video-grid">{cards}</div>'


APP_COLORS = ("sun", "coral", "mint", "sky")


def app_thumb(color: str, desktop: str = "", phone: str = "") -> str:
    """The app on a computer and a phone, over a bright backdrop. Decorative: the card text names the app.

    Without screenshots, the screens show a blank page outline.
    """
    def screen(shot: str) -> str:
        if not shot:
            return '<span class="app-blank"><i></i><i></i><i></i></span>'
        if not (ASSETS / shot).exists():
            raise SystemExit(f"App screenshot not found: assets/{shot}")
        return f'<img src="{e(shot)}" alt="" loading="lazy">'

    return (f'<div class="app-stage {color}" aria-hidden="true">'
            f'<div class="app-window"><div class="app-bar"><i></i><i></i><i></i></div>'
            f'<div class="app-screen">{screen(desktop)}</div></div>'
            f'<div class="app-phone"><div class="app-screen">{screen(phone)}</div></div></div>')


def app_card(a: dict, i: int = 0) -> str:
    color = a.get("color", APP_COLORS[i % len(APP_COLORS)])
    if color not in APP_COLORS:
        raise SystemExit(f'App "{a["name"]}": color must be one of {", ".join(APP_COLORS)}')
    return f"""
      <article class="card work app-card reveal" style="--i:{i}">
        {app_thumb(color, a.get("desktop", ""), a.get("phone", ""))}
        <div class="card-body">
          <p class="tag app">{e(a.get("status", "In progress"))}</p>
          <h3>{e(a["name"])}</h3>
          <p>{e(a["blurb"])}</p>
          <a class="domain stretched" href="{e(a["url"])}" target="_blank" rel="noopener">Try the demo<span class="sr-only"> of {e(a["name"])} (opens in a new tab)</span><span aria-hidden="true"> &#8599;</span></a>
        </div>
      </article>"""


def app_placeholder(i: int) -> str:
    return f"""
      <article class="card app-card reveal" style="--i:{i}">
        {app_thumb(APP_COLORS[i % len(APP_COLORS)])}
        <div class="card-body">
          <p class="tag app">In progress</p>
          <h3>App demo coming soon</h3>
          <p>The name, description and link will go here.</p>
        </div>
      </article>"""


def app_section() -> str:
    cards = "".join(app_card(a, i) for i, a in enumerate(c.APP_DEMOS))
    if not cards:
        cards = "".join(app_placeholder(i) for i in range(2))
    return f'<div class="app-grid">{cards}</div>'


_SECTION_NO = [0]


def section(id_: str, title: str, inner: str, lead: str = "") -> str:
    _SECTION_NO[0] += 1
    kicker = f'<p class="kicker reveal" aria-hidden="true">{_SECTION_NO[0]:02d} /</p>'
    lead_html = f'<p class="lead reveal">{e(lead)}</p>' if lead else ""
    return f"""
  <section id="{id_}" aria-labelledby="{id_}-h">
    <div class="wrap">
      {kicker}
      <h2 id="{id_}-h" class="reveal">{e(title)}</h2>
      {lead_html}
      {inner}
    </div>
  </section>"""


def render() -> str:
    _SECTION_NO[0] = 0
    s = c.SITE
    offer = "".join(
        f'<div class="card offer reveal" style="--i:{i}"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(c.OFFER)
    )
    skills = "".join(
        f'<div class="skill-group reveal"><h3>{e(g)}</h3><ul class="chips">'
        + "".join(f"<li>{e(x)}</li>" for x in items)
        + "</ul></div>"
        for g, items in c.SKILLS.items()
    )
    web = "".join(work_card(x, "web", i % 3) for i, x in enumerate(c.WEB_WORKS))
    seo = "".join(work_card(x, "seo", i % 3) for i, x in enumerate(c.SEO_WORKS))
    projects = "".join(
        f'<div class="card project reveal" style="--i:{i % 2}"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(c.PROJECTS)
    )
    jobs = "".join(
        f"""<li class="job reveal"><div class="job-head"><h3>{e(j['role'])}
        <span>at {e(j['org'])}</span></h3><span class="when">{e(j['when'])} · {e(j['where'])}</span></div>
        <ul>{''.join(f'<li>{e(p)}</li>' for p in j['points'])}</ul></li>"""
        for j in c.EXPERIENCE
    )
    nda_tpl = (
        '<aside class="nda reveal" aria-label="About confidential {kind} work">'
        '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" '
        'd="M12 1a5 5 0 0 0-5 5v3H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V11a2 2 0 0 0-2-2h-1V6a5 5 0 0 0-5-5Zm-3 8V6a3 3 0 0 1 6 0v3H9Zm3 4a2 2 0 0 1 1 3.73V19h-2v-2.27A2 2 0 0 1 12 13Z"/></svg>'
        f'<p>{e(c.NDA_NOTE)}</p></aside>'
    )
    nda_web = nda_tpl.replace("{kind}", "web development")
    nda_seo = nda_tpl.replace("{kind}", "SEO")
    web_n = c.PROJECTS_DELIVERED["web"]
    seo_n = c.PROJECTS_DELIVERED["seo"]
    total = web_n + seo_n

    def plus(n: int) -> str:  # 273 -> "270+"
        return f"{n // 10 * 10}+"

    total, web_n, seo_n = plus(total), plus(web_n), plus(seo_n)
    edu = "".join(f"<li>{e(x)}</li>" for x in c.EDUCATION)
    phone = (
        f'<a href="tel:{e(s["phone"].replace(" ", ""))}">{e(s["phone"])}</a>' if s["phone"] else ""
    )
    cv_link = (
        '<a class="btn ghost" href="William_Lopez_CV.pdf" download>Download CV</a>'
        if (ASSETS / "William_Lopez_CV.pdf").exists() else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{e(s['name'])} | {e(s['title'])}</title>
<meta name="description" content="{e(s['tagline'])}">
<meta property="og:title" content="{e(s['name'])} | {e(s['title'])}">
<meta property="og:description" content="{e(s['tagline'])}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://williammainitlopez-ai.github.io/projects/william-lopez.jpg">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="stylesheet" href="style.css">
<script>
  document.documentElement.classList.add("js");
  // Turn on animations only when the visitor hasn't asked for reduced motion.
  if (window.matchMedia && !matchMedia("(prefers-reduced-motion: reduce)").matches
      && "IntersectionObserver" in window) {{
    document.documentElement.classList.add("anim");
    // Safety net: if the animation library fails to load, show everything.
    window.addEventListener("load", function () {{
      if (!window.gsap) document.documentElement.classList.remove("anim");
    }});
  }}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header class="nav">
  <div class="wrap nav-inner">
    <a class="logo" href="#main"><img src="logo-mark.png" width="94" height="48" alt="William Lopez logo"><span class="sr-only">, back to top</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-menu">
      <span class="menu-icon" aria-hidden="true"><span></span><span></span></span>
      <span class="menu-label">Menu</span>
    </button>
    <nav id="site-menu" aria-label="Main">
      <a href="#about">About</a>
      <a href="#web-works">Web works</a>
      <a href="#apps">{e(c.APPS_MENU)}</a>
      <a href="#seo-works">SEO works</a>
      <a href="#video-edits">Video edits</a>
      <a href="#experience">Experience</a>
      <a class="nav-cta" href="#contact">Contact</a>
    </nav>
  </div>
</header>

<main id="main" tabindex="-1">
  <section class="hero" aria-labelledby="hero-h">
    <div class="hero-glow" aria-hidden="true"></div>
    {hero_bg()}
    <button class="bg-toggle" type="button" aria-label="Pause background animation">
      <svg class="i-pause" aria-hidden="true" viewBox="0 0 24 24" width="16" height="16"><path fill="currentColor" d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg>
      <svg class="i-play" aria-hidden="true" viewBox="0 0 24 24" width="16" height="16"><path fill="currentColor" d="M8 5.5v13l11-6.5z"/></svg>
      <span class="bg-toggle-text">Pause</span>
    </button>
    <div class="wrap hero-grid">
      <div class="hero-text">
      <p class="status"><span class="dot" aria-hidden="true"></span>Available to join immediately · {e(s['location'])}</p>
      <h1 id="hero-h" aria-label="{e(s['name'])}">{split_chars(s['name'])}</h1>
      <p class="role">{e(s['title'])}</p>
      <p class="tagline">{e(s['tagline'])}</p>
      <div class="actions">
        <a class="btn" href="#web-works">See my work</a>
        <a class="btn ghost" href="mailto:{e(s['email'])}">Email me<span class="sr-only"> at {e(s['email'])}</span></a>
        {cv_link}
      </div>
      <ul class="facts">
        <li>{counter(total)} projects delivered</li>
        <li>{counter(web_n)} web development projects</li>
        <li>{counter(seo_n)} SEO projects</li>
        <li>{counter(s['years'])} years experience</li>
      </ul>
      </div>
      <div class="hero-photo">
        <picture>
          <source srcset="william-lopez.webp" type="image/webp">
          <img src="william-lopez.jpg" width="640" height="640" fetchpriority="high"
               alt="William Lopez smiling with arms crossed, in a green shirt, in an IT office with server racks and monitors">
        </picture>
      </div>
    </div>
  </section>
{section("about", "What I bring", f'<div class="grid four">{offer}</div>', c.SUMMARY)}
{section("web-works", "Web development works", f'{nda_web}<div class="grid three">{web}</div>',
         "WordPress, Shopify and Webflow builds: themes, stores, memberships and integrations.")}
{section("apps", c.APPS_TITLE, app_section(), c.APPS_LEAD)}
{section("seo-works", "SEO works", f'{nda_seo}<div class="grid three">{seo}</div>',
         "Technical audits, on-page optimization, site architecture and GA4 / Tag Manager tracking.")}
{section("video-edits", "Social media video posting edits", video_section(), c.VIDEO_EDITS_LEAD)}
{section("projects", "Selected projects", f'<div class="grid two">{projects}</div>')}
{section("skills", "Skills", f'<div class="grid three">{skills}</div>')}
{section("experience", "Experience", f'<ol class="timeline">{jobs}</ol><h3 class="sub">Education</h3><ul class="edu">{edu}</ul>')}
  <section id="contact" class="contact" aria-labelledby="contact-h">
    <div class="wrap">
      <h2 id="contact-h">Let's work together</h2>
      <p class="lead">{e(s['availability'])}.</p>
      <p class="contact-lines">
        <a href="mailto:{e(s['email'])}">{e(s['email'])}</a>
        {phone}
        <span>{e(s['location'])}</span>
      </p>
      <p class="muted">{e(s['languages'])}</p>
    </div>
  </section>
</main>
<footer><div class="wrap">
  <img class="footer-logo" src="logo-full.png" width="220" height="156" alt="William Lopez logo: Web, SEO, IT" loading="lazy">
  <p>© {date.today().year} {e(s['name'])} · Built with Python</p>
</div></footer>
<div class="progress" aria-hidden="true"></div>
<script src="gsap.min.js" defer></script>
<script src="ScrollTrigger.min.js" defer></script>
<script src="motion.js" defer></script>
<script src="ui.js" defer></script>
<script src="video.js" defer></script>
</body>
</html>
"""


def build() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(render(), encoding="utf-8")
    shutil.copyfile(ROOT / "style.css", OUT / "style.css")
    shutil.copyfile(ROOT / "motion.js", OUT / "motion.js")
    shutil.copyfile(ROOT / "ui.js", OUT / "ui.js")
    shutil.copyfile(ROOT / "video.js", OUT / "video.js")
    (OUT / ".nojekyll").write_text("")
    for f in ASSETS.glob("*") if ASSETS.exists() else []:
        if f.is_file():
            shutil.copyfile(f, OUT / f.name)
    if VIDEOS.is_dir():
        for f in VIDEOS.iterdir():
            mb = f.stat().st_size / 1_000_000
            if mb > VIDEO_WARN_MB:
                print(f"WARNING: docs/videos/{f.name} is {mb:.0f} MB. Compress it, or host it on "
                      "YouTube/Vimeo and use an embed link (GitHub rejects files over 100 MB).")
    print(f"Built {OUT / 'index.html'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--serve", action="store_true", help="preview at http://localhost:8000")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    build()
    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print(f"Serving on http://localhost:{args.port}  (Ctrl+C to stop)")
        try:
            http.server.ThreadingHTTPServer(("", args.port), handler).serve_forever()
        except KeyboardInterrupt:
            sys.exit(0)


if __name__ == "__main__":
    main()
