#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NanoShield UAE — static site builder.
Run:  python3 build.py
Outputs every .html page at the project root, plus sitemap.xml, robots.txt,
assets/js/config.js (form + WhatsApp config) and api/send.php.
"""
import json, os, re, shutil, html, datetime
from urllib.parse import quote

from site_data import (icon, NAV, FOOTER_NAV, SERVICES, FAQS, GALLERY,
                       GALLERY_CATS, ICONS)

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8"))
C = CFG["company"]
F = CFG["forms"]
YE = datetime.date.today().year
UPDATED = "26 November 2026"


def esc(s):
    return html.escape(str(s), quote=True)


# --------------------------------------------------------------------- URLs
def P(url, depth=0):
    """Resolve a site-relative URL for pages at a given folder depth."""
    if not url or url.startswith(("http", "mailto:", "tel:", "#", "data:")):
        return url
    return ("../" * depth) + url


def absurl(url):
    return C["domain"].rstrip("/") + "/" + url.lstrip("/")


# --------------------------------------------------------------------- head
FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='15' fill='%23092B55'/%3E"
    "%3Cpath d='M32 13l14 5v12c0 10-6.6 16.4-14 19-7.4-2.6-14-9-14-19V18z' fill='none' stroke='%2312B8C5' stroke-width='3.4' stroke-linejoin='round'/%3E"
    "%3Cpath d='m25 31 5 5 10-10' fill='none' stroke='%23fff' stroke-width='3.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"
)


def head(title, desc, canonical, depth=0, og_image="assets/img/hero-technician.jpg",
         jsonld=None, extra_css="", body_class=""):
    ld = ""
    for block in (jsonld or []):
        ld += '\n  <script type="application/ld+json">' + json.dumps(block, ensure_ascii=False, indent=None) + "</script>"
    return f"""<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
  <meta charset="utf-8">
  <script>document.documentElement.className="js";</script>
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{absurl(canonical)}">
  <meta name="theme-color" content="#092B55">
  <meta name="robots" content="index, follow, max-image-preview:large">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(C['name'])}">
  <meta property="og:locale" content="en_AE">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{absurl(canonical)}">
  <meta property="og:image" content="{absurl(og_image)}">
  <meta property="og:image:alt" content="{esc(C['name'])} — {esc(C['tagline'])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{absurl(og_image)}">

  <link rel="icon" href="{FAVICON}" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{P('assets/img/hero-technician.jpg', depth)}">
  <link rel="preload" href="{P('assets/fonts/PlusJakartaSans-700-normal-latin.woff2', depth)}" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{P('assets/fonts/Inter-400-normal-latin.woff2', depth)}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{P('assets/fonts/fonts.css', depth)}">
  <link rel="stylesheet" href="{P('assets/css/style.css', depth)}">
  {extra_css}{ld}
</head>
<body{f' class="{body_class}"' if body_class else ''}>"""


# --------------------------------------------------------------------- header
def logo(depth, cls=""):
    return f"""<a href="{P('index.html', depth)}" class="logo {cls}">
          <span class="logo__mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
              <path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>
              <path d="m9 12 2 2 4-4" stroke="#7FF0F7"/>
            </svg>
          </span>
          <span class="logo__text">
            <svg class="logo__wordmark" viewBox="0 0 178 26" role="img" aria-label="NanoShield UAE">
              <text x="0" y="11.5" class="logo__wm-main">Nano<tspan class="logo__wm-accent">Shield</tspan><tspan dx="4.2">UAE</tspan></text>
              <text x="0.5" y="24" class="logo__wm-sub">CLEAN · RESTORE · PROTECT</text>
            </svg>
          </span>
        </a>"""


def header(current, depth):
    links = ""
    for href, label, full in NAV:
        cur = ' aria-current="page"' if current == href else ""
        links += f'<a class="nav__link" href="{P(href, depth)}"{cur}>{label}</a>'
    mob = ""
    for href, label, full in NAV:
        cur = ' aria-current="page"' if current == href else ""
        mob += (f'<a href="{P(href, depth)}"{cur}>{full}{icon("arrow-right")}</a>')
    return f"""<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="container">
    <nav class="nav" aria-label="Main">
      {logo(depth)}
      <div class="nav__links">{links}</div>
      <div class="nav__actions">
        <a class="nav__wa" data-wa aria-label="Chat with {esc(C['name'])} on WhatsApp" title="WhatsApp us">
          {icon('whatsapp')}
        </a>
        <a class="btn btn--sm btn--quote" href="{P('quote.html', depth)}">Get a Free Quote {icon('arrow-right')}</a>
        <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="mobile-nav" aria-label="Open menu"><span></span></button>
      </div>
    </nav>
  </div>
</header>
<div class="mobile-nav" id="mobile-nav" aria-hidden="true">
  <nav class="mobile-nav__list" aria-label="Mobile">
    {mob}
  </nav>
  <div class="mobile-nav__cta">
    <a class="btn btn--block" href="{P('quote.html', depth)}">Get a Free Quote {icon('arrow-right')}</a>
    <a class="btn btn--whatsapp btn--block" data-wa href="{wa_href()}">{icon('whatsapp')} Chat on WhatsApp</a>
  </div>
  <div class="mobile-nav__meta">
    <a href="tel:{C['phoneHref']}">{esc(C['phone'])}</a>
    <a href="mailto:{C['email']}">{esc(C['email'])}</a>
    <span>Serving all seven emirates</span>
  </div>
</div>
<main id="main">"""


# --------------------------------------------------------------------- footer
def footer(depth):
    quick = "".join(f'<li><a href="{P(h, depth)}">{icon("chevron-right")}{l}</a></li>' for h, l in FOOTER_NAV)
    svcs = "".join(
        f'<li><a href="{P("services/" + s["slug"] + ".html", depth)}">{icon("chevron-right")}{s["name"]}</a></li>'
        for s in SERVICES)
    socials = ""
    for key, label in (("instagram", "Instagram"), ("facebook", "Facebook"),
                       ("linkedin", "LinkedIn"), ("tiktok", "TikTok")):
        url = (C["social"].get(key) or "").strip()
        # Never render a social icon without a real profile URL (no homepage placeholders).
        if not url or url.rstrip("/").count("/") < 3:
            continue
        socials += (f'<a class="social" href="{esc(url)}" target="_blank" rel="noopener noreferrer" '
                    f'aria-label="{esc(C["name"])} on {label} (opens in a new tab)">{icon(key)}</a>')
    return f"""</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer__top">
      <div class="footer__brand">
        {logo(depth)}
        <p>{esc(C['name'])} provides premium cleaning, restoration and nano-coating solutions for homes and commercial spaces across the UAE. Specialist care for the surfaces you use every day — delivered with precision.</p>
        <div class="socials">{socials}</div>
      </div>
      <div>
        <h2 class="footer__h">Company</h2>
        <ul class="footer__list">{quick}</ul>
      </div>
      <div>
        <h2 class="footer__h">Services</h2>
        <ul class="footer__list">{svcs}</ul>
      </div>
      <div class="footer__contact-col">
        <h2 class="footer__h">Contact</h2>
        <ul class="footer__contact">
          <li>{icon('phone')}<span><a href="tel:{C['phoneHref']}">{esc(C['phone'])}</a></span></li>
          <li>{icon('whatsapp')}<span><a data-wa href="{wa_href()}">WhatsApp our team</a></span></li>
          <li>{icon('mail')}<span><a href="mailto:{C['email']}">{esc(C['email'])}</a></span></li>
          <li>{icon('map-pin')}<span>Serving {esc(', '.join(C['serviceAreas']))}</span></li>
          <li>{icon('clock')}<span>{esc(C['hours'])}</span></li>
        </ul>
        <a class="btn btn--sm btn--whatsapp" style="margin-top:1.2rem" data-wa href="{wa_href()}">{icon('whatsapp')} Start a chat</a>
      </div>
    </div>
    <div class="footer__bottom">
      <p style="margin:0">© {YE} {esc(C['name'])}. All Rights Reserved.</p>
      <nav aria-label="Legal">
        <a href="{P('privacy-policy.html', depth)}">Privacy Policy</a>
        <a href="{P('terms.html', depth)}">Terms &amp; Conditions</a>
        <a href="{P('gallery.html', depth)}">Our Projects</a>
        <a href="{P('contact.html', depth)}">Contact</a>
      </nav>
    </div>
  </div>
</footer>

<aside class="page-tools" aria-label="Quick contact">
  <a class="wa-fab" data-wa href="{wa_href()}" aria-label="Chat with us on WhatsApp">
    {icon('whatsapp')}<span>Chat with us</span>
  </a>
  <button class="to-top" type="button" aria-label="Back to top">{icon('arrow-up')}</button>
</aside>
<script src="{P('assets/js/config.js', depth)}"></script>
<script src="{P('assets/js/main.js', depth)}" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------- JSON-LD
def org_ld():
    return {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "@id": absurl("#business"),
        "name": C["name"],
        "url": C["domain"],
        "image": absurl("assets/img/hero-technician.jpg"),
        "logo": absurl("assets/img/hero-technician.jpg"),
        "description": ("Premium cleaning, deep cleaning, upholstery care, restoration and nano-coating "
                        "solutions for residential and commercial spaces across the United Arab Emirates."),
        "slogan": C["tagline"],
        "telephone": C["phone"],
        "email": C["email"],
        "address": {
            "@type": "PostalAddress",
            "addressLocality": C["addressLocality"],
            "addressRegion": C["addressRegion"],
            "addressCountry": C["addressCountry"],
        },
        "areaServed": [{"@type": "City", "name": a} for a in C["serviceAreas"]],
        "sameAs": [v for v in C["social"].values() if v],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Cleaning & surface protection services",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"],
                 "url": absurl("services/" + s["slug"] + ".html")}} for s in SERVICES
            ],
        },
    }


def faq_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items],
    }


def crumbs_ld(trail):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name,
             **({"item": absurl(url)} if url else {})}
            for i, (name, url) in enumerate(trail)
        ],
    }



def rimg(img, depth, alt, cls="", sizes="(max-width:720px) 92vw, (max-width:1024px) 46vw, 40vw",
         eager=False, w=1440, h=960, style=""):
    """Responsive <img> with srcset/widths for the generated variants."""
    base = img[:-4]
    srcset = ", ".join(f"{P('assets/img/' + base + '-' + str(wd) + '.jpg', depth)} {wd}w"
                       for wd in (480, 760, 1200, 1440))
    loading = ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
    cl = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return (f'<img src="{P("assets/img/" + img, depth)}" srcset="{srcset}" sizes="{sizes}"'
            f' alt="{esc(alt)}" width="{w}" height="{h}"{cl}{st}{loading}>')

# --------------------------------------------------------------------- pieces
def page_hero(title, text, trail, depth, image=None, actions=""):
    cr = ""
    for i, (name, url) in enumerate(trail):
        if i:
            cr += icon("chevron-right")
        cr += f'<a href="{P(url, depth)}">{esc(name)}</a>' if url else f"<span>{esc(name)}</span>"
    split = " page-hero--split" if image else ""
    media = ""
    if image:
        media = (f'<div class="page-hero__img">{rimg(image, depth, title, sizes="(max-width:1024px) 92vw, 46vw", eager=True)}</div>')
    inner = (f'<div class="page-hero__inner{" page-hero__inner--split" if image else ""}">'
             f'<div><nav class="crumbs" aria-label="Breadcrumb">{cr}</nav>'
             f'<h1>{title}</h1><p>{text}</p>{actions}</div>{media}</div>')
    return f"""<section class="page-hero{split}">
  <div class="container">{inner}</div>
</section>"""


def section_head(eyebrow, title, text="", center=False, light=False):
    cls = " section-head--center" if center else ""
    eb = " eyebrow--center" if center else ""
    if light:
        eb += " eyebrow--light"
    t = f"<p>{text}</p>" if text else ""
    return (f'<div class="section-head{cls}"><span class="eyebrow{eb}">{eyebrow}</span>'
            f"<h2>{title}</h2>{t}</div>")


def svc_card(s, depth, reveal_delay=0):
    ticks = "".join(f"<li>{icon('check')}<span>{b[0]}</span></li>" for b in s["benefits"][:3])
    d = f' data-reveal-delay="{reveal_delay}"' if reveal_delay else ""
    return f"""<article class="svc-card" data-reveal{d}>
      <div class="svc-card__top">
        <div class="svc-card__media">
          {rimg(s['image'], depth, s['name'] + " in the UAE — professional " + s['name'].lower() + " by " + C['name'], sizes='(max-width:720px) 92vw, (max-width:1024px) 46vw, 30vw')}
        </div>
        <span class="svc-card__badge">{esc(s['badge'])}</span>
        <span class="svc-card__icon">{icon(s['icon'])}</span>
      </div>
      <div class="svc-card__body">
        <h3><a class="svc-card__title-link" href="{P('services/' + s['slug'] + '.html', depth)}">{esc(s['name'])}</a></h3>
        <p>{esc(s['short'])}</p>
        <ul class="svc-card__list">{ticks}</ul>
        <div class="svc-card__foot">
          <a class="text-link" href="{P('services/' + s['slug'] + '.html', depth)}">View service {icon('arrow-right')}</a>
          <a class="btn btn--sm btn--ghost" href="{P('quote.html?service=' + s['slug'], depth)}">Get a quote</a>
        </div>
      </div>
    </article>"""


WA_ICON = icon("whatsapp")


def wa_href(message=None):
    """Server-rendered WhatsApp URL (works without JS; enriched by config.js)."""
    num = re.sub(r"\D", "", str(C["whatsapp"]))
    msg = message or C["whatsappMessage"]
    return "https://wa.me/" + num + "?text=" + quote(msg)


def cta_band(title, text, depth, primary=("Get a Free Quote", "quote.html"), wa=True):
    wa_btn = (f'<a class="btn btn--glass" data-wa href="{wa_href()}">{WA_ICON} WhatsApp us</a>' if wa else "")
    return f"""<section class="section section--tight">
  <div class="container">
    <div class="cta-band" data-reveal>
      <div class="cta-band__inner">
        <div>
          <h2>{title}</h2>
          <p>{text}</p>
        </div>
        <div class="cta-band__actions">
          <a class="btn btn--white btn--lg" href="{P(primary[1], depth)}">{primary[0]} {icon('arrow-right')}</a>
          {wa_btn}
        </div>
      </div>
    </div>
  </div>
</section>"""


# --------------------------------------------------------------------- forms
SERVICE_OPTIONS = [(s["slug"], s["name"]) for s in SERVICES] + [
    ("multiple-services", "Multiple services"),
    ("not-sure", "Not sure yet — please advise"),
]
PROPERTY_TYPES = [("Residential", "Residential"), ("Commercial", "Commercial")]
TIME_SLOTS = ["Morning (8:00 – 12:00)", "Afternoon (12:00 – 16:00)",
              "Evening (16:00 – 20:00)", "Flexible — any time"]


def field(name, label, kind="text", required=False, prefix="f", placeholder="", rules="",
          options=None, value="", hint="", autocomplete="", textarea=False, extra=""):
    fid = f"{prefix}-{name}"
    req = ' <span class="req">*</span>' if required else ""
    hint_html = f'<span class="hint">{hint}</span>' if hint else ""
    rattrs = f' data-rules="{rules}"' if rules else ""
    extra = (" " + extra.strip()) if extra.strip() else ""
    lab = (f'<span class="hint" id="{fid}-h">{hint}</span>' if not label else "")
    lbl = f'<label for="{fid}">{label}{req}</label>' if label else ""
    ac = f' autocomplete="{autocomplete}"' if autocomplete else ""
    dl = f' data-label="{label or name}"'
    aria = f' aria-describedby="{fid}-h"' if hint else ""
    if textarea:
        ctrl = (f'<textarea class="textarea" id="{fid}" name="{name}" placeholder="{esc(placeholder)}"'
                f'{rattrs}{dl}{aria}{ac} {extra}></textarea>')
    elif options:
        opts = '<option value="">Please select…</option>'
        for val, lab_o in options:
            opts += f'<option value="{esc(val)}">{esc(lab_o)}</option>'
        ctrl = (f'<select class="select" id="{fid}" name="{name}"{rattrs}{dl}{aria}{ac}>{opts}</select>')
    else:
        ctrl = (f'<input class="input" type="{kind}" id="{fid}" name="{name}" placeholder="{esc(placeholder)}"'
                f' value="{esc(value)}"{rattrs}{dl}{aria}{ac}{extra}>')
    return (f'<div class="field">{lbl}{ctrl}{hint_html}'
            f'<span class="err" role="alert">{icon("alert")}<span>Please check this field.</span></span></div>')


def radio_group(name, label, options, prefix, required=True, grid=True):
    pills = ""
    for val, lab in options:
        pid = f"{prefix}-{name}-{re.sub(r'[^a-z0-9]+', '-', val.lower())}"
        pills += (f'<label class="radio-pill"><input type="radio" id="{pid}" name="{name}" value="{esc(val)}">'
                  f'<span>{icon("home") if "Resid" in val else icon("building")}{esc(lab)}</span></label>')
    attrs = ' data-radio-required' if required else ""
    return (f'<div class="field field--full"><span class="form-legend" id="{prefix}-{name}-l">{label} '
            f'{"<span class=\"req\">*</span>" if required else ""}</span>'
            f'<div class="radio-row" role="radiogroup" aria-labelledby="{prefix}-{name}-l"{attrs}>{pills}</div>'
            f'<span class="err" role="alert">{icon("alert")}<span>Please choose an option.</span></span></div>')


def honeypot():
    return ('<div class="hp-field" aria-hidden="true">'
            '<label for="company_website">Leave this field empty</label>'
            '<input type="text" id="company_website" name="company_website" tabindex="-1" autocomplete="off">'
            "</div>")


def setup_note():
    # Both delivery routes configured -> nothing to warn about.
    if F.get("web3formsKey") or F.get("phpMailer"):
        return ""
    return f"""<div class="setup-note" role="note">{icon('alert')}
      <div><b>Form delivery is not configured on this deployment yet.</b> Add your Web3Forms access key
      (or deploy the included <code>api/send.php</code> mailer) before going live — until then this form
      will not deliver email. Contact details: <a href="mailto:{C['email']}">{esc(C['email'])}</a>.</div>
    </div>"""


def msg_slot():
    return '<div class="form-msg" data-form-msg aria-live="polite"></div>'


def consent(prefix, depth):
    return f"""<div class="field field--full">
      <label class="checkbox-row" for="{prefix}-consent" style="display:flex;gap:.6rem;align-items:flex-start;font-weight:500;font-size:.855rem;color:var(--muted);cursor:pointer">
        <input type="checkbox" id="{prefix}-consent" name="consent" value="Yes" data-rules="required" data-label="Consent" style="width:18px;height:18px;margin-top:2px;accent-color:#1265C8;flex:none">
        <span>I agree to {esc(C['name'])} contacting me about this enquiry and I accept the
        <a href="{P('privacy-policy.html', depth)}">Privacy Policy</a>.</span>
      </label>
      <span class="err" role="alert">{icon('alert')}<span>Please confirm to continue.</span></span>
    </div>"""


def submit_row(text, note, prefix):
    return f"""<div class="form-actions">
      <button class="btn btn--lg" type="submit">{text} {icon('send')}</button>
      <p class="form-note">{note}</p>
    </div>"""


# ---- Quote form (full)
def quote_form(depth, prefix="q", compact=False):
    svc = field("service", "Service required", options=SERVICE_OPTIONS, required=True,
                rules="required", prefix=prefix)
    return f"""<form class="form-card" data-form="quote" data-form-label="Free Quote Request"
      action="#" method="post" novalidate>
    <div class="form-grid">
      {honeypot()}
      {msg_slot()}
      {setup_note()}
      {field('name', 'Full name', required=True, rules='required', prefix=prefix, placeholder='e.g. Ahmed Al Mansoori', autocomplete='name')}
      {field('phone', 'Phone number', kind='tel', required=True, rules='required|phone', prefix=prefix, placeholder='+971 50 123 4567', autocomplete='tel', hint='Include your country code.')}
      {field('email', 'Email address', kind='email', required=True, rules='required|email', prefix=prefix, placeholder='you@example.com', autocomplete='email')}
      {radio_group('propertyType', 'Property type', PROPERTY_TYPES, prefix)}
      {svc}
      {field('location', 'Property location / area', required=True, rules='required', prefix=prefix, placeholder='e.g. Al Reem Island, Abu Dhabi', autocomplete='address-level2')}
      {field('date', 'Preferred date', kind='date', prefix=prefix, hint='Optional — we will confirm availability.')}
      {field('time', 'Preferred time', options=[(t, t) for t in TIME_SLOTS], prefix=prefix)}
      {field('requirements', 'Additional requirements', textarea=True, prefix=prefix, placeholder='Number of sofas, rooms or items, any stains or concerns, parking or access notes…')}
      <div class="field field--full">
        <span class="form-legend">Reference photos <span class="hint" style="font-weight:400">(optional)</span></span>
        <label class="file-drop" for="{prefix}-images">
          {icon('upload')}
          <span><b data-file-label>PNG, JPG or WEBP · up to 5MB each</b>
          <small>Helps us quote more accurately — up to 5 images.</small></span>
          <input type="file" id="{prefix}-images" name="images" accept="image/png,image/jpeg,image/webp" multiple data-file-input>
        </label>
        <div class="file-list"></div>
      </div>
      {consent(prefix, depth)}
      {submit_row('Request my free quote', 'We reply during business hours. No obligation, no pressure.', prefix)}
    </div>
  </form>"""


# ---- Contact form
def contact_form(depth, prefix="c"):
    return f"""<form class="form-card" data-form="contact" data-form-label="General Contact Enquiry"
      action="#" method="post" novalidate>
    <div class="form-grid">
      {honeypot()}
      {msg_slot()}
      {setup_note()}
      {field('name', 'Full name', required=True, rules='required', prefix=prefix, placeholder='Your full name', autocomplete='name')}
      {field('email', 'Email address', kind='email', required=True, rules='required|email', prefix=prefix, placeholder='you@example.com', autocomplete='email')}
      {field('phone', 'Mobile number', kind='tel', rules='phone', prefix=prefix, placeholder='+971 50 123 4567', autocomplete='tel', hint='Optional, but it helps us respond faster.')}
      {field('service', 'Service interested in', options=SERVICE_OPTIONS, rules='required', required=True, prefix=prefix)}
      {field('subject', 'Subject', required=True, rules='required', prefix=prefix, placeholder='How can we help?', )}
      {field('message', 'Message', textarea=True, required=True, rules='required|min', prefix=prefix, placeholder='Tell us about your space, what needs attention and your preferred timing.')}
      {consent(prefix, depth)}
      {submit_row('Send message', 'Prefer to talk? Call or WhatsApp us — we answer promptly during business hours.', prefix)}
    </div>
  </form>"""


def quick_form_fixed(depth, prefix="k", title="Quick Service Enquiry", heading=True):
    """Quick enquiry: name, phone, service, message."""
    head_html = (f'<h3 style="margin-bottom:.35rem">{esc(title)}</h3>'
                 f'<p style="font-size:.9rem;color:var(--muted);margin-bottom:1.4rem">'
                 f"Tell us what you need and we'll come back with availability and pricing.</p>") if heading else ""
    return f"""<form class="form-card" data-form="quick" data-form-label="Quick Service Enquiry"
      action="#" method="post" novalidate>
    {head_html}
    <div class="form-grid">
      {honeypot()}
      {msg_slot()}
      {setup_note()}
      {field('name', 'Name', required=True, rules='required', prefix=prefix, placeholder='Your name', autocomplete='name')}
      {field('phone', 'Phone number', kind='tel', required=True, rules='required|phone', prefix=prefix, placeholder='+971 50 123 4567', autocomplete='tel')}
      <div class="field field--full">
        <label for="{prefix}-service">Service <span class="req">*</span></label>
        <select class="select" id="{prefix}-service" name="service" data-rules="required" data-label="Service">
          <option value="">Please select…</option>
          {''.join(f'<option value="{esc(v)}">{esc(l)}</option>' for v, l in SERVICE_OPTIONS)}
        </select>
        <span class="err" role="alert">{icon('alert')}<span>Please check this field.</span></span>
      </div>
      {field('message', 'Message', textarea=True, rules='min', prefix=prefix, placeholder='Briefly, what would you like cleaned or protected?')}
      <div class="form-actions" style="grid-column:1/-1;display:flex;flex-wrap:wrap;gap:.7rem;align-items:center">
        <button class="btn btn--lg" type="submit">Send enquiry {icon('send')}</button>
        <a class="btn btn--whatsapp btn--lg" data-wa href="{wa_href()}">{WA_ICON} WhatsApp</a>
      </div>
    </div>
  </form>"""


# --------------------------------------------------------------------- HOME
def build_home():
    depth = 0
    svc_cards = "".join(svc_card(s, depth, i * 60) for i, s in enumerate(SERVICES))

    promise = f"""<section class="section promise" id="promise">
  <div class="container">
    <div class="promise__grid">
      <div class="promise__media" data-reveal="left">
        {rimg('about-interior.jpg', depth, 'A freshly cleaned and protected luxury living room in a UAE villa')}
        <span class="promise__media-accent" aria-hidden="true"></span>
      </div>
      <div data-reveal="right">
        <span class="eyebrow">Our Promise</span>
        <h2>Clean. Restore. Protect.</h2>
        <p class="lede">Most cleaning services stop at the surface. We treat your space as a system — three
        connected stages, each one making the next more effective.</p>
        <div class="promise__words">
          <div class="promise__word">
            <span class="promise__word-index">01</span>
            <div><h3 class="promise__h">Clean — deeper than a wipe-down</h3>
            <p>Fabric-tested methods and professional extraction lift the soiling that ordinary vacuuming leaves behind.</p></div>
          </div>
          <div class="promise__word">
            <span class="promise__word-index">02</span>
            <div><h3 class="promise__h">Restore — bring back how it feels</h3>
            <p>Leather is conditioned, fibres are groomed and finishes are revived so your investment looks and feels its best.</p></div>
          </div>
          <div class="promise__word">
            <span class="promise__word-index">03</span>
            <div><h3 class="promise__h">Protect — make the clean last</h3>
            <p>Optional nano coating adds an invisible layer that makes everyday soiling easier to manage between visits.</p></div>
          </div>
        </div>
        <a class="text-link" href="{P('about.html', depth)}">How we work {icon('arrow-right')}</a>
      </div>
    </div>
  </div>
</section>"""

    strip = f"""<div class="strip">
  <div class="container">
    <div class="strip__inner">
      <div class="strip__item">{icon('badge-check')}<div><b>Fabric-tested first</b><span>Methods chosen for your specific material</span></div></div>
      <div class="strip__item">{icon('users')}<div><b>Trained technicians</b><span>Uniformed, equipped and briefed</span></div></div>
      <div class="strip__item">{icon('globe')}<div><b>All seven emirates</b><span>Residential and commercial coverage</span></div></div>
      <div class="strip__item">{icon('leaf')}<div><b>Considered products</b><span>Surface-appropriate, carefully applied</span></div></div>
    </div>
  </div>
</div>"""

    services_sec = f"""<section class="section section--light" id="services">
  <div class="container">
    {section_head('Our Services', 'Specialist care for the surfaces you live on',
      'Six focused services, delivered by one team — so your sofa, mattress, kitchen and hard surfaces are looked after consistently.', center=True)}
    <div class="svc-grid">{svc_cards}</div>
    <div style="text-align:center;margin-top:2.6rem" data-reveal>
      <a class="btn btn--ghost btn--lg" href="{P('services.html', depth)}">Explore all services {icon('arrow-right')}</a>
    </div>
  </div>
</section>"""

    why = f"""<section class="section section--navy" id="why">
  <div class="container">
    <div class="why__top">
      <div>
        <span class="eyebrow eyebrow--light">Why Choose Us</span>
        <h2 style="max-width:18ch">Premium isn't a label. It's what happens on site.</h2>
      </div>
      <p style="color:rgba(255,255,255,.76);margin:0">Anyone can arrive with a machine. What makes the difference is
      understanding the material, testing before treating, controlling moisture properly and leaving your space
      genuinely finished — not just wet.</p>
    </div>
    <div class="why__grid" data-reveal>
      <div class="why__item"><div class="why__icon">{icon('target')}</div>
        <h3>Material-first approach</h3><p>Every fabric, hide and surface is identified and tested before we choose a method. No guesswork, no shortcuts.</p></div>
      <div class="why__item"><div class="why__icon">{icon('shield-check')}</div>
        <h3>Honest expectations</h3><p>We tell you what a professional clean can and cannot achieve — before we start, not after.</p></div>
      <div class="why__item"><div class="why__icon">{icon('sparkles')}</div>
        <h3>Genuinely thorough</h3><p>Seams, crevices, skirting and edges get the same attention as the surface everyone sees.</p></div>
      <div class="why__item"><div class="why__icon">{icon('clock')}</div>
        <h3>Respectful of your time</h3><p>Clear appointment windows, tidy working practice and a proper handover at the end of every visit.</p></div>
      <div class="why__item"><div class="why__icon">{icon('droplets')}</div>
        <h3>Protection that makes sense</h3><p>Nano coating applied only after a proper clean and dry-down, so the treatment can actually work.</p></div>
      <div class="why__item"><div class="why__icon">{icon('leaf')}</div>
        <h3>Considered use of products</h3><p>We use products appropriate to each surface and apply them carefully — more is not better.</p></div>
    </div>
    <div style="margin-top:2.4rem" data-reveal>
      <a class="btn btn--glass" href="{P('why-choose-us.html', depth)}">Read our approach in full {icon('arrow-right')}</a>
    </div>
  </div>
</section>"""

    # gallery teaser
    tiles = ""
    picks = [g for g in GALLERY if g[0] in ("gallery-sofa-1.jpg", "service-kitchen.jpg", "service-mattress.jpg", "service-leather.jpg")]
    for img, cat, title, kind, wide in picks:
        tiles += f"""<a class="gallery__item" href="{P('gallery.html', depth)}" aria-label="View the {esc(cat)} project gallery">
        {rimg(img, depth, title + " — " + cat + " project by " + C['name'], sizes='(max-width:720px) 92vw, (max-width:1024px) 46vw, 24vw')}
        <span class="gallery__cap"><span><small>{esc(cat)}</small><b>{esc(title)}</b></span>
        <span class="gallery__zoom">{icon('arrow-right')}</span></span>
      </a>"""

    gallery_sec = f"""<section class="section" id="work">
  <div class="container">
    {section_head('Our Work', 'A closer look at what we do',
      'Selected examples of recent sofa, mattress, upholstery, kitchen and surface protection work.', center=True)}
    <div class="gallery" data-reveal>{tiles}</div>
    <div style="text-align:center;margin-top:2.4rem" data-reveal>
      <a class="btn btn--ghost" href="{P('gallery.html', depth)}">Open the full gallery {icon('arrow-right')}</a>
    </div>
  </div>
</section>"""

    # reviews
    tst = CFG.get("testimonials") or []
    if tst:
        cards = ""
        for t in tst:
            stars = "".join(icon("star") for _ in range(int(t.get("rating", 5))))
            initials = "".join(w[0] for w in t["name"].split()[:2]).upper()
            cards += f"""<div class="review" data-reveal>
          <div class="review__stars" aria-label="{int(t.get('rating',5))} out of 5">{stars}</div>
          <blockquote>“{esc(t['quote'])}”</blockquote>
          <div class="review__who"><span class="review__avatar">{esc(initials)}</span>
          <span><b>{esc(t['name'])}</b><small>{esc(t.get('meta',''))}</small></span></div>
        </div>"""
        review_inner = f'<div class="review-grid">{cards}</div>'
    else:
        review_inner = f"""<div class="card" style="max-width:860px;margin-inline:auto;text-align:center;padding:clamp(28px,4vw,52px)" data-reveal>
        <div style="width:52px;height:52px;border-radius:14px;display:grid;place-items:center;background:var(--aqua-soft);color:#0E8E99;margin:0 auto 1.2rem">{icon('quote')}</div>
        <h3 style="max-width:26ch;margin-inline:auto">Real reviews only — no invented testimonials.</h3>
        <p style="color:var(--muted);max-width:56ch;margin:0 auto 1.6rem">We publish customer feedback only when it
        comes from a genuine, identifiable client. Verified reviews will appear here as they are collected. If we have
        worked with you, we would be glad to hear how it went.</p>
        <div style="display:flex;gap:.7rem;flex-wrap:wrap;justify-content:center">
          <a class="btn" data-wa href="{wa_href()}">{WA_ICON} Share your experience</a>
          <a class="btn btn--ghost" href="{P('contact.html', depth)}">Talk to our team</a>
        </div>
      </div>"""

    reviews_sec = f"""<section class="section section--light" id="reviews">
  <div class="container">
    {section_head('Client Feedback', 'Trust, earned one space at a time',
      '', center=True)}
    {review_inner}
  </div>
</section>"""

    faq_items = "".join(f"""<details class="faq__item">
      <summary class="faq__q">{esc(q)}</summary>
      <div class="faq__a">{esc(a)}</div>
    </details>""" for q, a in FAQS[:6])
    faq_sec = f"""<section class="section" id="faq">
  <div class="container">
    {section_head('FAQ', 'Questions we are asked most often',
      'Still unsure about something? Message us and we will give you a straight answer.', center=True)}
    <div class="faq" data-reveal>{faq_items}</div>
    <div style="text-align:center;margin-top:2rem">
      <a class="text-link" href="{P('contact.html', depth)}">See all questions &amp; contact us {icon('arrow-right')}</a>
    </div>
  </div>
</section>"""

    hero = f"""<section class="hero">
  <div class="hero__bg" aria-hidden="true"></div>
  <div class="hero__grain" aria-hidden="true"></div>
  <div class="container">
    <div class="hero__inner">
      <div class="hero__copy">
        <div class="hero__badge"><b>{icon('badge-check')} UAE</b> Premium cleaning, restoration &amp; nano coating</div>
        <h1>Experience a Cleaner, Healthier and <span class="grad">Protected</span> Space.</h1>
        <p class="hero__sub">Premium cleaning, restoration and advanced nano-coating solutions for residential and
        commercial spaces across the UAE.</p>
        <div class="hero__cta">
          <a class="btn btn--lg" href="{P('quote.html', depth)}">Get a Free Quote {icon('arrow-right')}</a>
          <a class="btn btn--ghost btn--lg" href="{P('services.html', depth)}">Explore Our Services</a>
        </div>
        <div class="hero__trust">
          <div class="hero__trust-item">{icon('check-circle')}<span><b>Free, no-obligation</b> quotations</span></div>
          <div class="hero__trust-item">{icon('check-circle')}<span><b>Residential &amp; commercial</b> coverage</span></div>
          <div class="hero__trust-item">{icon('check-circle')}<span><b>Nano coating</b> after deep cleaning</span></div>
        </div>
      </div>
      <div class="hero__visual">
        <div class="hero__frame">
          {rimg('hero-technician.jpg', depth, 'NanoShield UAE technician deep cleaning a fabric sofa with professional extraction equipment in a modern UAE apartment', sizes='(max-width:1024px) 92vw, 46vw', eager=True)}
          <div class="hero__frame-tag">
            <div><span>Sofa &amp; upholstery care</span><strong>Deep extraction, finished properly</strong></div>
            {icon('sparkles')}
          </div>
        </div>
        <div class="hero__float hero__float--1">
          <span class="hero__float-icon">{icon('shield-check')}</span>
          <span><b>Clean. Restore. Protect.</b><small>Our three-stage promise</small></span>
        </div>
        <div class="hero__float hero__float--2">
          <span class="hero__float-icon">{icon('droplets')}</span>
          <span><b>Nano coating</b><small>Surface protection</small></span>
        </div>
      </div>
    </div>
  </div>
</section>"""

    ld = [org_ld(), faq_ld(FAQS[:6]),
          {"@context": "https://schema.org", "@type": "WebSite",
           "@id": absurl("#website"), "url": C["domain"], "name": C["name"],
           "publisher": {"@id": absurl("#business")}}]

    body = hero + strip + promise + services_sec + why + gallery_sec + reviews_sec + faq_sec + cta_band(
        "Ready for a space that feels genuinely clean?",
        "Request a free quotation today — tell us what needs attention and we'll come back with a clear scope and price.",
        depth) 

    html_out = head(
        "Professional Cleaning & Nano Coating in the UAE | NanoShield",
        "Premium sofa, upholstery, leather and mattress cleaning, kitchen deep cleaning and nano coating across Abu Dhabi, Dubai and the UAE. Free quotes.",
        "index.html", depth, jsonld=ld) + header("index.html", depth) + body + footer(depth)
    write("index.html", html_out)


# --------------------------------------------------------------------- SERVICES overview
def build_services():
    depth = 0
    cards = "".join(svc_card(s, depth, i * 60) for i, s in enumerate(SERVICES))
    rows = ""
    for i, s in enumerate(SERVICES):
        ticks = "".join(f"<li>{icon('check')}<span>{b[0]}</span></li>" for b in s["benefits"])
        media = f"""<div class="split__media" data-reveal="{'right' if i % 2 else 'left'}">
        {rimg(s['image'], depth, s['name'] + ' — professional service by ' + C['name'], sizes='(max-width:1024px) 92vw, 46vw')}</div>"""
        copy = f"""<div data-reveal="{'left' if i % 2 else 'right'}">
        <span class="eyebrow">{s['name']}</span>
        <h2>{esc(s['h1'])}</h2>
        <p class="lede">{esc(s['short'])}</p>
        <ul class="ticks" style="margin:1.4rem 0 1.8rem">{ticks}</ul>
        <div style="display:flex;gap:.7rem;flex-wrap:wrap">
          <a class="btn" href="{P('services/' + s['slug'] + '.html', depth)}">Service details {icon('arrow-right')}</a>
          <a class="btn btn--ghost" href="{P('quote.html?service=' + s['slug'], depth)}">Request a quote</a>
          <a class="btn btn--whatsapp" data-wa aria-label="Ask about {esc(s['name'])} on WhatsApp">{WA_ICON}</a>
        </div>
      </div>"""
        rows += f'''<section class="section {'section--light' if i % 2 else ''}">
      <div class="container"><div class="split {'split--media-right' if i % 2 else ''}">{media}{copy}</div></div>
    </section>'''

    body = page_hero(
        "Our Services",
        "Six specialist services, one consistent standard. Every treatment begins with identifying the material and "
        "testing before we apply anything.",
        [("Home", "index.html"), ("Our Services", None)], depth,
    ) + f"""<section class="section">
  <div class="container">
    {section_head('What We Do', 'Choose the care your space needs',
      'Every service is available for residential and commercial spaces, and several can be combined in a single visit.', center=True)}
    <div class="svc-grid">{cards}</div>
  </div>
</section>""" + rows + f"""<section class="section section--light">
  <div class="container">
    {section_head('Good to Know', 'How services are scoped and priced',
      'No hidden extras, no vague estimates.', center=True)}
    <div class="grid g-3">
      <div class="card" data-reveal><div class="card__icon">{icon('file-text')}</div>
        <h3>Scope first, price second</h3><p>We ask about the items, the material and the condition before quoting, so the
        price you receive reflects the work actually required.</p></div>
      <div class="card" data-reveal data-reveal-delay="80"><div class="card__icon">{icon('users')}</div>
        <h3>One visit, several services</h3><p>Sofa, upholstery, mattress and kitchen work can be combined — often more
        efficient for you and better value overall.</p></div>
      <div class="card" data-reveal data-reveal-delay="160"><div class="card__icon">{icon('shield-check')}</div>
        <h3>Realistic expectations</h3><p>If a stain, a hide or a finish will not respond to cleaning, we tell you before
        we begin rather than after.</p></div>
    </div>
  </div>
</section>""" + cta_band("Not sure which service you need?",
                        "Send us a photo and a short description. We'll recommend the right treatment — and tell you honestly if you don't need one.",
                        depth) + quick_section(depth)

    ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("Our Services", "services.html")]),
          {"@context": "https://schema.org", "@type": "ItemList", "name": "NanoShield UAE services",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["name"],
                                "url": absurl("services/" + s["slug"] + ".html")} for i, s in enumerate(SERVICES)]}]
    write("services.html", head("Cleaning & Nano Coating Services in the UAE | NanoShield",
                                "Sofa cleaning, fabric and upholstery cleaning, leather care, mattress cleaning, kitchen deep cleaning and nano coating across the UAE.",
                                "services.html", depth, jsonld=ld, body_class="has-dark-hero") + header("services.html", depth) + body + footer(depth))


# --------------------------------------------------------------------- SERVICE detail
def build_service_pages():
    for s in SERVICES:
        depth = 1
        benefits = "".join(
            f"""<div class="benefit" data-reveal><span class="benefit__ico">{icon('check-big')}</span>
            <div><h3 class="benefit__h">{esc(b[0])}</h3><p>{esc(b[1])}</p></div></div>""" for b in s["benefits"])
        steps = "".join(
            f"""<div class="step"><h3>{esc(p[0])}</h3><p>{esc(p[1])}</p></div>""" for p in s["process"])
        apps = "".join(f"<li>{icon('check')}{esc(a)}</li>" for a in s["applications"])
        faqs = "".join(f"""<details class="faq__item"><summary class="faq__q">{esc(q)}</summary>
          <div class="faq__a">{esc(a)}</div></details>""" for q, a in s["faqs"])
        related = "".join(
            f"""<a href="{P('services/' + o['slug'] + '.html', depth)}">
            <img src="{P('assets/img/' + o['image'], depth)}" alt="{esc(o['name'])}" width="64" height="64" loading="lazy" decoding="async">
            <span><b>{esc(o['name'])}</b><small>{esc(o['short'][:62])}…</small></span></a>"""
            for o in SERVICES if o["slug"] != s["slug"])

        actions = f"""<div class="svc-hero-actions">
          <a class="btn btn--white btn--lg" href="{P('quote.html?service=' + s['slug'], depth)}">Request a quote {icon('arrow-right')}</a>
          <a class="btn btn--glass btn--lg" data-wa href="{wa_href()}">{WA_ICON} WhatsApp about this service</a>
        </div>"""

        body = page_hero(
            esc(s["h1"]), esc(s["lede"]),
            [("Home", "index.html"), ("Services", "services.html"), (s["name"], None)],
            depth, image=s["image"], actions=actions) + f"""
<section class="section">
  <div class="container">
    <div class="layout layout--service">
      <div>
        <div class="answer-box" data-reveal>
          <p class="answer-box__label">In short</p>
          <p>{esc(s['short'])}</p>
        </div>
        <div class="prose" style="margin-top:2rem" data-reveal>
          <h2>What this service involves</h2>
          {''.join(f'<p>{esc(p)}</p>' for p in s['intro'])}
          <h2>What you can expect</h2>
          <ul>{''.join(f'<li>{esc(b[0])} — {esc(b[1])}</li>' for b in s['benefits'])}</ul>
        </div>
      </div>
      <aside class="sticky-card" data-reveal="right">
        {quick_form_fixed(depth, prefix="side", title="Quick service enquiry", heading=True)}
      </aside>
    </div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    {section_head('Our Process', 'How we carry out ' + s['name'].lower(), 'A repeatable, four-stage method — the same on every visit.', center=True)}
    <div class="steps" data-reveal>{steps}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    {section_head('Benefits', 'Why clients choose this service', '', center=True)}
    <div class="grid g-2">{benefits}</div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    <div class="split">
      <div data-reveal="left">
        <span class="eyebrow">Suitable Applications</span>
        <h2>Where {esc(s['name'].lower())} fits</h2>
        <p class="lede" style="margin-bottom:1.6rem">If your item is not listed, ask us — we will tell you whether we can
        help or whether it needs a different specialist.</p>
        <ul class="applies" data-reveal>{apps}</ul>
        <div style="margin-top:1.8rem;display:flex;gap:.7rem;flex-wrap:wrap">
          <a class="btn" href="{P('quote.html?service=' + s['slug'], depth)}">Request a quote {icon('arrow-right')}</a>
          <a class="btn btn--ghost" href="{P('gallery.html', depth)}">See related work</a>
        </div>
      </div>
      <div class="split__media" data-reveal="right">
        {rimg(s['image'], depth, s['name'] + ' applications — ' + C['name'], sizes='(max-width:1024px) 92vw, 46vw')}
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    {section_head('FAQ', esc(s['name']) + ' — common questions', '', center=True)}
    <div class="faq" data-reveal>{faqs}</div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    {section_head('Also Consider', 'Services that pair well with this one', '', center=True)}
    <div class="related" data-reveal>{related}</div>
  </div>
</section>
""" + cta_band("Get an accurate price for " + esc(s["name"].lower()) + ".",
              "Tell us what you have and where you are. We'll respond with a clear quotation and available appointment times.",
              depth)

        ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("Services", "services.html"),
                                   (s["name"], "services/" + s["slug"] + ".html")]),
              {"@context": "https://schema.org", "@type": "Service", "name": s["name"],
               "serviceType": s["name"], "description": s["meta_desc"],
               "url": absurl("services/" + s["slug"] + ".html"),
               "provider": {"@id": absurl("#business")},
               "areaServed": [{"@type": "City", "name": a} for a in C["serviceAreas"]],
               "image": absurl("assets/img/" + s["image"])},
              faq_ld(s["faqs"])]

        out = head(s["meta_title"], s["meta_desc"], "services/" + s["slug"] + ".html", depth,
                   og_image="assets/img/" + s["image"], jsonld=ld, body_class="has-dark-hero")
        out += header("services.html", depth) + body + footer(depth)
        write("services/" + s["slug"] + ".html", out)


def quick_section(depth):
    return f"""<section class="section" id="quick">
  <div class="container">
    <div class="split">
      <div data-reveal="left">
        <span class="eyebrow">Quick Enquiry</span>
        <h2>Tell us what needs attention</h2>
        <p class="lede">Leave your name, number and service — or send us a photo on WhatsApp. We'll reply with
        availability and a price.</p>
        <ul class="ticks" style="margin-top:1.6rem">
          <li>{icon('check-circle')}<span>Free, no-obligation quotations</span></li>
          <li>{icon('check-circle')}<span>Residential and commercial</span></li>
          <li>{icon('check-circle')}<span>All seven emirates</span></li>
        </ul>
      </div>
      <div data-reveal="right">{quick_form_fixed(depth, prefix="qs")}</div>
    </div>
  </div>
</section>"""


# --------------------------------------------------------------------- ABOUT
def build_about():
    depth = 0
    body = page_hero(
        "Protecting Your Spaces. Enhancing Your Lifestyle.",
        "NanoShield UAE exists for one reason: to treat the surfaces people live on with the same care a specialist "
        "would — properly identified, properly cleaned, properly protected.",
        [("Home", "index.html"), ("About Us", None)], depth, image="about-team.jpg") + f"""
<section class="section">
  <div class="container">
    <div class="split">
      <div data-reveal="left">{rimg('about-interior.jpg', depth, 'An immaculate luxury villa living room after professional cleaning by NanoShield UAE', sizes='(max-width:1024px) 92vw, 46vw', style='border-radius:var(--r-xl);box-shadow:var(--sh-lg);width:100%;aspect-ratio:4/3.2;object-fit:cover')}</div>
      <div data-reveal="right">
        <span class="eyebrow">Who We Are</span>
        <h2>Cleaning is a craft, not a chore.</h2>
        <p class="lede">Most people have had the same experience: a cleaner arrives, sprays the same product on
        everything, and leaves. It looks better for a week. But the wrong method on the wrong fabric can dull a
        finish, shrink a weave or leave residue that attracts dirt faster than before.</p>
        <p>We started NanoShield UAE to do it differently. Every visit begins with a material assessment. Every
        treatment is chosen for the surface in front of us. And every job ends with a handover where we walk you
        through what we did and what to expect.</p>
        <p>That discipline applies whether we are refreshing a single armchair in an Abu Dhabi apartment or
        protecting the upholstery across a serviced apartment portfolio.</p>
        <div class="badges" style="margin-top:1.6rem">
          <span class="badge">{icon('badge-check')} Residental &amp; commercial</span>
          <span class="badge">{icon('globe')} All seven emirates</span>
          <span class="badge">{icon('leaf')} Considered products</span>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    {section_head('Mission, Vision & Values', 'What guides every visit', '', center=True)}
    <div class="grid g-3">
      <div class="card" data-reveal><div class="card__icon">{icon('target')}</div>
        <h3>Our mission</h3>
        <p>To deliver cleaning and surface protection that genuinely improves the way a space looks, feels and
        functions — using methods matched to the material and standards we would want in our own homes.</p></div>
      <div class="card" data-reveal data-reveal-delay="80"><div class="card__icon">{icon('eye')}</div>
        <h3>Our vision</h3>
        <p>To be the UAE's most trusted name in specialist cleaning and nano coating — known less for claims and
        more for consistency, honesty and the quality of the finished result.</p></div>
      <div class="card" data-reveal data-reveal-delay="160"><div class="card__icon">{icon('shield-check')}</div>
        <h3>Our promise</h3>
        <p>Clean. Restore. Protect. Three stages that make each other work better — and a standard we hold on every
        single visit, whatever the size of the job.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="split">
      <div data-reveal="left">
        <span class="eyebrow">Our Values</span>
        <h2>Six things we don't compromise on</h2>
        <p class="lede">These are not posters on a wall. They are the checks we run before, during and after every
        job.</p>
        <div class="value-list" style="margin-top:2rem">
          <div class="value"><span class="value__ico">{icon('target')}</span><div><h3 class="value__h">Precision</h3><p>Identify first, test second, treat third.</p></div></div>
          <div class="value"><span class="value__ico">{icon('shield-check')}</span><div><h3 class="value__h">Honesty</h3><p>We say what a clean can and cannot achieve.</p></div></div>
          <div class="value"><span class="value__ico">{icon('sparkles')}</span><div><h3 class="value__h">Thoroughness</h3><p>Edges, seams and crevices count.</p></div></div>
          <div class="value"><span class="value__ico">{icon('clock')}</span><div><h3 class="value__h">Reliability</h3><p>Confirmed windows, tidy work, proper handover.</p></div></div>
          <div class="value"><span class="value__ico">{icon('leaf')}</span><div><h3 class="value__h">Responsibility</h3><p>Right product, right dose, right disposal.</p></div></div>
          <div class="value"><span class="value__ico">{icon('users')}</span><div><h3 class="value__h">Respect</h3><p>Your home, your routine, your privacy.</p></div></div>
        </div>
      </div>
      <div class="split__media" data-reveal="right">
        {rimg('about-team.jpg', depth, 'The NanoShield UAE cleaning team in uniform, ready for a residential service', sizes='(max-width:1024px) 92vw, 44vw')}
      </div>
    </div>
  </div>
</section>

<section class="section section--navy">
  <div class="container">
    {section_head('How We Work', 'A method, not a routine',
      'The same four stages apply to a sofa, a mattress or a marble worktop.', center=True, light=True)}
    <div class="steps" data-reveal>
      <div class="step"><h3>Assess</h3><p>What is the material? What condition is it in? What has been used on it before?</p></div>
      <div class="step"><h3>Test</h3><p>A discreet test confirms the method, the product and the expected result before we commit.</p></div>
      <div class="step"><h3>Treat</h3><p>Cleaning, restoration or coating — carried out methodically, section by section.</p></div>
      <div class="step"><h3>Verify</h3><p>We inspect with you, explain what we did and advise on care between visits.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    {section_head('Where We Work', 'Across the United Arab Emirates',
      'Residential and commercial coverage in all seven emirates. Share your location and we will confirm availability.', center=True)}
    <ul class="applies" style="justify-content:center" data-reveal>
      {''.join(f'<li>{icon("map-pin")}{esc(a)}</li>' for a in C['serviceAreas'])}
    </ul>
  </div>
</section>
""" + cta_band("Let's look after your space.",
              "Tell us what you're working with and we'll recommend the right approach — with a clear price and no obligation.",
              depth)

    ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("About Us", "about.html")])]
    write("about.html", head("About NanoShield UAE | Cleaning & Surface Specialists",
                             "NanoShield UAE is a specialist cleaning, restoration and nano-coating company serving homes and businesses across the UAE. Meet our approach, mission and values.",
                             "about.html", depth, og_image="assets/img/about-team.jpg", jsonld=ld, body_class="has-dark-hero")
          + header("about.html", depth) + body + footer(depth))


# --------------------------------------------------------------------- GALLERY
def build_gallery():
    depth = 0
    filters = "".join(
        f'<button class="filter" type="button" data-filter="{esc(c)}" aria-pressed="{"true" if c == "All" else "false"}">{esc(c)}</button>'
        for c in GALLERY_CATS)
    items = ""
    for gi, (img, cat, title, kind, wide) in enumerate(GALLERY):
        items += f"""<li class="gallery__item {'gallery__item--wide' if wide else ''}" data-cat="{esc(cat)}"
        data-title="{esc(title)}" data-sub="{esc(cat)} · {esc(kind)}">
        <button class="gallery__open" type="button">
          <img src="{P('assets/img/' + img, depth)}" data-full="{P('assets/img/' + img, depth)}"
               srcset="{', '.join(P('assets/img/' + img[:-4] + '-' + str(wd) + '.jpg', depth) + ' ' + str(wd) + 'w' for wd in (480, 760, 1200, 1440))}"
               sizes="(max-width:480px) 92vw, (max-width:720px) 46vw, (max-width:1024px) 31vw, 24vw"
               alt="{esc(title)} — {esc(cat)} project by {esc(C['name'])} in the UAE"
               width="1440" height="960" loading="lazy" decoding="async">
          <span class="gallery__cap"><span><small>{esc(cat)}</small><b>{esc(title)}</b></span>
          <span class="gallery__zoom">{icon('zoom-in')}</span></span>
        </button>
      </li>"""

    lightbox = f"""<div class="lightbox" data-lightbox aria-hidden="true" role="dialog" aria-modal="true" aria-label="Project image viewer">
  <button class="lightbox__btn lightbox__close" data-lb-close type="button" aria-label="Close viewer">{icon('x')}</button>
  <button class="lightbox__btn lightbox__prev" data-lb-prev type="button" aria-label="Previous image">{icon('chevron-left')}</button>
  <button class="lightbox__btn lightbox__next" data-lb-next type="button" aria-label="Next image">{icon('chevron-right')}</button>
  <figure class="lightbox__figure">
    <img class="lightbox__img" data-lb-img src="{P('assets/img/gallery-sofa-1.jpg', depth)}" alt="">
    <figcaption class="lightbox__cap"><b data-lb-title></b><span data-lb-sub></span></figcaption>
  </figure>
</div>"""

    body = page_hero(
        "Our Projects",
        "Selected work from across the emirates — sofa and upholstery cleaning, mattress care, kitchen deep cleans, "
        "leather restoration and nano coating. Filter by category and open any image to view it larger.",
        [("Home", "index.html"), ("Gallery", None)], depth) + f"""
<section class="section">
  <div class="container">
    <div class="filters" data-filters role="group" aria-label="Filter projects by category">{filters}</div>
    <ul class="gallery" data-gallery>{items}</ul>
    <p style="margin-top:2rem;font-size:.86rem;color:var(--muted)">
      Images are representative of our service categories and are replaced with client project photographs as they
      become available.
    </p>
  </div>
</section>
""" + cta_band("Want results like these in your space?",
              "Send a photo of what needs attention and we'll tell you exactly what to expect.",
              depth) + quick_section(depth) + lightbox

    ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("Gallery", "gallery.html")]),
          {"@context": "https://schema.org", "@type": "ImageGallery", "name": "NanoShield UAE project gallery",
           "url": absurl("gallery.html")}]
    write("gallery.html", head("Project Gallery | Sofa, Mattress & Upholstery Cleaning UAE",
                               "Browse our project gallery: sofa cleaning, mattress cleaning, upholstery cleaning, kitchen deep cleaning, leather restoration and nano coating across the UAE.",
                               "gallery.html", depth, jsonld=ld, body_class="has-dark-hero") + header("gallery.html", depth) + body + footer(depth))


# --------------------------------------------------------------------- WHY CHOOSE US
def build_why():
    depth = 0
    body = page_hero(
        "Why Choose NanoShield UAE",
        "Premium cleaning is a set of decisions, not a price point. Here is what we do differently — and why it shows "
        "in the finished result.",
        [("Home", "index.html"), ("Why Choose Us", None)], depth) + f"""
<section class="section">
  <div class="container">
    {section_head('The Difference', 'Six reasons clients stay with us', '', center=True)}
    <div class="grid g-3">
      <div class="card" data-reveal><div class="card__icon">{icon('target')}</div>
        <h3>We identify before we treat</h3><p>Viscose, chenille, aniline leather and stone composites all behave
        differently. We establish what we're working with first, so the method fits the material.</p></div>
      <div class="card" data-reveal data-reveal-delay="60"><div class="card__icon">{icon('shield-check')}</div>
        <h3>We test on a discreet area</h3><p>A small, hidden test tells us more than any label. It confirms
        colourfastness and expected results before the full surface is committed.</p></div>
      <div class="card" data-reveal data-reveal-delay="120"><div class="card__icon">{icon('sparkles')}</div>
        <h3>We finish what we start</h3><p>Seams, crevices, skirting edges and the underside of cushions. The parts
        nobody photographs are where a rushed job shows.</p></div>
      <div class="card" data-reveal><div class="card__icon">{icon('droplets')}</div>
        <h3>We control moisture</h3><p>Over-wetting is the most common cause of marks, odour and slow drying. We use
        controlled application and set up air movement before leaving.</p></div>
      <div class="card" data-reveal data-reveal-delay="60"><div class="card__icon">{icon('message')}</div>
        <h3>We tell you the truth</h3><p>Some stains lighten rather than disappear. Some finishes need repair, not
        cleaning. You'll hear that before we begin, not after.</p></div>
      <div class="card" data-reveal data-reveal-delay="120"><div class="card__icon">{icon('clock')}</div>
        <h3>We respect the schedule</h3><p>Confirmed appointment windows, tidy working practice and a handover at the
        end. Your day shouldn't be disrupted longer than necessary.</p></div>
    </div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    <div class="split">
      <div data-reveal="left">
        <span class="eyebrow">What to Expect</span>
        <h2>From first message to finished space</h2>
        <div class="value-list" style="margin-top:1.8rem">
          <div class="value"><span class="value__ico">{icon('message')}</span><div><h3 class="value__h">1. You tell us what you need</h3>
            <p>Use the form, WhatsApp or a call. Photos help us quote accurately.</p></div></div>
          <div class="value"><span class="value__ico">{icon('file-text')}</span><div><h3 class="value__h">2. We scope and quote</h3>
            <p>A clear price based on the items, materials and condition — plus an on-site check where needed.</p></div></div>
          <div class="value"><span class="value__ico">{icon('calendar')}</span><div><h3 class="value__h">3. You pick a time</h3>
            <p>Choose the slot that suits you; we confirm the appointment in writing.</p></div></div>
          <div class="value"><span class="value__ico">{icon('users')}</span><div><h3 class="value__h">4. We carry out the work</h3>
            <p>Uniformed technicians, protected floors, careful process, no surprises.</p></div></div>
          <div class="value"><span class="value__ico">{icon('check-circle')}</span><div><h3 class="value__h">5. We hand over</h3>
            <p>We inspect with you and explain aftercare and how long to allow for drying.</p></div></div>
        </div>
      </div>
      <div class="split__media" data-reveal="right">
        {rimg('about-team.jpg', depth, 'NanoShield UAE technicians arriving for a scheduled cleaning appointment', sizes='(max-width:1024px) 92vw, 44vw')}
      </div>
    </div>
  </div>
</section>

<section class="section section--navy">
  <div class="container">
    {section_head('Standards', 'What we will never do', '', center=True, light=True)}
    <div class="why__grid" data-reveal>
      <div class="why__item"><div class="why__icon">{icon('alert')}</div><h3>Promise a stain will vanish</h3>
        <p>We say what is realistic, then do the best work possible to get there.</p></div>
      <div class="why__item"><div class="why__icon">{icon('alert')}</div><h3>Use one product for everything</h3>
        <p>Surface-appropriate products, always — even if it means working more slowly.</p></div>
      <div class="why__item"><div class="why__icon">{icon('alert')}</div><h3>Leave a space wet or unfinished</h3>
        <p>Moisture is controlled and the job is inspected before we consider it done.</p></div>
      <div class="why__item"><div class="why__icon">{icon('alert')}</div><h3>Quote without understanding</h3>
        <p>We ask questions first, because an accurate price needs an accurate scope.</p></div>
      <div class="why__item"><div class="why__icon">{icon('alert')}</div><h3>Make claims we can't support</h3>
        <p>No invented certifications, no medical promises, no exaggerated technical language.</p></div>
      <div class="why__item"><div class="why__icon">{icon('alert')}</div><h3>Treat your home as a job site</h3>
        <p>Floors protected, belongings respected, privacy honoured.</p></div>
    </div>
  </div>
</section>
""" + cta_band("Book a team that takes the details seriously.",
              "Free quotation, honest scope, professional execution. Start with a short message.",
              depth) + quick_section(depth)

    ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("Why Choose Us", "why-choose-us.html")])]
    write("why-choose-us.html", head("Why Choose Us | NanoShield UAE Cleaning & Protection",
                                    "Material-first methods, honest expectations, careful moisture control and proper handovers — why UAE homes and businesses choose NanoShield UAE.",
                                    "why-choose-us.html", depth, jsonld=ld, body_class="has-dark-hero")
          + header("why-choose-us.html", depth) + body + footer(depth))


# --------------------------------------------------------------------- CONTACT
def build_contact():
    depth = 0
    faqs = "".join(f"""<details class="faq__item"><summary class="faq__q">{esc(q)}</summary>
      <div class="faq__a">{esc(a)}</div></details>""" for q, a in FAQS)
    body = page_hero(
        "Contact NanoShield UAE",
        "Call, WhatsApp, email or send a form. Tell us what needs attention and we'll come back to you promptly "
        "with the right options.",
        [("Home", "index.html"), ("Contact Us", None)], depth) + f"""
<section class="section">
  <div class="container">
    <div class="contact-layout">
      <div data-reveal="left">
        <span class="eyebrow">Get in Touch</span>
        <h2 style="margin-bottom:1.4rem">We're ready when you are</h2>
        <div class="contact-info">
          <div class="contact-item"><span class="contact-item__ico">{icon('phone')}</span>
            <div><b>Call us</b><a href="tel:{C['phoneHref']}">{esc(C['phone'])}</a></div></div>
          <div class="contact-item"><span class="contact-item__ico">{icon('whatsapp')}</span>
            <div><b>WhatsApp</b><a data-wa href="{wa_href()}">Start a conversation</a></div></div>
          <div class="contact-item"><span class="contact-item__ico">{icon('mail')}</span>
            <div><b>Email</b><a href="mailto:{C['email']}">{esc(C['email'])}</a></div></div>
          <div class="contact-item"><span class="contact-item__ico">{icon('map-pin')}</span>
            <div><b>Service area</b><p>{esc(', '.join(C['serviceAreas']))}</p></div></div>
          <div class="contact-item"><span class="contact-item__ico">{icon('clock')}</span>
            <div><b>Hours</b><p>{esc(C['hours'])}</p></div></div>
        </div>
        <a class="btn btn--whatsapp btn--block" style="margin-top:1rem" data-wa href="{wa_href()}">{WA_ICON} Message us on WhatsApp</a>
        <div class="map-card" style="margin-top:1rem">
          <div class="map-card__inner">
            {icon('map-pin')}
            <h3 class="map-card__h">Serving the whole UAE</h3>
            <p>Based in {esc(C['addressLocality'])} · coverage across all seven emirates</p>
            <a class="text-link" href="tel:{C['phoneHref']}">Call for coverage in your area {icon('arrow-right')}</a>
          </div>
        </div>
      </div>
      <div data-reveal="right">
        {contact_form(depth, prefix="cf")}
      </div>
    </div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    {section_head('FAQ', 'Before you get in touch', '', center=True)}
    <div class="faq" data-reveal>{faqs}</div>
  </div>
</section>
""" + cta_band("Prefer a price straight away?",
              "The quotation form takes about a minute and gives us everything we need to price accurately.",
              depth, primary=("Request a Free Quote", "quote.html"), wa=False)

    ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("Contact Us", "contact.html")]), faq_ld(FAQS)]
    write("contact.html", head("Contact NanoShield UAE | Cleaning & Nano Coating",
                               "Contact NanoShield UAE by phone, WhatsApp or email. Serving Abu Dhabi, Dubai, Sharjah and all seven emirates with premium cleaning and nano-coating services.",
                               "contact.html", depth, jsonld=ld, body_class="has-dark-hero")
          + header("contact.html", depth) + body + footer(depth))


# --------------------------------------------------------------------- QUOTE
def build_quote():
    depth = 0
    body = page_hero(
        "Request a Free Quote",
        "Share a few details and we'll come back with a clear price and available appointment times. No obligation, "
        "no pressure.",
        [("Home", "index.html"), ("Request a Free Quote", None)], depth) + f"""
<section class="section">
  <div class="container">
    <div class="layout layout--quote">
      <div data-reveal="left">
        {quote_form(depth, prefix="qf")}
      </div>
      <aside class="sticky-card" data-reveal="right">
        <div class="card" style="margin-bottom:1rem">
          <div class="card__icon">{icon('file-text')}</div>
          <h2 class="card__h">What happens next</h2>
          <div class="value-list" style="margin-top:1rem">
            <div class="value"><span class="value__ico">{icon('check')}</span><div><h3 class="value__h">We read your request</h3>
              <p>A team member reviews the details and photos you send.</p></div></div>
            <div class="value"><span class="value__ico">{icon('check')}</span><div><h3 class="value__h">We quote clearly</h3>
              <p>Scope and price, with an on-site check offered where useful.</p></div></div>
            <div class="value"><span class="value__ico">{icon('check')}</span><div><h3 class="value__h">You choose a time</h3>
              <p>Confirm a slot that works and we'll book it in.</p></div></div>
          </div>
        </div>
        <div class="card" style="background:linear-gradient(140deg,#092B55,#1265C8);border:0;color:#fff">
          <h2 class="card__h" style="color:#fff">Need it faster?</h2>
          <p style="color:rgba(255,255,255,.78);font-size:.92rem">WhatsApp us a photo and we can often give you a
          quick indication the same day.</p>
          <a class="btn btn--white btn--block" style="margin-top:1rem" data-wa href="{wa_href()}">{WA_ICON} Chat on WhatsApp</a>
          <a class="btn btn--glass btn--block" style="margin-top:.6rem" href="tel:{C['phoneHref']}">{icon('phone')} {esc(C['phone'])}</a>
        </div>
        <div class="badges" style="margin-top:1.2rem">
          <span class="badge">{icon('shield-check')} No obligation</span>
          <span class="badge">{icon('clock')} Prompt reply</span>
          <span class="badge">{icon('map-pin')} All emirates</span>
        </div>
      </aside>
    </div>
  </div>
</section>

<section class="section section--light">
  <div class="container">
    {section_head('Service Options', 'Not sure what you need?', 'Pick the closest match — we will advise on the right treatment.', center=True)}
    <div class="grid g-3">
      {''.join(f'''<a class="card" href="{P('services/' + s['slug'] + '.html', depth)}" style="display:block">
        <div class="card__icon">{icon(s['icon'])}</div><h3>{esc(s['name'])}</h3>
        <p>{esc(s['short'])}</p></a>''' for s in SERVICES)}
    </div>
  </div>
</section>
"""
    ld = [org_ld(), crumbs_ld([("Home", "index.html"), ("Request a Free Quote", "quote.html")])]
    write("quote.html", head("Request a Free Quote | Cleaning Services UAE | NanoShield",
                             "Request a free cleaning or nano-coating quote in the UAE. Tell us the service, property type and location and we'll respond with a clear price.",
                             "quote.html", depth, jsonld=ld, body_class="has-dark-hero")
          + header("quote.html", depth) + body + footer(depth))


# --------------------------------------------------------------------- LEGAL
def legal_page(filename, title, desc, updated, sections, ld_extra=None):
    depth = 0
    toc = "".join(f'<li><a href="#{sid}">{esc(head)}</a></li>' for sid, head, _ in sections)
    body_html = ""
    for sid, head_t, content in sections:
        body_html += f'<h2 id="{sid}">{esc(head_t)}</h2>{content}'
    body = f"""<section class="page-hero" style="padding-bottom:clamp(34px,4vw,52px)">
  <div class="container">
    <div class="page-hero__inner">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{P('index.html', depth)}">Home</a>{icon('chevron-right')}<span>{esc(title)}</span></nav>
      <h1>{esc(title)}</h1>
      <p>This page explains how {esc(C['name'])} handles this area of our business. It is written in plain language.</p>
    </div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="prose">
      <p class="updated">{icon('calendar')} Last updated: {updated}</p>
      <div class="toc"><h2 class="toc__h">On this page</h2><ol>{toc}</ol></div>
      {body_html}
      <div class="card" style="margin-top:2.5rem;background:var(--light);border-color:var(--line)">
        <h3 style="font-size:1.02rem">Questions about this page?</h3>
        <p style="font-size:.93rem">Contact our team at <a href="mailto:{C['email']}">{esc(C['email'])}</a> or call
        <a href="tel:{C['phoneHref']}">{esc(C['phone'])}</a>. We are happy to clarify anything.</p>
        <a class="btn btn--sm" style="margin-top:.8rem" href="{P('contact.html', depth)}">Contact us {icon('arrow-right')}</a>
      </div>
    </div>
  </div>
</section>"""
    ld = [org_ld(), crumbs_ld([("Home", "index.html"), (title, filename)])] + (ld_extra or [])
    write(filename, head(title + " | NanoShield UAE Cleaning & Coating", desc, filename, depth, jsonld=ld, body_class="has-dark-hero")
          + header("", depth) + body + footer(depth))


def build_privacy():
    p = lambda t: f"<p>{t}</p>"
    sections = [
        ("overview", "Overview", ""),
        ("information-we-collect", "Information we collect", ""),
        ("how-we-use", "How we use your information", ""),
        ("sharing", "Sharing and third parties", ""),
        ("retention", "How long we keep information", ""),
        ("rights", "Your choices and rights", ""),
        ("cookies", "Cookies and local storage", ""),
        ("security", "Security", ""),
        ("contact", "Contact us", ""),
    ]
    # Build sections properly with content attached
    full = (
        p(f"{esc(C['name'])} provides professional cleaning, restoration and nano-coating services in the United Arab "
          f"Emirates. This policy explains what information we collect through this website and our enquiries, why we "
          f"collect it, how we use it, and the choices you have.") +
        p("By using this website or submitting an enquiry, you agree to the practices described here. If you do not "
          "agree, please contact us by phone or WhatsApp instead of using the website forms.")
    )
    content_map = {
        "overview": full,
        "information-we-collect": (
            p("<strong>Information you give us.</strong> When you submit a contact form, a quotation request or a "
              "quick enquiry, we collect the details you enter — typically your name, phone number, email address, "
              "the service you are interested in, property type, location/area, preferred date and time, and any "
              "message or requirements you add. If you choose to upload reference photographs, we receive those "
              "images too.") +
            p("<strong>Information collected automatically.</strong> Our hosting provider may record standard "
              "technical information such as your IP address, browser type, pages visited and the time of your visit, "
              "for security and basic usage understanding. We do not use this website to build advertising profiles.")),
        "how-we-use": p("We use your information to respond to your enquiry, prepare and send a quotation, arrange "
                        "and carry out the service you request, communicate with you about your booking, keep basic "
                        "records of work carried out, and improve our services. We may contact you by phone, WhatsApp "
                        "or email to answer your question."),
        "sharing": (p("<strong>Form delivery.</strong> Enquiries submitted through this website are delivered to our "
                      "company email address using a third-party form-processing service, which processes the "
                      "submitted content on our behalf solely to deliver the email to us.") +
                    p("We do not sell your data. We do not share it with advertisers. We may share information with "
                      "service providers who help us operate the website or our business, or where we are required to "
                      "do so by UAE law.")),
        "retention": p("We keep enquiry and booking information only for as long as we need it to serve you and to "
                       "maintain reasonable business records, after which it is deleted or anonymised. If you ask us "
                       "to delete your information and we have no ongoing obligation to keep it, we will do so."),
        "rights": p("You can ask us what information we hold about you, request a correction, ask us to delete it, or "
                    "ask us to stop contacting you. Use the contact details below and we will respond within a "
                    "reasonable time."),
        "cookies": p("This website is built as a static site and does not set advertising or tracking cookies of its "
                     "own. To prevent accidental duplicate form submissions, a small value may be stored in your "
                     "browser's local storage. You can clear this at any time through your browser settings."),
        "security": p("We take reasonable technical and organisational measures to protect the information you send "
                      "us, including encrypted transmission of form submissions. No method of transmission over the "
                      "internet is completely secure, so please avoid sending sensitive documents through website "
                      "forms."),
        "contact": p("For any privacy question or request, email "
                     f"<a href=\"mailto:{C['email']}\">{esc(C['email'])}</a> or call "
                     f"<a href=\"tel:{C['phoneHref']}\">{esc(C['phone'])}</a>. Changes to this policy will be reflected "
                     "on this page with a new revision date."),
    }
    sections = [(sid, head, content_map[sid]) for sid, head, _ in sections]
    legal_page("privacy-policy.html", "Privacy Policy",
               f"How {C['name']} collects, uses and protects the information you share through this website and our enquiry forms.",
               UPDATED, sections)


def build_terms():
    p = lambda t: f"<p>{t}</p>"
    content = {
        "agreement": p(f"These terms govern your use of the {esc(C['name'])} website and the cleaning, restoration "
                       f"and nano-coating services we provide in the United Arab Emirates. By browsing this site or "
                       f"requesting a service, you agree to these terms."),
        "quotes": (p("Prices shown or discussed are quotations based on the information you provide — the service, "
                     "the number and type of items, the materials involved, the condition of the property and your "
                     "location. A quotation is not a final price if the actual scope differs materially from what was "
                     "described.") +
                   p("For some jobs we may recommend an on-site assessment before confirming a price. Quotations remain "
                     "valid for the period stated in the quotation itself.")),
        "bookings": (p("An appointment is confirmed once we have agreed a date and time with you and, where "
                       "applicable, issued a written confirmation. Please tell us in advance about parking restrictions, "
                       "building access, permits or lift reservations, because these affect the time available for the "
                       "work.") +
                     p("If you need to reschedule, please let us know as early as possible so the slot can be offered to "
                       "another client.")),
        "access": p("You agree to provide safe and reasonable access to the property, water and power where required, "
                    "and to ensure that valuables, fragile items and personal belongings are secured or moved before we "
                    "arrive. Please tell us about anything fragile, damaged or already defective before work begins."),
        "scope": (p("Our services are cleaning, restoration and surface-protection treatments. They are not repair, "
                    "structural, electrical or upholstery-manufacturing services. Where an item requires repair, "
                    "replacement or specialist intervention beyond cleaning, we will tell you rather than proceed.") +
                  p("Nano coating is a protective surface treatment with a working life that varies by material, "
                    "product and use. We do not represent it as permanent, or as making any surface impervious to "
                    "staining, liquid ingress or wear.")),
        "limits": (p("Results depend on the material and its condition. Some marks — including dye transfer, ink, "
                     "sun fading, burns, bleach damage, previous over-wetting or failed DIY treatments — may lighten "
                     "rather than disappear, and some cannot be improved at all. We advise you of realistic "
                     "expectations before treatment and will not proceed where we believe the risk outweighs the "
                     "benefit.") +
                   p("We make no medical or health claims of any kind. Cleaning can reduce dust and allergens in "
                   "fabric surfaces, but it is not a medical treatment.")),
        "liability": (p("We carry out our work with reasonable skill and care. If something we have done falls short, "
                        "please tell us promptly so we can inspect and, where appropriate, put it right. Any liability "
                        "is limited to the value of the service provided for the affected item, except where liability "
                        "cannot lawfully be limited.") +
                      p("We are not responsible for pre-existing damage, wear and tear, manufacturing defects, or "
                        "damage arising from information not disclosed to us (for example an unlabelled delicate "
                        "fabric or a previous unsuitable treatment).")),
        "payment": p("Payment terms, including any deposit, are confirmed in your quotation or booking confirmation. "
                     "Payment is due as stated in those documents. Prices are quoted in United Arab Emirates Dirhams "
                     "(AED) unless stated otherwise."),
        "cancellations": p("Cancellation and rescheduling arrangements are confirmed when your booking is made. "
                           "Please contact us as early as possible if your plans change."),
        "website": (p("The content of this website is provided for general information. Service descriptions are "
                      "indicative; the scope of your specific job is governed by your quotation. We may update prices, "
                      "services and content without notice.") +
                    p("All text, images, branding and design on this site are the property of "
                    f"{esc(C['name'])} or are used with permission, and may not be reproduced without our written "
                    "consent.")),
        "law": p("These terms are governed by the laws of the United Arab Emirates, and any dispute will be subject "
                 "to the jurisdiction of the competent courts of the UAE."),
    }
    sections = [
        ("agreement", "Agreement to these terms", content["agreement"]),
        ("quotes", "Quotations and pricing", content["quotes"]),
        ("bookings", "Bookings and appointments", content["bookings"]),
        ("access", "Access and preparation", content["access"]),
        ("scope", "Scope of services", content["scope"]),
        ("limits", "Results, limitations and expectations", content["limits"]),
        ("liability", "Liability", content["liability"]),
        ("payment", "Payment", content["payment"]),
        ("cancellations", "Cancellation and rescheduling", content["cancellations"]),
        ("website", "Website content and intellectual property", content["website"]),
        ("law", "Governing law", content["law"]),
    ]
    legal_page("terms.html", "Terms & Conditions",
               f"The terms and conditions governing {C['name']} services and use of this website.",
               UPDATED, sections)


# --------------------------------------------------------------------- 404
def build_404():
    depth = 0
    body = f"""<section class="page-hero" style="min-height:52vh;display:grid;place-items:center;text-align:center">
  <div class="container">
    <div style="max-width:620px;margin-inline:auto">
      <span class="eyebrow eyebrow--light" style="justify-content:center">Error 404</span>
      <h1 style="margin-inline:auto">This page has been cleaned away.</h1>
      <p style="margin-inline:auto">The page you're looking for doesn't exist or has moved. Let's get you back to something useful.</p>
      <div style="display:flex;gap:.7rem;justify-content:center;flex-wrap:wrap;margin-top:1.8rem">
        <a class="btn btn--white" href="{P('index.html', depth)}">Back to home {icon('arrow-right')}</a>
        <a class="btn btn--glass" href="{P('services.html', depth)}">Our services</a>
      </div>
    </div>
  </div>
</section>"""
    write("404.html", head("Page Not Found | NanoShield UAE Cleaning & Coating",
                           "The page you are looking for could not be found. Browse our cleaning and nano-coating services or contact NanoShield UAE.",
                           "404.html", depth, body_class="has-dark-hero") .replace('content="index, follow, max-image-preview:large"',
                                                      'content="noindex, follow"')
          + header("", depth) + body + footer(depth))


# --------------------------------------------------------------------- generated assets
def build_config_js():
    cfg = {
        "company": C["name"],
        "email": C["email"],
        "phone": C["phone"],
        "whatsapp": C["whatsapp"],
        "whatsappMessage": C["whatsappMessage"],
        "web3formsKey": F.get("web3formsKey", ""),
        "web3formsEndpoint": "https://api.web3forms.com/submit",
        "phpMailer": F.get("phpMailer", "") or "",
        "sendCopyToCustomer": bool(F.get("sendCopyToCustomer", True)),
    }
    js = ("/* AUTO-GENERATED by build.py from site.json — edit site.json, not this file. */\n"
          "window.NANOSHIELD_CONFIG = " + json.dumps(cfg, indent=2, ensure_ascii=False) + ";\n")
    write("assets/js/config.js", js)


def build_php():
    """Emit api/send.php from src/send.php, injecting the configured destination."""
    src = os.path.join(ROOT, "src", "send.php")
    with open(src, encoding="utf-8") as fh:
        php = fh.read()
    php = php.replace("__DEST_EMAIL__", C["email"])
    os.makedirs(os.path.join(ROOT, "api"), exist_ok=True)
    write("api/send.php", php)


def build_seo_files():
    urls = ["index.html", "about.html", "services.html", "gallery.html", "why-choose-us.html",
            "contact.html", "quote.html", "privacy-policy.html", "terms.html"] + \
           ["services/" + s["slug"] + ".html" for s in SERVICES]
    today = datetime.date.today().isoformat()
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    prio = {"index.html": "1.0", "services.html": "0.9", "quote.html": "0.9", "contact.html": "0.9",
            "gallery.html": "0.8", "about.html": "0.8", "why-choose-us.html": "0.7"}
    for u in urls:
        loc = absurl(u) if u != "index.html" else C["domain"].rstrip("/") + "/"
        p = prio.get(u, "0.7" if u.startswith("services/") else "0.4")
        xml.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod>"
                   f"<changefreq>monthly</changefreq><priority>{p}</priority></url>")
    xml.append("</urlset>")
    write("sitemap.xml", "\n".join(xml))

    write("robots.txt", f"""# NanoShield UAE
User-agent: *
Allow: /
Disallow: /api/

Sitemap: {absurl('sitemap.xml')}
""")

    write(".htaccess", """# NanoShield UAE — static hosting helpers (Apache)
DirectoryIndex index.html
ErrorDocument 404 /404.html

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css text/javascript application/javascript application/json image/svg+xml
</IfModule>

<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType image/jpeg "access plus 6 months"
  ExpiresByType image/webp "access plus 6 months"
  ExpiresByType image/svg+xml "access plus 1 year"
  ExpiresByType text/html "access plus 1 hour"
</IfModule>

<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set X-Frame-Options "SAMEORIGIN"
  Header always set Permissions-Policy "geolocation=(), microphone=(), camera=()"
</IfModule>

# Clean URLs: /about -> /about.html
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteCond %{REQUEST_FILENAME} !-f
  RewriteCond %{REQUEST_FILENAME}.html -f
  RewriteRule ^(.+)$ $1.html [L]
</IfModule>

# Protect mail log
<Files "submissions.log">
  Require all denied
</Files>
""")


# --------------------------------------------------------------------- write
def write(relpath, content):
    path = os.path.join(ROOT, relpath)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print("  wrote", relpath, f"({len(content) // 1024}KB)")


if __name__ == "__main__":
    print("Building NanoShield UAE…")
    build_config_js()
    build_home()
    build_about()
    build_services()
    build_service_pages()
    build_gallery()
    build_why()
    build_contact()
    build_quote()
    build_privacy()
    build_terms()
    build_404()
    build_php()
    build_seo_files()
    print("Done.")
