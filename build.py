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
from urllib.parse import quote, urlparse

import content as c

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
ASSETS = ROOT / "assets"


def e(text: str) -> str:
    return escape(text, quote=True)


def domain(url: str) -> str:
    host = urlparse(url).netloc
    return host[4:] if host.startswith("www.") else host


def initials(name: str) -> str:
    words = [w for w in name.replace("-", " ").split() if w[0].isalnum()]
    return "".join(w[0] for w in words[:2]).upper()


HERO_CHART = """<div class="hero-chart" aria-hidden="true">
          <svg viewBox="0 0 200 120" width="200" height="120" focusable="false">
            <defs>
              <linearGradient id="barg" x1="0" y1="1" x2="0" y2="0">
                <stop offset="0" stop-color="#2b7bff"/><stop offset="1" stop-color="#22d3ee"/>
              </linearGradient>
              <linearGradient id="lineg" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0" stop-color="#ffb020"/><stop offset="1" stop-color="#ff7a00"/>
              </linearGradient>
            </defs>
            <g class="grid-lines" stroke="rgba(255,255,255,.08)" stroke-width="1">
              <line x1="10" y1="30" x2="190" y2="30"/><line x1="10" y1="60" x2="190" y2="60"/>
              <line x1="10" y1="90" x2="190" y2="90"/>
            </g>
            <g class="bars" fill="url(#barg)">
              <rect x="22" y="84" width="18" height="26" rx="3"/>
              <rect x="52" y="72" width="18" height="38" rx="3"/>
              <rect x="82" y="64" width="18" height="46" rx="3"/>
              <rect x="112" y="48" width="18" height="62" rx="3"/>
              <rect x="142" y="34" width="18" height="76" rx="3"/>
            </g>
            <path class="trend" d="M14 96 C 50 88, 70 78, 95 66 S 150 40, 180 18" fill="none"
                  stroke="url(#lineg)" stroke-width="4" stroke-linecap="round"/>
            <path class="arrow" d="M170 14 L184 15 L179 28" fill="none" stroke="#ff7a00" stroke-width="4"
                  stroke-linecap="round" stroke-linejoin="round"/>
            <circle class="pulse-dot" cx="180" cy="18" r="5" fill="#ffd166"/>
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
      <a href="#seo-works">SEO works</a>
      <a href="#experience">Experience</a>
      <a class="nav-cta" href="#contact">Contact</a>
    </nav>
  </div>
</header>

<main id="main" tabindex="-1">
  <section class="hero" aria-labelledby="hero-h">
    <div class="hero-glow" aria-hidden="true"></div>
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
        {HERO_CHART}
      </div>
    </div>
  </section>
{section("about", "What I bring", f'<div class="grid four">{offer}</div>', c.SUMMARY)}
{section("web-works", "Web development works", f'{nda_web}<div class="grid three">{web}</div>',
         "WordPress, Shopify and Webflow builds: themes, stores, memberships and integrations.")}
{section("seo-works", "SEO works", f'{nda_seo}<div class="grid three">{seo}</div>',
         "Technical audits, on-page optimization, site architecture and GA4 / Tag Manager tracking.")}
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
</body>
</html>
"""


def build() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(render(), encoding="utf-8")
    shutil.copyfile(ROOT / "style.css", OUT / "style.css")
    shutil.copyfile(ROOT / "motion.js", OUT / "motion.js")
    shutil.copyfile(ROOT / "ui.js", OUT / "ui.js")
    (OUT / ".nojekyll").write_text("")
    for f in ASSETS.glob("*") if ASSETS.exists() else []:
        shutil.copyfile(f, OUT / f.name)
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
