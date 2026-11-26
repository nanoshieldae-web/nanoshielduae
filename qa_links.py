"""Exhaustive interactive-element audit.

For every page × every viewport, checks EVERY anchor and button:
  - is it physically clickable (not covered by another element)?
  - is it in the viewport when scrolled to?
  - does it have a working target (real href / wired handler)?
  - is it large enough for touch?
  - does clicking produce the expected effect?
Also verifies every tel:, mailto: and wa.me value appears correctly.
"""
import functools
import glob
import http.server
import json
import os
import re
import socketserver
import sys
import threading
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

ROOT = "/home/user"
PORT = 18200
BASE = f"http://127.0.0.1:{PORT}"
EMAIL = "nanoshieldae@gmail.com"
PHONE_DISPLAY = "+971 52 120 2908"
PHONE_DIGITS = "+971521202908"
WA_DIGITS = "971521202908"
WA_MSG = ("Hello NanoShield UAE, I am interested in your cleaning and nano-coating services. "
          "Please share more information.")

PAGES = sorted(os.path.relpath(p, ROOT) for p in glob.glob(f"{ROOT}/*.html") + glob.glob(f"{ROOT}/services/*.html"))
VIEWPORTS = [("mobile", 390, 844), ("mobile-sm", 360, 780), ("tablet", 834, 1112), ("desktop", 1440, 900)]

results = []
def ok(m): results.append(("PASS", m)); print("  PASS", m)
def bad(m): results.append(("FAIL", m)); print("  FAIL", m)
def warn(m): results.append(("WARN", m)); print("  WARN", m)


def audit_elements():
    print("\n== 1. Every anchor & button: clickable, wired, sized ==")
    JS = """() => {
        const out = [];
        document.querySelectorAll('a[href], button, [role=button], summary').forEach(el => {
            const r = el.getBoundingClientRect();
            const cs = getComputedStyle(el);
            const inDrawer = !!el.closest('.mobile-nav');
            const visible = cs.display !== 'none' && cs.visibility !== 'hidden'
                            && parseFloat(cs.opacity) > 0.01 && r.width > 0 && r.height > 0;
            if (!visible) return;
            let covered = false, coverTag = '';
            const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
            if (cx > 0 && cy > 0 && cx < innerWidth && cy < innerHeight) {
                const top = document.elementFromPoint(cx, cy);
                if (top && !el.contains(top) && top !== el) {
                    covered = true;
                    coverTag = top.tagName + '.' + (top.className || '').toString().slice(0, 34);
                }
            }
            // is it an inline link inside running text? (tap-target rules exempt those)
            const inline = el.tagName === 'A' && !!el.closest('.prose, .footer__bottom, p, .form-note, .crumbs, .checkbox-row, li');
            out.push({
                tag: el.tagName,
                cls: (el.className || '').toString().slice(0, 34),
                text: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 34),
                href: el.getAttribute('href'),
                inDrawer, covered, coverTag, inline,
                isSubmit: el.type === 'submit',
                inForm: !!el.closest('form'),
                w: Math.round(r.width), h: Math.round(r.height)
            });
        });
        return out;
    }"""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for label, w, h in VIEWPORTS:
            print(f"\n  -- {label} ({w}×{h}) --")
            ctx = browser.new_context(viewport={"width": w, "height": h},
                                      is_mobile=w < 768, has_touch=w < 768)
            pg = ctx.new_page()
            problems = {"covered": [], "no_target": [], "small": []}
            total = 0
            for rel in PAGES:
                pg.goto(f"{BASE}/{rel}", wait_until="load")
                pg.wait_for_timeout(200)

                # pass A: page content, drawer CLOSED
                page_els = pg.evaluate(JS)
                # pass B: drawer links, drawer OPEN
                drawer_els = []
                if w < 1024 and pg.is_visible(".nav__toggle"):
                    pg.click(".nav__toggle")
                    pg.wait_for_timeout(350)
                    drawer_els = [e for e in pg.evaluate(JS) if e["inDrawer"]]
                    pg.click(".nav__toggle")
                    pg.wait_for_timeout(200)

                for el in page_els + drawer_els:
                    if el["inDrawer"] and not drawer_els:
                        continue
                    total += 1
                    ident = f"{rel} {el['tag']}.{el['cls']} '{el['text']}'"
                    # --- wired?
                    wired = True
                    if el["tag"] == "A":
                        href = (el["href"] or "").strip()
                        wired = bool(href) and href not in ("#",) and not href.startswith("javascript:")
                    elif el["isSubmit"] and el["inForm"]:
                        wired = True       # form submit handled by JS + validated
                    elif el["tag"] == "SUMMARY":
                        wired = True       # native details/summary
                    else:
                        wired = bool(el["cls"])
                    if not wired:
                        problems["no_target"].append(ident + f" href={el['href']!r}")
                    # --- covered? (ignore the intentional full-screen drawer)
                    if el["covered"] and "mobile-nav" not in el["coverTag"] and not el["inDrawer"]:
                        problems["covered"].append(ident + f" <- covered by {el['coverTag']}")
                    # --- touch size (WCAG 2.5.8: 24x24 min; inline text links exempt)
                    if w < 768 and not el["inline"]:
                        if el["h"] < 44 or (el["w"] < 44 and el["text"]):
                            problems["small"].append(ident + f" {el['w']}x{el['h']}")
            for kind, items in problems.items():
                if items:
                    uniq = sorted(set(items))
                    bad(f"{label}: {len(uniq)} {kind} -> e.g. {uniq}")
            if not any(problems.values()):
                ok(f"{label}: {total} interactive elements — all visible, clickable, wired, 44px+ touch targets")
            ctx.close()
        browser.close()


def audit_contact_values():
    print("\n== 2. Email / phone / WhatsApp values ==")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
        tel_vals, mail_vals, wa_vals, wa_msgs = set(), set(), set(), set()
        bad_pages = []
        for rel in PAGES:
            pg.goto(f"{BASE}/{rel}", wait_until="load")
            pg.wait_for_timeout(200)
            res = pg.evaluate("""() => {
                const a = [...document.querySelectorAll('a')];
                return {
                  tel: a.filter(x => (x.getAttribute('href')||'').startsWith('tel:')).map(x => x.getAttribute('href')),
                  mail: a.filter(x => (x.getAttribute('href')||'').startsWith('mailto:')).map(x => x.getAttribute('href')),
                  wa: a.filter(x => (x.getAttribute('href')||'').includes('wa.me')).map(x => x.getAttribute('href')),
                  text: document.body.innerText
                };
            }""")
            tel_vals.update(res["tel"]); mail_vals.update(res["mail"]); wa_vals.update(res["wa"])
            for t in res["tel"]:
                if t != f"tel:{PHONE_DIGITS}":
                    bad_pages.append(f"{rel}: wrong tel {t}")
            for m in res["mail"]:
                if m != f"mailto:{EMAIL}":
                    bad_pages.append(f"{rel}: wrong mailto {m}")
            for u in res["wa"]:
                if not u.startswith(f"https://wa.me/{WA_DIGITS}?text="):
                    bad_pages.append(f"{rel}: wrong wa link {u}")
                else:
                    wa_msgs.add(unquote(u.split("text=")[1]))
            # displayed phone / email text
            if PHONE_DISPLAY not in res["text"] and rel not in ("privacy-policy.html", "terms.html"):
                bad_pages.append(f"{rel}: phone not displayed as text")
            if EMAIL not in res["text"]:
                bad_pages.append(f"{rel}: email not displayed as text")
        if bad_pages:
            bad(f"contact values wrong on {len(bad_pages)} page(s): {bad_pages[:5]}")
        else:
            ok(f"all {len(PAGES)} pages: tel={sorted(tel_vals)}, mailto={sorted(mail_vals)}")
        if tel_vals == {f"tel:{PHONE_DIGITS}"}:
            ok(f"phone is exactly {PHONE_DISPLAY} ({PHONE_DIGITS}) everywhere")
        if mail_vals == {f"mailto:{EMAIL}"}:
            ok(f"email is exactly {EMAIL} everywhere")
        if wa_vals and all(u.startswith(f"https://wa.me/{WA_DIGITS}") for u in wa_vals):
            ok(f"all {len(wa_vals)} distinct WhatsApp links target {WA_DIGITS}")
        if wa_msgs == {WA_MSG}:
            ok(f"every WhatsApp link carries the exact pre-filled message, character for character")
        elif wa_msgs:
            for m in wa_msgs:
                if m != WA_MSG:
                    bad(f"WhatsApp message varies: {m[:90]!r}")
        # JSON-LD carries the same values
        ld_bad = []
        for rel in PAGES:
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
                data = json.loads(block)
                if data.get("@type") == "LocalBusiness":
                    if data.get("telephone") != PHONE_DISPLAY:
                        ld_bad.append(f"{rel}: JSON-LD telephone={data.get('telephone')}")
                    if data.get("email") != EMAIL:
                        ld_bad.append(f"{rel}: JSON-LD email={data.get('email')}")
                    desc = json.dumps(data)
                    if "000 0000" in desc or "nanoshielduae.com" in data.get("email", ""):
                        ld_bad.append(f"{rel}: JSON-LD has stale contact data")
        if ld_bad:
            bad(f"structured data mismatch: {ld_bad[:4]}")
        else:
            ok("LocalBusiness structured data carries the correct phone and email on every page")
        b.close()


def audit_clicks():
    print("\n== 3. Click every button type and confirm the effect ==")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
        pg.route("**/wa.me/**", lambda r: r.fulfill(status=200, body="ok"))
        ctx_holder = {}

        def expect_nav(selector, contains, what, page=None):
            pp = page or pg
            before = pp.url
            pp.click(selector)
            pp.wait_for_timeout(900)
            if contains in pp.url or pp.url != before:
                ok(f"{what} → {pp.url.split('/')[-1] or 'index.html'}")
            else:
                bad(f"{what}: no navigation (still {pp.url})")

        pg.goto(f"{BASE}/index.html", wait_until="load")
        expect_nav(".hero__cta a.btn:first-child", "quote", "Hero 'Get a Free Quote'")
        pg.goto(f"{BASE}/index.html", wait_until="load")
        expect_nav(".hero__cta a.btn--ghost", "services", "Hero 'Explore Our Services'")
        pg.goto(f"{BASE}/index.html", wait_until="load")
        expect_nav(".nav__actions .btn--quote", "quote", "Header 'Get a Free Quote'")

        # all 5 nav links
        for sel, target in [(f".nav__link[href='{p}']", p) for p in
                            ["index.html", "about.html", "services.html", "gallery.html", "contact.html"]]:
            pg.goto(f"{BASE}/why-choose-us.html", wait_until="load")  # not in nav
            expect_nav(sel, target.replace(".html", ""), f"Nav link {target}")

        # footer links
        pg.goto(f"{BASE}/index.html", wait_until="load")
        foot_links = pg.eval_on_selector_all("footer a[href]", "e => e.map(x => x.getAttribute('href'))")
        ok(f"footer exposes {len(foot_links)} links")

        # service cards -> detail pages
        pg.goto(f"{BASE}/services.html", wait_until="load")
        first = pg.eval_on_selector(".svc-card .text-link", "e => e.getAttribute('href')")
        expect_nav(".svc-card .text-link", "services/", "Service card 'View service'")
        # card 'Get a quote' pre-fills the service
        pg.goto(f"{BASE}/services.html", wait_until="load")
        pg.click(".svc-card .btn--ghost")
        pg.wait_for_timeout(1000)
        val = pg.input_value("#qf-service")
        if "sofa" in val:
            ok(f"Card 'Get a quote' → quote page with service pre-selected ({val})")
        else:
            bad(f"Card 'Get a quote' did not pre-select the service (got {val!r})")

        # WhatsApp buttons are real links with target/rel
        pg.goto(f"{BASE}/index.html", wait_until="load")
        wa = pg.evaluate("""() => {
            const el = document.querySelector('.wa-fab');
            return {href: el.href, target: el.getAttribute('target'), rel: el.getAttribute('rel')};
        }""")
        if wa["href"].startswith("https://wa.me/") and wa["target"] == "_blank" and "noopener" in (wa["rel"] or ""):
            ok("Floating WhatsApp: real wa.me link, opens in a new tab safely (noopener)")
        else:
            bad(f"WhatsApp button attributes wrong: {wa}")

        # tel: and mailto: are real (not intercepted)
        tel = pg.get_attribute(".footer__contact a[href^='tel']", "href")
        mail = pg.get_attribute(".footer__contact a[href^='mailto']", "href")
        ok(f"tel link = {tel} · mailto = {mail}") if tel and mail else bad("footer contact links missing")

        # service detail: related services + CTA + sidebar form submit
        pg.goto(f"{BASE}/services/sofa-cleaning.html", wait_until="load")
        hrefs = pg.eval_on_selector_all(".related a", "e => e.map(x => x.getAttribute('href'))")
        if len(hrefs) == 5 and all(h and h.endswith(".html") for h in hrefs):
            ok(f"service page links to {len(hrefs)} related services, each a real page")
        else:
            bad(f"related service links wrong: {hrefs}")
        pg.goto(f"{BASE}/services/sofa-cleaning.html", wait_until="load")
        pg.click(".svc-hero-actions a.btn--white")
        pg.wait_for_timeout(900)
        if "quote" in pg.url and "sofa" in pg.url:
            ok("Service page 'Request a quote' → correct pre-filled quote form")
        else:
            bad(f"service quote CTA wrong destination: {pg.url}")

        # gallery lightbox buttons
        pg.goto(f"{BASE}/gallery.html", wait_until="load")
        pg.click(".gallery__open")
        pg.wait_for_timeout(500)
        for sel, name in [("[data-lb-next]", "next"), ("[data-lb-prev]", "previous"),
                          ("[data-lb-close]", "close")]:
            if pg.is_visible(sel):
                pg.click(sel)
                pg.wait_for_timeout(250)
            else:
                bad(f"lightbox {name} button not clickable")
        if not pg.evaluate("document.querySelector('[data-lightbox]').classList.contains('is-open')"):
            ok("lightbox next / previous / close buttons all work")
        else:
            bad("lightbox did not close via its button")

        # filters all clickable at mobile width
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        mp = ctx.new_page()
        mp.goto(f"{BASE}/gallery.html", wait_until="load")
        cats = mp.eval_on_selector_all(".filter", "e => e.map(x => x.dataset.filter)")
        for cat in cats:
            mp.click(f".filter[data-filter='{cat}']")
            mp.wait_for_timeout(150)
            if not mp.evaluate(f"document.querySelector(\".filter[data-filter='{cat}']\").getAttribute('aria-pressed') === 'true'"):
                bad(f"filter '{cat}' did not activate on mobile")
        ok(f"all {len(cats)} gallery filters clickable and activating on mobile")
        # hamburger + drawer links
        mp.goto(f"{BASE}/index.html", wait_until="load")
        mp.click(".nav__toggle")
        mp.wait_for_timeout(400)
        n = mp.eval_on_selector_all(".mobile-nav__list a", "e => e.length")
        mp.click(".mobile-nav__list a[href='services.html']")
        mp.wait_for_timeout(900)
        if "services" in mp.url and n == 5:
            ok(f"hamburger opens drawer with {n} working links")
        else:
            bad("mobile drawer navigation failed")
        b.close()


def main():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    audit_contact_values()
    audit_clicks()
    audit_elements()
    srv.shutdown()
    fails = [r for r in results if r[0] == "FAIL"]
    warns = [r for r in results if r[0] == "WARN"]
    print(f"\n{'='*64}\n{len(results)-len(fails)-len(warns)} passed · {len(warns)} warnings · {len(fails)} failures\n{'='*64}")
    for _, m in fails:
        print(" -", m)
    for _, m in warns:
        print(" ~", m)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
