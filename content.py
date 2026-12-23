"""All portfolio content lives here. Edit this file, then run `python build.py`."""

SITE = {
    "name": "William Lopez",
    "title": "Web Developer · SEO Specialist · IT Specialist",
    "tagline": "One hire who can build your website, bring it traffic, and keep your systems running.",
    "location": "Al Sadd, Doha, Qatar",
    "email": "william.mainit.lopez@gmail.com",
    # Left blank on purpose: a public site exposes the number to scrapers.
    # Fill in if you want a phone number shown.
    "phone": "",
    "availability": "Qatar resident · Transferable visa with NOC · Available immediately",
    "languages": "English (Fluent) · Filipino (Native)",
    "years": "13+",
}

SUMMARY = (
    "I have 13+ years building and supporting business websites for agencies and "
    "international clients, including 12+ years as the sole senior web developer at one "
    "agency. I build WordPress, Shopify and Webflow sites with payments, memberships and "
    "integrations, grow them with technical SEO and GA4 tracking, and support the IT behind "
    "them: users, access, networks, hosting and backups."
)

OFFER = [
    ("Websites & stores that work",
     "Custom WordPress themes, Shopify stores, Webflow builds, Stripe payments, bookings and CRM integrations."),
    ("More visibility & leads",
     "Keyword research, technical SEO audits, on-page optimization, GA4, Search Console and Tag Manager setup."),
    ("Reliable day-to-day IT",
     "Windows/macOS support, Active Directory, email, LAN and Wi-Fi, hosting, DNS, SSL, backups and security updates."),
    ("Clear communication",
     "I explain technical issues in plain language, write guides for staff and work directly with managers and clients."),
]

SKILLS = {
    "Web Development & E-commerce": [
        "WordPress", "Elementor Pro", "Shopify", "Webflow", "Wix", "Squarespace", "Magento",
        "PHP", "JavaScript", "HTML5", "CSS3", "Figma / PSD to code", "Stripe", "Outseta",
        "REST APIs", "Membership & e-learning",
    ],
    "SEO & Digital Marketing": [
        "Technical SEO audits", "On-page & off-page SEO", "Keyword research", "Link building",
        "Site architecture", "Conversion audits", "GA4", "Search Console", "Tag Manager",
        "Campaign tracking",
    ],
    "IT Support & Systems": [
        "Windows / macOS / Linux", "Active Directory", "Email admin", "LAN & Wi-Fi",
        "cPanel / Plesk", "Cloud hosting", "DNS & SSL", "Backups & migrations",
        "Security hardening", "Asset & license tracking",
    ],
}

# Projects delivered (folder counts from William's project archives + 50 older projects each).
PROJECTS_DELIVERED = {"web": 59 + 68 + 50, "seo": 114 + 50}  # web incl. 68 Envero Media folders

# Shown at the top of both work sections.
NDA_NOTE = (
    "Most of my web development and SEO projects are covered by non-disclosure agreements (NDAs), "
    "so the sites below are a selection of work I'm able to share publicly. "
    "Happy to walk you through more examples, within those agreements, on a call."
)

# Showcase sites. "name" and "blurb" are display text; edit freely.
WEB_WORKS = [
    {"url": "http://broco-rankin.com/", "name": "Broco-Rankin", "blurb": "Corporate website"},
    {"url": "https://shop.broco-rankin.com/", "name": "Broco-Rankin Shop", "blurb": "E-commerce store"},
    {"url": "https://www.atvlasvegas.com/", "name": "ATV Las Vegas", "blurb": "Tours & bookings website"},
    {"url": "https://retrojunkiebar.com/", "name": "Retro Junkie Bar", "blurb": "Hospitality website"},
    {"url": "https://implantmentorline.com/", "name": "Implant Mentorline", "blurb": "Membership & e-learning platform"},
    {"url": "http://digencore.com/", "name": "Digencore", "blurb": "Business website"},
    {"url": "https://knewtmedia.com/", "name": "Knewt Media", "blurb": "Agency website"},
    {"url": "https://baralliancenashville.com/", "name": "Bar Alliance Nashville", "blurb": "Association website"},
    {"url": "https://www.erm-asia.com/", "name": "ERM Asia", "blurb": "Corporate website"},
]

# Apps William is building. Rename the section or its menu link here.
APPS_TITLE = "Everyday Apps"
APPS_MENU = "Apps"
APPS_LEAD = (
    "Apps I'm building to make everyday work easier. "
    "They're still in progress and use sample data, so feel free to click around."
)
# Each entry: "name", "url" and "blurb", plus:
#   "desktop": screenshot in assets/, 16:10 (e.g. 1280x800), shown in the browser window
#   "phone":   screenshot in assets/, 9:19 (e.g. 390x823), shown in the phone
#   "color":   thumbnail backdrop: "sun", "coral", "mint" or "sky"
#   "status":  optional, defaults to "In progress"
# While the list is empty, the section shows two "coming soon" placeholder cards.
APP_DEMOS = [
    {"name": "Fleet Command", "url": "https://williammainitlopez-ai.github.io/fleet-command-demo/",
     "blurb": "Vehicles, drivers, trips and maintenance for a transport team, on one dashboard.",
     "desktop": "app-fleet-command-desktop.webp", "phone": "app-fleet-command-phone.webp", "color": "sun"},
    # Links to the dashboard: on 2026-12-23 the /assistant/ page still said "This page isn't built yet".
    {"name": "AdminFlow AI", "url": "https://williammainitlopez-ai.github.io/adminflow-ai/",
     "blurb": "The day's schedule, emails, tasks and documents for an office team, on one dashboard.",
     "desktop": "app-adminflow-ai-desktop.webp", "phone": "app-adminflow-ai-phone.webp", "color": "coral"},
]

SEO_WORKS = [
    {"url": "https://www.amco-group.co.uk/", "name": "AMCO Group", "blurb": "SEO for UK engineering group"},
    {"url": "https://inkwellyearbooks.com/", "name": "Inkwell Yearbooks", "blurb": "SEO for yearbook publisher"},
    {"url": "https://www.blaircadell.com/", "name": "Blair Cadell", "blurb": "SEO for law firm"},
    {"url": "https://www.buildingrestorationandcleaning.co.uk/", "name": "Building Restoration & Cleaning", "blurb": "Local SEO, UK"},
    {"url": "https://www.enablelaw.com/", "name": "Enable Law", "blurb": "SEO for law firm"},
    {"url": "https://www.remondis-uk.com/", "name": "REMONDIS UK", "blurb": "SEO for recycling & waste services"},
    {"url": "https://www.itekcomputersolutions.co.uk/", "name": "iTek Computer Solutions", "blurb": "SEO for IT services"},
]

# "Social media video posting edits": short video trailers.
# Each entry uses ONE of these sources:
#   "file":  an MP4 in docs/videos/ (keep each under ~20 MB; GitHub rejects files over 100 MB).
#            Optional "poster": a JPG/WebP in docs/videos/ shown before play.
#   "embed": a YouTube (incl. Shorts) or Vimeo link, for longer videos.
# "format" is "vertical" (9:16, Reels/TikTok/Shorts, the default) or "wide" (16:9).
# While the list is empty, the section shows "coming soon" placeholder cards.
VIDEO_EDITS_LEAD = "Short video trailers I edited for social media posts, in vertical (9:16) and cinematic (16:9) formats."
VIDEO_EDITS = [
    {"title": "Ako Ang Bagyo", "platform": "Music trailer", "blurb": "56-second vertical edit for social media.",
     "file": "ako-ang-bagyo-trailer.mp4", "poster": "ako-ang-bagyo-trailer.jpg"},
    {"title": "DILAW", "platform": "Cinematic trailer", "format": "wide",
     "blurb": "Official trailer: a one-minute cinematic edit with story captions.",
     "file": "dilaw-trailer.mp4", "poster": "dilaw-trailer.jpg"},
    {"title": "The Family He Dreamed Of", "platform": "Cinematic trailer", "format": "wide",
     "blurb": "83-second cinematic trailer with story captions.",
     "file": "the-family-he-dreamed-of-trailer.mp4", "poster": "the-family-he-dreamed-of-trailer.jpg"},
    {"title": "Finally", "platform": "Vertical trailer", "blurb": "One-minute vertical edit for social media.",
     "file": "finally-trailer.mp4", "poster": "finally-trailer.jpg"},
]

PROJECTS = [
    ("Paid-course & membership platform", "Webflow, Outseta and Stripe: subscriptions, gated courses, member dashboards and course bundles."),
    ("Shopify e-commerce store", "Built and maintained the store alongside the client's WordPress sites."),
    ("SEO site restructure", "Redesigned URL architecture with UX and IT teams, backed by GA4 and Tag Manager tracking."),
    ("Corporate website revamp", "Full WordPress and Elementor redesign of an agency website."),
]

EXPERIENCE = [
    {"role": "Senior Web Developer", "org": "Envero Media LLC", "where": "Remote", "when": "Nov 2013 – Present",
     "points": [
         "Sole senior web developer, owning development, maintenance and support for a large portfolio of client sites in membership, e-learning and event marketing.",
         "Custom responsive WordPress themes from Figma and PSD, plus Elementor Pro and Webflow sites, from design through launch.",
         "Built a paid-course and membership platform in Webflow with Outseta and Stripe.",
         "Manage hosting, DNS, SSL, migrations and production troubleshooting.",
     ]},
    {"role": "SEO Specialist", "org": "Miint Marketing", "where": "Remote", "when": "Jun 2024 – Jan 2026",
     "points": [
         "Led keyword research, content optimization and on-page SEO across multiple client accounts.",
         "Ran technical SEO audits (crawlability, indexing, metadata, site speed) and shipped fixes with developers.",
         "Set up and validated GA4 and Google Tag Manager for accurate campaign and conversion tracking.",
         "Restructured URL architecture with UX and IT teams; mentored junior SEO staff.",
     ]},
    {"role": "WordPress Developer (Part-time)", "org": "Techdaddy Phil.", "where": "Hybrid", "when": "Apr 2021 – Aug 2026",
     "points": [
         "Built membership features: login flows, protected content and custom login pages.",
         "Integrated payments, booking systems and marketing platforms to automate client workflows.",
         "Plugin updates, security hardening, speed optimization and training guides for clients.",
     ]},
    {"role": "Web Developer", "org": "Romulus Dynamics", "where": "Remote", "when": "Aug 2020 – Apr 2021",
     "points": [
         "Developed a Shopify store alongside custom WordPress websites.",
         "Built REST APIs and backend services for web and mobile apps; managed App Store and Google Play releases.",
     ]},
    {"role": "Web Developer", "org": "ConsultWebs", "where": "Remote", "when": "Mar 2014 – Aug 2016",
     "points": ["Customized WordPress websites for law firms, added on-page SEO metadata and fixed cross-browser issues."]},
    {"role": "Web Designer / Developer", "org": "Tate Publishing Inc.", "where": "On-site", "when": "Jan 2012 – Nov 2013",
     "points": ["Designed mockups and turned them into responsive WordPress themes with third-party integrations."]},
    {"role": "IT Specialist", "org": "Ripe Concepts Inc.", "where": "On-site", "when": "Sep 2009 – Jan 2012",
     "points": [
         "Supported Windows, macOS and Linux users; managed Active Directory accounts and company email.",
         "Maintained the office network, hardware lifecycle, software licenses, backups and security.",
     ]},
    {"role": "Executive Assistant", "org": "King Abdullah University of Science & Technology", "where": "Saudi Arabia", "when": "2008 – 2009",
     "points": ["Supported IT asset management, user access administration and basic network security."]},
]

EDUCATION = [
    "Bachelor of Science in Computer Science — Saint Paul College / University of Cebu",
    "BS Information Technology coursework — University of Cebu",
    "Associate in Computer Programming — Saint Paul College",
]
