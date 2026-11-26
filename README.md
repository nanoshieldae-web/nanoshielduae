<<<<<<< HEAD
# NanoShield UAE — Website

**Clean. Restore. Protect.**
A complete, production-ready static website for NanoShield UAE — premium cleaning, restoration and nano-coating services across the UAE.

---

## 1. What's included

| Page | File | Notes |
|---|---|---|
| Home | `index.html` | Hero, Our Promise, stats strip, 6 services, why us, gallery teaser, reviews, FAQ, CTA |
| About Us | `about.html` | Story, mission/vision/promise, six values, four-stage method, coverage |
| Our Services | `services.html` | Overview grid + alternating detail rows + quick enquiry form |
| Service detail ×6 | `services/*.html` | Sofa, Fabric & Upholstery, Leather, Mattress, Kitchen Deep Cleaning, Nano Coating — each with photography, description, benefits, 4-stage process, applications, FAQs, sidebar enquiry form, related services |
| Gallery / Projects | `gallery.html` | 6 category filters, lightbox (keyboard + swipe), easy image replacement |
| Why Choose Us | `why-choose-us.html` | Six differentiators, client journey, "what we will never do" |
| Contact Us | `contact.html` | Full contact form, contact cards, all FAQs, WhatsApp CTAs |
| Request a Free Quote | `quote.html` | Full quotation form (property type, date/time, photo upload) |
| Privacy Policy | `privacy-policy.html` | Plain-language, TOC, honest about third-party form delivery |
| Terms & Conditions | `terms.html` | Quotes, bookings, scope, results, liability — no invented guarantees |
| 404 | `404.html` | Branded not-found page (noindex) |

Plus: `sitemap.xml`, `robots.txt`, `.htaccess` (gzip, caching, security headers, clean URLs, 404), `api/send.php` (PHP mail fallback), `404.html`.

**No external dependencies.** Fonts are self-hosted (`assets/fonts`), icons are inline SVG, all JavaScript is vanilla. The site works offline apart from the form endpoint.

---

## 2. Before you go live — 3 required steps

Everything is generated from **`site.json`**. Edit values there, then rebuild:

```bash
python3 build.py
```

### Step 1 — Company details (DONE)
Already configured from your details in `site.json`:

```json
"email": "nanoshieldae@gmail.com",
"phone": "+971 52 120 2908",
"phoneHref": "+971521202908",
"whatsapp": "971521202908"
```

These are live in the header, footer, contact page, privacy/terms pages, all structured data, every `tel:` link, and all `wa.me` links (with the pre-filled message). `api/send.php` is already set to deliver to the Gmail address.

**Social profiles (DONE):** Instagram `instagram.com/nanoshield.uae` and Facebook `facebook.com/profile.php?id=61597106423980` are live in the footer of all 16 pages and in the JSON-LD `sameAs` array. LinkedIn and TikTok are deliberately omitted — leave them empty in `site.json` and the icons simply don't render.

Still placeholders — update when you have them: `domain` and `addressLocality`.

### Step 2 — Gmail delivery (one remaining action: your App Password)

Your forms are set to deliver through **Gmail SMTP** (`forms.phpMailer = "api/send.php"` in `site.json`). The mailer is written and tested, but it cannot authenticate without your App Password — **and that password must never be in the website code or in this workspace.**

**Get an App Password (2 minutes):**
1. Google Account → **Security** → turn on **2-Step Verification** (required).
2. Security → **App passwords** → create one named "NanoShield Website".
3. Copy the 16-character code. *(Your normal Gmail password will not work — Google blocks it for this.)*

**Give it to the mailer** — either way, never in the repo:

| Method | How |
|---|---|
| **Environment variables** (best) | In your host's panel set `NANOSHIELD_SMTP_USER=nanoshieldae@gmail.com` and `NANOSHIELD_SMTP_PASS=<16-char code>` |
| **Config file outside web root** | Copy `mail-config.example.php` → `mail-config.php`, fill in the two SMTP values, upload one level above `public_html` |

`api/send.php` checks environment variables first, then `../mail-config.php`, then `api/mail-config.php`. Do not put credentials in `site.json` or `assets/js/config.js` — both ship to the browser / live in the repo.

**Then send one test enquiry from the live site** and confirm it lands in the Gmail inbox (check Spam the first time and mark it "Not spam").

> ⚠️ **Gmail SMTP needs PHP hosting.** Your configured `api/send.php` cannot run on a static-only host (Netlify, GitHub Pages, Cloudflare Pages) — PHP will not execute there. If you are hosting statically, use Web3Forms instead: get a free key at <https://web3forms.com> for `nanoshieldae@gmail.com` and set `"web3formsKey"` in `site.json`. The site handles both: if PHP is missing it shows an honest "please email/WhatsApp us" message instead of breaking.

#### Why the mailer is the way it is
- Uses an authenticated SMTP conversation over TLS, so Gmail accepts the mail reliably and your messages are not treated as anonymous spam.
- `Reply-To` is set to the customer, so hitting "Reply" in Gmail answers them directly.
- Journals every enquiry to `api/submissions.log` (blocked from the web by `.htaccess`) so a delivery failure never loses a lead.
- If a submission fails, the customer sees a clear message with your Gmail address and WhatsApp link — never a fake "sent" confirmation.

### Step 3 — Reviews
`site.json` → `testimonials` is intentionally **empty**. The site then shows an honest card instead of fake 5-star quotes. Add genuine, permission-granted reviews like this:

```json
"testimonials": [
  { "name": "Aisha A.", "meta": "Al Reem Island, Abu Dhabi · Sofa cleaning", "rating": 5,
    "quote": "..." }
]
```

---

## 3. Forms — what's implemented

Three forms, all wired identically:

| Form | Location | Fields |
|---|---|---|
| General contact | `contact.html` | Name, email, mobile, service, subject, message, consent |
| Free quote | `quote.html` | Name, phone, email, property type (Residential/Commercial), service, location, preferred date, preferred time, requirements, photo upload (up to 5 images, 5 MB each) |
| Quick enquiry | `services.html`, each service page, `gallery.html` | Name, phone, service, message |

Behaviour:

- **Subject includes the form type**, e.g. `[Free Quote Request] NanoShield UAE website — Aisha Al Suwaidi`.
- **All fields are in the email body** *and* as structured fields.
- **Customer acknowledgement** email when Web3Forms or the PHP mailer is used (toggle with `sendCopyToCustomer`).
- **Validation:** required fields, email format, international phone numbers (7–15 digits), minimum message length, file type/size. Inline messages, first error focused and scrolled into view.
- **Spam protection:** honeypot field (`company_website`) on every form, plus silent rejection server-side. A CAPTCHA slot is intentionally left out rather than half-implemented — add hCaptcha/Turnstile if spam becomes an issue.
- **Duplicate prevention:** a 45-second window per form (localStorage), so a double-click can't send twice.
- **Loading states**, clear success message, and clear failure message that always offers a phone/email/WhatsApp route.
- **Never fakes success.** If nothing is configured, the user is told so.

---

## 4. Verification performed

Five independent suites, all green on the final build — **115 checks, 0 failures**:

| Suite | Result | What it proves |
|---|---|---|
| `qa_test.py` | **31 passed · 0 failures** | Static link/asset/meta checks, forms end-to-end in a real browser, PHP `mail()`, honeypot, duplicate guard, honest failure paths, WhatsApp/phone/email wiring |
| `qa_mail.py` | **16 passed · 0 failed** | Gmail SMTP client against a real SMTP server: AUTH LOGIN, implicit SSL (465), STARTTLS (587), plaintext, headers, dot-stuffing, attachments, wrong-password failure |
| `qa_browsers.py` | **15 passed · 0 failed** | All 16 pages × **Firefox, WebKit and Chromium**: fonts/images load, no JS errors, FAQ, gallery filter, lightbox, form validation + submit, mobile drawer, sticky header, 6 widths |
| `qa_audit.py` | **25 passed · 0 warnings · 0 failures** | HTML5 validity, axe WCAG 2.1 AA, heading order, 12 viewports × 3 engines, 15-page link crawl, JSON-LD validity, unique metadata, reduced-motion, no-JS rendering |
| `qa_links.py` | **28 passed · 0 warnings · 0 failures** | Every phone / email / WhatsApp value and every `wa.me` message verified character-for-character on all 16 pages, then **all 3,420 interactive elements** clicked or inspected across **4 viewports** (360, 390, 834, 1440): visible, not occluded, wired to a real target, 44px+ touch targets |

```bash
python3 qa_test.py       # pip install playwright && playwright install chromium
python3 qa_mail.py       # needs PHP 8 + openssl
python3 qa_browsers.py   # playwright install firefox webkit
python3 qa_audit.py      # pip install html5lib  + axe-core at /tmp/axe
python3 qa_links.py      # contact values + every button/link, 4 viewports
```

### Bugs this audit caught and fixed (all were real)

| Issue | Impact | Fix |
|---|---|---|
| `data-label="Subject"` + `class="input"` with no space | malformed HTML: the Subject field lost its styling, duplicate `class` attribute | builder normalises extra attributes |
| Logo `aria-label` differed from visible text | WCAG 2.5.3 failure on 16 pages | wordmark rebuilt as SVG text — precise spacing, accessible name = visible text |
| `h4` column headings directly under `h1`/`h2` | broken heading structure (screen-reader navigation) | normalised to `h2`/`h3` with design-token classes preserving appearance |
| Gallery tiles were `<figure role="button">` | `aria-required-children` **critical** violation; keyboard users could not activate tiles | real `<button>` inside `<li>`, caption text names the button |
| `href="#"` on every WhatsApp link | broken links with JS disabled / for crawlers | real `wa.me` hrefs server-rendered by the builder |
| `.gallery__cap` overlays swallowed clicks | lightbox tile unclickable in Firefox/WebKit | `pointer-events:none` on overlays |
| `translateX(22px)` reveal offsets | 8–11px horizontal overflow at 320px | vertical-only reveal on small screens + `overflow-x: clip` |
| Consent checkbox not associated with its label | WCAG 1.3.1 / 4.1.2 failure | explicit `for`/`id` |
| Floating buttons outside any landmark | `region` violation on 16 pages | wrapped in `<aside aria-label="Quick contact">` |
| Titles/descriptions outside Google's display range | truncation in SERPs | rewritten to 50–66 chars titles, ≤165 char descriptions |
| `icon()` emitted unsized `<svg>` for outline glyphs | **footer chevrons rendered ~300×150px**, blowing out the footer on mobile; social glyphs were invisible blobs | intrinsic `width`/`height` in the helper + stroke applied to outline brand marks (CSS §39) |
| Instagram/LinkedIn/TikTok listed as *filled* icons although drawn as line art | the glyphs rendered as solid blobs instead of clean outlines | corrected the `FILLED` set in `site_data.py` — only true solid marks are filled |
| 83 mobile tap targets under 44px | footer links, social icons, logo, "View service" links hard to hit with a thumb | sized to 44px at ≤1023px without changing the look (CSS §37–38) |
| Hamburger clipped at 360px and below | last 4px of the menu button cut off, unreachable edge | header re-flowed for ≤400px / ≤340px (CSS §40) |
| Six service pages had a different WhatsApp message | inconsistent, and would have missed the required pre-filled text | unified to one exact message site-wide |

**Not verified:** the handshake against Google's own servers — that needs your App Password (§2 Step 2). Everything up to the credentials is tested.

### Production numbers

- HTML: **7–12 KB gzipped** per page; total deploy size **~5.4 MB** (images are the bulk, all with 4 responsive widths).
- No external requests: fonts self-hosted, icons inline SVG, zero third-party JS.
- `robots.txt`, `sitemap.xml`, `.htaccess` (gzip, 1-year asset caching, security headers, clean URLs, custom 404) all in place.

## 5. Replacing images

All photography lives in `assets/img/` with responsive variants (`-480`, `-760`, `-1200`).

- **Gallery:** edit the `GALLERY` list in `site_data.py` (`filename, category, title, kind, wide?`), drop new photos in `assets/img/`, rebuild.
- **Services:** each entry in `SERVICES` (`site_data.py`) has an `image` key.
- **Hero / about:** referenced by filename in `build.py`.
- After adding a JPG, regenerate the resized variants (see the helper at the top of `qa_test.py` or simply resize to 1440px wide and mirror the naming pattern).

The current photos are representative stock-style imagery, which the gallery page states openly in a caption. Replace them with real project photographs as they become available.

---

## 6. Design system

| Token | Value |
|---|---|
| Primary (deep navy) | `#092B55` |
| Secondary (royal blue) | `#1265C8` |
| Accent (aqua) | `#12B8C5` |
| Light sections | `#F3F7FC` |
| Text | `#172435` |
| Display type | Plus Jakarta Sans (700/800) |
| Body type | Inter (300–600) |

Mobile-first; breakpoints at 1180 / 1024 / 720 / 480px. Motion respects `prefers-reduced-motion`, and scroll-reveal is progressive enhancement — content is never hidden if JavaScript fails (`html.no-js` + a 3-second safety net).

---

## 7. SEO

Per-page titles, meta descriptions, canonical URLs, Open Graph and Twitter cards, unique H1 per page, descriptive alt text, `sitemap.xml`, `robots.txt`, `LocalBusiness` + `Service` + `FAQPage` + `BreadcrumbList` + `ImageGallery` structured data, semantic landmarks, skip link, and clean URLs.

**Structured data only contains verified facts** — no fake ratings, reviews, founding dates, certifications or award claims. When you have genuine data (aggregate ratings, geocoordinates, opening hours per branch), add it to `org_ld()` in `build.py`.

Keyword themes targeted: professional cleaning services UAE, sofa cleaning UAE, mattress cleaning UAE, upholstery cleaning UAE, kitchen deep cleaning UAE, nano coating UAE.

---

## 8. Deployment

Any static host. Upload the folder contents (excluding `build.py`, `site_data.py`, `site.json`, `qa_test.py`, `README.md` if you prefer).

- **Netlify / Vercel / Cloudflare Pages:** build command none, publish directory `/`.
- **GitHub Pages:** push the site files; `404.html` and `.htaccess` behave as expected (`404.html` is used natively).
- **Apache / cPanel:** `.htaccess` already enables gzip, long-lived asset caching, security headers, clean URLs and a custom 404.

Then: update `domain` in `site.json`, rebuild, submit `sitemap.xml` in Google Search Console, and connect the site to the Google Business Profile.

---

## 9. Maintenance

```bash
python3 build.py      # regenerate all HTML, config.js, sitemap, robots, .htaccess, send.php
python3 qa_test.py    # regression check after edits
```

Content lives in `site_data.py` (services, FAQs, gallery, nav). Business details live in `site.json`. The mailer source is `src/send.php` (the builder copies it to `api/send.php` and injects the destination inbox — edit the source, not the generated copy). Layout/labels live in `build.py`. Styles in `assets/css/style.css`. Behaviour in `assets/js/main.js` — no build step required for CSS/JS.

---

## 10. Go-live checklist

Copy this into your project tracker.

- [ ] `site.json` → replace `domain`, `addressLocality`, and the four `social` URLs
- [ ] Gmail **App Password** created and stored as `NANOSHIELD_SMTP_PASS` (or in `mail-config.php` above the web root)
- [ ] `mail-config.php` is **not** in the deployed folder and **not** in git
- [ ] Deploy to a **PHP host** (or add a Web3Forms key if hosting statically)
- [ ] Send one enquiry from Contact, Quote and Quick forms → confirm arrival in Gmail **and** the customer acknowledgement
- [ ] Check Gmail Spam once; mark "Not spam"
- [ ] Upload real project photos to `assets/img/` and update `GALLERY` in `site_data.py`, then `python3 build.py`
- [ ] Add genuine client reviews to `testimonials` in `site.json`
- [ ] Update the `Last updated` date on Privacy/Terms if you change policy wording
- [ ] Submit `sitemap.xml` in Google Search Console; link the site to your Google Business Profile
- [ ] Confirm `https://` and the www/non-www redirect on the host
- [ ] Optional: add Google Analytics/Search Console verification tag to `head()` in `build.py`
=======
# nanoshielduae
>>>>>>> origin/main
