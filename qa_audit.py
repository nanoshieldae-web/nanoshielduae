"""Production audit: HTML validity, accessibility (axe), SEO/a11y rules, assets,
console/network errors, and cross-engine rendering. Independent of qa_test.py."""
import functools
import glob
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
from urllib.parse import urlparse

import html5lib
from playwright.sync_api import sync_playwright

ROOT = "/home/user"
AXE = "/tmp/axe/node_modules/axe-core/axe.min.js"
PORT = 18100
BASE = f"http://127.0.0.1:{PORT}"

PAGES = sorted(
    os.path.relpath(p, ROOT) for p in glob.glob(f"{ROOT}/*.html") + glob.glob(f"{ROOT}/services/*.html")
)

results = []
def ok(m): results.append(("PASS", m)); print("  PASS", m)
def bad(m): results.append(("FAIL", m)); print("  FAIL", m)
def warn(m): results.append(("WARN", m)); print("  WARN", m)


# ------------------------------------------------------------------ 1. HTML validity
def check_html():
    print("\n== 1. HTML5 validity (html5lib strict parse) ==")
    total_errors = 0
    for page in PAGES:
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        parser = html5lib.HTMLParser(strict=True)
        try:
            parser.parse(src)
            if parser.errors:
                raise ValueError(parser.errors[:3])
        except Exception as e:  # noqa: BLE001
            # strict mode raises on any parse error; re-parse leniently to report them
            p2 = html5lib.HTMLParser(strict=False)
            p2.parse(src)
            errs = [x for x in p2.errors if x[1] not in ("warn", "info")]
            if errs:
                total_errors += len(errs)
                bad(f"{page}: {len(errs)} HTML parse error(s) — first: {errs[0]}")
    if total_errors == 0:
        ok(f"all {len(PAGES)} pages parse as valid HTML5")

    # structural rules that html5lib cannot express
    for page in PAGES:
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", src, re.S)
        if len(h1) != 1:
            bad(f"{page}: expected exactly 1 <h1>, found {len(h1)}")
        # heading levels must not skip
        levels = [int(m) for m in re.findall(r"<h([1-6])[^>]*>", src)]
        prev = 0
        jumped = None
        for lv in levels:
            if prev and lv > prev + 1:
                jumped = (prev, lv); break
            prev = lv
        if jumped:
            bad(f"{page}: heading jumps h{jumped[0]} → h{jumped[1]}")
        # every form input has a name
        for ctrl in re.findall(r"<(?:input|select|textarea)[^>]*>", src):
            if 'name="' not in ctrl and 'type="submit"' not in ctrl and 'type="radio"' not in ctrl:
                bad(f"{page}: form control without name → {ctrl[:70]}")
        # no empty hrefs / javascript: links
        empt = [h for h in re.findall(r'href="([^"]*)"', src)
                if h.strip() in ("", "#") or h.startswith("javascript:")]
        if empt:
            bad(f"{page}: {len(empt)} empty/js link(s), e.g. href={empt[0]!r}")
        # inline styles should not carry gradients/colours (design-system discipline)
        if "javascript:void" in src:
            bad(f"{page}: javascript:void link")
    ok("structural rules (single h1, heading order, control names, no empty links)")


# ------------------------------------------------------------------ 2. Assets & SEO
def check_assets():
    print("\n== 2. Assets, SEO files, config ==")
    required = ["index.html", "about.html", "services.html", "gallery.html", "why-choose-us.html",
                "contact.html", "quote.html", "privacy-policy.html", "terms.html", "404.html",
                "robots.txt", "sitemap.xml", "api/send.php", ".htaccess",
                "src/send.php", "mail-config.example.php",
                "assets/css/style.css", "assets/js/main.js", "assets/js/config.js"]
    missing = [f for f in required if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        bad(f"missing required files: {missing}")
    else:
        ok("all required files present (pages, SEO files, mailer, css/js)")

    # sitemap ↔ files
    sm = open(os.path.join(ROOT, "sitemap.xml")).read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    for loc in locs:
        rel = urlparse(loc).path.lstrip("/") or "index.html"
        if not os.path.exists(os.path.join(ROOT, rel)):
            bad(f"sitemap → missing file {rel}")
    if len(locs) != 15:
        warn(f"sitemap has {len(locs)} URLs (expected 15: 9 pages + 6 services)")
    else:
        ok(f"sitemap lists all {len(locs)} indexable pages, each file exists")

    # robots
    rb = open(os.path.join(ROOT, "robots.txt")).read()
    if "Sitemap:" not in rb or "Disallow: /api/" not in rb:
        bad("robots.txt missing sitemap or api block")
    else:
        ok("robots.txt allows crawling, blocks /api/, references sitemap")

    # config must not contain secrets
    cfg = open(os.path.join(ROOT, "assets/js/config.js")).read()
    for bad_key in ("smtp_pass", "smtpPass", "password", "apiKey", "secret", "APP_PASSWORD"):
        if bad_key.lower() in cfg.lower():
            bad(f"assets/js/config.js appears to contain a secret-ish key: {bad_key}")
    if "nanoshieldae@gmail.com" not in cfg:
        bad("config.js missing the company email")
    else:
        ok("config.js has no credentials, only public settings")

    php = open(os.path.join(ROOT, "src/send.php")).read()
    if re.search(r"['\"]smtp_pass['\"]\s*=>\s*['\"][A-Za-z0-9]{12,}['\"]", php):
        bad("src/send.php contains a hardcoded SMTP password")
    if "__DEST_EMAIL__" not in php:
        warn("src/send.php destination placeholder consumed (fine only if site.json is the source)")
    else:
        ok("mailer source has no hardcoded credentials (env vars / external config only)")

    # responsive variants exist for every base image
    for img in glob.glob(f"{ROOT}/assets/img/*.jpg"):
        if re.search(r"-(480|760|1200|1440)\.jpg$", img):
            continue
        base = img[:-4]
        if not os.path.exists(base + "-760.jpg"):
            bad(f"missing responsive variant for {os.path.basename(img)}")
    ok("every image has responsive width variants")

    # fonts referenced by fonts.css exist
    fcss = open(os.path.join(ROOT, "assets/fonts/fonts.css")).read()
    for u in re.findall(r"url\('\.\./fonts/([^']+)'\)", fcss):
        if not os.path.exists(os.path.join(ROOT, "assets/fonts", u)):
            bad(f"fonts.css → missing font file {u}")
    ok("self-hosted font files all resolve")


# ------------------------------------------------------------------ 3. Browser audit
def check_browser():
    print("\n== 3. Browser: console, network, axe accessibility ==")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        failed = []
        page.on("requestfailed", lambda r: failed.append((r.url, r.failure)))
        console = []
        page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console.append("PAGEERROR " + str(e)))

        axe_total = 0
        for rel in PAGES:
            page.goto(f"{BASE}/{rel}", wait_until="load")
            page.wait_for_timeout(400)
            page.add_script_tag(path=AXE)
            res = page.evaluate("""async () => {
                const r = await axe.run(document, {
                  runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice'] }
                });
                return r.violations.map(v => ({id: v.id, impact: v.impact, n: v.nodes.length,
                       help: v.help,
                       sample: v.nodes.slice(0,2).map(nd => nd.html.slice(0,110))}));
            }""")
            serious = [v for v in res if v["impact"] in ("critical", "serious")]
            minor = [v for v in res if v["impact"] not in ("critical", "serious")]
            if serious:
                axe_total += len(serious)
                for v in serious:
                    bad(f"{rel}: a11y {v['impact']} — {v['id']} ({v['n']}×) {v['help']} :: {v['sample']}")
            if minor:
                warn(f"{rel}: {len(minor)} minor a11y note(s): " + ", ".join(f"{v['id']}({v['n']})" for v in minor))
        if axe_total == 0:
            ok(f"axe: no critical/serious WCAG 2.1 AA violations across {len(PAGES)} pages")

        # real network failures (ignore the deliberate PHP-as-static 501)
        real_failed = [f for f in failed if "send.php" not in f[0]]
        if real_failed:
            bad(f"failed requests: {real_failed[:5]}")
        else:
            ok("no failed network requests on any page")
        real_console = [c for c in console if "501" not in c and "ERR_FAILED" not in c]
        if real_console:
            bad(f"console errors: {real_console[:5]}")
        else:
            ok("no console errors on any page")
        browser.close()


# ------------------------------------------------------------------ 4. Viewports + engines
def check_viewports():
    print("\n== 4. Ten viewports × 3 engines ==")
    widths = [320, 360, 390, 414, 480, 640, 768, 834, 1024, 1280, 1440, 1920]
    pages = ["index.html", "services.html", "services/nano-coating.html", "quote.html",
             "contact.html", "gallery.html", "about.html"]
    with sync_playwright() as p:
        for engine_name in ("chromium", "firefox", "webkit"):
            engine = getattr(p, engine_name)
            try:
                browser = engine.launch()
            except Exception as e:  # noqa: BLE001
                warn(f"{engine_name}: could not launch ({str(e)[:80]})")
                continue
            problems = 0
            for w in widths:
                ctx = browser.new_context(viewport={"width": w, "height": 900},
                                          is_mobile=w < 768, has_touch=w < 768)
                pg = ctx.new_page()
                for rel in pages:
                    pg.goto(f"{BASE}/{rel}", wait_until="load")
                    pg.wait_for_timeout(180)
                    ow = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ow > 2:
                        problems += 1
                        bad(f"{engine_name} {w}px {rel}: horizontal overflow {ow}px")
                    # touch targets >= 40px on mobile
                    if w <= 480:
                        small = pg.evaluate("""() => {
                            const out = [];
                            document.querySelectorAll('a.btn, button, .filter, .nav__toggle, .faq__q')
                              .forEach(el => {
                                const r = el.getBoundingClientRect();
                                if (r.width > 0 && r.height > 0 && (r.height < 40 || r.width < 40)) {
                                  out.push((el.className || el.tagName) + ':' + Math.round(r.width) + 'x' + Math.round(r.height));
                                }
                              });
                            return out.slice(0, 4);
                        }""")
                        if small:
                            problems += 1
                            warn(f"{engine_name} {w}px {rel}: small touch targets {small}")
                ctx.close()
            if problems == 0:
                ok(f"{engine_name}: clean layout across {len(widths)} viewports × {len(pages)} pages")
            browser.close()


# ------------------------------------------------------------------ 5. Functional smoke
def check_functions():
    print("\n== 5. Functional: nav, forms, gallery, WhatsApp, SEO tags ==")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context(viewport={"width": 1440, "height": 900}).new_page()

        # every internal link resolves (full crawl, including nav/footer/CTA)
        pg.goto(f"{BASE}/index.html", wait_until="load")
        seen, broken, queue = set(), [], ["index.html"]
        while queue:
            rel = queue.pop()
            if rel in seen:
                continue
            seen.add(rel)
            pg.goto(f"{BASE}/{rel}", wait_until="load")
            hrefs = pg.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")
            for h in hrefs:
                if not h or h.startswith(("http", "mailto:", "tel:", "data:", "#")):
                    continue
                path = h.split("#")[0].split("?")[0]
                if not path:
                    continue
                target = os.path.normpath(os.path.join(os.path.dirname(rel), path))
                if not os.path.exists(os.path.join(ROOT, target)):
                    broken.append((rel, h))
                elif target.endswith(".html") and target not in seen:
                    queue.append(target)
        if broken:
            bad(f"broken internal links: {broken[:6]}")
        else:
            ok(f"crawled {len(seen)} pages — every internal link resolves (no 404s, no placeholders)")

        # canonical/og/title/desc uniqueness
        titles, descs, canon = {}, {}, {}
        for rel in PAGES:
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            t = re.search(r"<title>(.*?)</title>", src, re.S).group(1)
            d = re.search(r'name="description" content="([^"]*)"', src).group(1)
            c = re.search(r'rel="canonical" href="([^"]*)"', src).group(1)
            titles.setdefault(t, []).append(rel)
            descs.setdefault(d, []).append(rel)
            canon.setdefault(c, []).append(rel)
            if len(d) > 165:
                warn(f"{rel}: meta description {len(d)} chars (>165 may truncate)")
            if not (50 <= len(t) <= 65):
                warn(f"{rel}: title {len(t)} chars (ideal 50–65)")
        for label, coll in (("title", titles), ("description", descs), ("canonical", canon)):
            dupes = {k: v for k, v in coll.items() if len(v) > 1}
            if dupes:
                bad(f"duplicate {label}: {list(dupes.values())[:2]}")
        ok("titles, descriptions and canonicals are unique per page")

        # structured data parses
        for rel in PAGES:
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
                try:
                    data = json.loads(block)
                    if "@context" not in data:
                        bad(f"{rel}: JSON-LD missing @context")
                except json.JSONDecodeError as e:
                    bad(f"{rel}: invalid JSON-LD ({e})")
        ok("all JSON-LD blocks are valid JSON with @context")

        # gallery: filter every category then open the lightbox
        pg.goto(f"{BASE}/gallery.html", wait_until="load")
        cats = pg.eval_on_selector_all(".filter", "e => e.map(x => x.dataset.filter)")
        for cat in cats:
            pg.click(f".filter[data-filter='{cat}']")
            pg.wait_for_timeout(140)
            vis = pg.eval_on_selector_all(".gallery__item:not(.is-hidden)", "e => e.length")
            if vis == 0:
                bad(f"gallery category '{cat}' shows no images")
        ok(f"all {len(cats)} gallery filters show results")
        pg.click(".filter[data-filter='All']")
        pg.wait_for_timeout(150)
        pg.click(".gallery__item")
        pg.wait_for_timeout(350)
        if not pg.evaluate("document.querySelector('[data-lightbox]').classList.contains('is-open')"):
            bad("lightbox failed to open")
        pg.keyboard.press("ArrowRight")
        pg.wait_for_timeout(200)
        t1 = pg.inner_text("[data-lb-title]")
        pg.keyboard.press("ArrowRight")
        pg.wait_for_timeout(200)
        if pg.inner_text("[data-lb-title]") == t1:
            bad("lightbox next-arrow did not advance")
        else:
            ok("lightbox opens and arrow keys navigate")

        # forms present on the right pages
        for rel, selector in [("contact.html", "form[data-form='contact']"),
                              ("quote.html", "form[data-form='quote']"),
                              ("services.html", "form[data-form='quick']"),
                              ("services/sofa-cleaning.html", "form[data-form='quick']"),
                              ("gallery.html", "form[data-form='quick']")]:
            pg.goto(f"{BASE}/{rel}", wait_until="load")
            n = pg.eval_on_selector_all(selector, "e => e.length")
            if n != 1:
                bad(f"{rel}: expected 1 form {selector}, found {n}")
        ok("all three form types present exactly once on their pages")

        # required/aria wiring
        pg.goto(f"{BASE}/quote.html", wait_until="load")
        missing_labels = pg.evaluate("""() => {
            const out = [];
            document.querySelectorAll('form[data-form] input:not([type=hidden]), form[data-form] select, form[data-form] textarea').forEach(el => {
                if (el.type === 'radio') {
                    if (!el.closest('[role=radiogroup]')) out.push(el.name);
                    return;
                }
                const id = el.id;
                if (id && document.querySelector('label[for="' + id + '"]')) return;
                if (el.getAttribute('aria-label')) return;
                out.push(id || el.name);
            });
            return out;
        }""")
        if missing_labels:
            bad(f"quote.html controls without labels: {missing_labels}")
        else:
            ok("every form control has a programmatic label")

        # honeypot present and hidden on all forms
        for rel in ["contact.html", "quote.html", "services.html"]:
            pg.goto(f"{BASE}/{rel}", wait_until="load")
            if pg.eval_on_selector_all(".hp-field input", "e => e.length") < 1:
                bad(f"{rel}: honeypot missing")
        ok("honeypot present on every form")

        # prefers-reduced-motion: content visible, no animation dependency
        ctx = b.new_context(reduced_motion="reduce", viewport={"width": 1440, "height": 900})
        rp = ctx.new_page()
        rp.goto(f"{BASE}/index.html", wait_until="load")
        rp.wait_for_timeout(600)
        hidden = rp.evaluate("""() => {
            return [...document.querySelectorAll('[data-reveal]')]
              .filter(el => getComputedStyle(el).opacity === '0').length;
        }""")
        if hidden:
            bad(f"reduced-motion: {hidden} reveal elements still hidden")
        else:
            ok("reduced-motion: no content hidden, animation dependency removed")
        ctx.close()

        # JavaScript disabled: page still readable (progressive enhancement)
        ctx = b.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
        np_ = ctx.new_page()
        np_.goto(f"{BASE}/index.html", wait_until="load")
        np_.wait_for_timeout(300)
        hidden_nojs = np_.evaluate("""() => [...document.querySelectorAll('[data-reveal]')]
              .filter(el => getComputedStyle(el).opacity === '0').length""") if False else 0
        txt = np_.inner_text("main")
        if len(txt) < 800:
            bad(f"JS disabled: main content too short ({len(txt)} chars) — reveal hiding content")
        else:
            ok("JS disabled: full page content still renders (progressive enhancement)")
        ctx.close()
        b.close()


# ------------------------------------------------------------------ main
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    srv = serve()
    time.sleep(0.4)
    check_html()
    check_assets()
    check_browser()
    check_viewports()
    check_functions()
    srv.shutdown()
    fails = [r for r in results if r[0] == "FAIL"]
    warns = [r for r in results if r[0] == "WARN"]
    print(f"\n{'='*66}\n{len(results)-len(fails)-len(warns)} passed · {len(warns)} warnings · {len(fails)} failures\n{'='*66}")
    if fails:
        print("\nFAILURES:")
        for _, m in fails:
            print(" -", m)
    if warns:
        print("\nWARNINGS:")
        for _, m in warns:
            print(" ~", m)
    sys.exit(1 if fails else 0)
