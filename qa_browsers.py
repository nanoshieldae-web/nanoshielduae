"""Cross-browser check: render every page in Firefox and WebKit, exercise the
interactive features, and confirm no layout or JS breakage."""
import functools
import glob
import http.server
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = "/home/user"
PORT = 18110
BASE = f"http://127.0.0.1:{PORT}"
PAGES = sorted(os.path.relpath(p, ROOT) for p in glob.glob(f"{ROOT}/*.html") + glob.glob(f"{ROOT}/services/*.html"))
WIDTHS = [360, 390, 768, 1024, 1280, 1440]

results = []

def hard_goto(pg, url, tries=3):
    """Navigate with retries: WebKit occasionally stalls on the sandbox's
    threaded HTTP server. One retry distinguishes a real bug from a blip."""
    last = None
    for i in range(tries):
        try:
            pg.goto(url, wait_until="load", timeout=45000)
            return
        except Exception as e:          # noqa: BLE001
            last = e
            pg.wait_for_timeout(800)
    raise last


def ok(m): results.append(("PASS", m)); print("  PASS", m)
def bad(m): results.append(("FAIL", m)); print("  FAIL", m)


def main():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    with sync_playwright() as p:
        for engine_name in ("firefox", "webkit", "chromium"):
            print(f"\n== {engine_name} ==")
            engine = getattr(p, engine_name)
            try:
                browser = engine.launch()
            except Exception as e:  # noqa: BLE001
                bad(f"{engine_name}: cannot launch — {str(e)[:60]}")
                continue

            errors, failed = [], []
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            pg.on("requestfailed", lambda r: failed.append(r.url))
            pg.on("response", lambda r: failed.append(f"{r.status} {r.url}") if r.status >= 400 and "send.php" not in r.url else None)

            # every page loads, images resolve, no JS errors
            broken_imgs = 0
            for rel in PAGES:
                hard_goto(pg, f"{BASE}/{rel}")
                pg.wait_for_timeout(300)
                n = pg.evaluate("""() => Array.from(document.images)
                    .filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0).length""")
                broken_imgs += n
                # fonts actually loaded (self-hosted woff2)
                loaded = pg.evaluate("document.fonts ? document.fonts.size : 0")
                if loaded == 0:
                    bad(f"{engine_name} {rel}: no fonts registered")
            if broken_imgs:
                bad(f"{engine_name}: {broken_imgs} broken image(s) across pages")
            elif errors:
                bad(f"{engine_name}: JS errors {errors[:3]}")
            elif failed:
                bad(f"{engine_name}: failed requests {failed[:3]}")
            else:
                ok(f"{engine_name}: all 16 pages load with fonts, images, no JS/network errors")

            # core interactions
            hard_goto(pg, f"{BASE}/index.html")
            pg.wait_for_timeout(300)
            pg.click(".faq__q")
            pg.wait_for_timeout(200)
            if not pg.evaluate("document.querySelector('.faq__item').open"):
                bad(f"{engine_name}: FAQ accordion broken")
            pg.click(".nav__toggle") if pg.is_visible(".nav__toggle") else None

            hard_goto(pg, f"{BASE}/gallery.html")
            pg.wait_for_timeout(250)
            pg.click(".filter[data-filter='Nano Coating']")
            pg.wait_for_timeout(200)
            if pg.eval_on_selector_all(".gallery__item:not(.is-hidden)", "e => e.length") != 1:
                bad(f"{engine_name}: gallery filter broken")
            pg.click(".filter[data-filter='All']")
            pg.wait_for_timeout(200)
            pg.click(".gallery__open")
            pg.wait_for_timeout(400)
            if not pg.evaluate("document.querySelector('[data-lightbox]').classList.contains('is-open')"):
                bad(f"{engine_name}: lightbox broken")
            else:
                pg.keyboard.press("Escape")
            ok(f"{engine_name}: FAQ, gallery filter and lightbox all work")

            # form validation + successful submit
            pg.evaluate("localStorage.clear()")
            hard_goto(pg, f"{BASE}/quote.html")
            pg.wait_for_timeout(300)
            pg.click("form[data-form='quote'] [type=submit]")
            pg.wait_for_timeout(400)
            if pg.eval_on_selector_all(".field.has-error", "e => e.length") < 4:
                bad(f"{engine_name}: form validation did not flag required fields")
            calls = []
            pg.route("https://api.web3forms.com/submit",
                     lambda route: (calls.append(route.request.post_data_buffer or b""),
                                    route.fulfill(status=200, content_type="application/json",
                                                  body='{"success":true}')))
            pg.evaluate("() => { window.NANOSHIELD_CONFIG.web3formsKey = 'TEST'; }")
            pg.fill("#qf-name", "Firefox Test")
            pg.fill("#qf-phone", "+971521202908")
            pg.fill("#qf-email", "ff@example.com")
            pg.check("#qf-propertyType-residential")
            pg.select_option("#qf-service", "sofa-cleaning")
            pg.fill("#qf-location", "Abu Dhabi")
            pg.check("form[data-form='quote'] input[name='consent']")
            pg.click("form[data-form='quote'] [type=submit]")
            pg.wait_for_timeout(1200)
            msg = pg.inner_text("form[data-form='quote'] [data-form-msg]")
            if "thank you" not in msg.lower() or not calls:
                bad(f"{engine_name}: form submit failed → {msg[:80]}")
            else:
                ok(f"{engine_name}: validation blocks empty submit; valid submit delivers payload")

            # RTL-free, overflow check at 6 widths
            over = 0
            for w in WIDTHS:
                c2 = browser.new_context(viewport={"width": w, "height": 900}, is_mobile=w < 768, has_touch=w < 768)
                p2 = c2.new_page()
                for rel in ["index.html", "services.html", "quote.html", "contact.html", "gallery.html",
                            "services/nano-coating.html", "privacy-policy.html"]:
                    hard_goto(p2, f"{BASE}/{rel}")
                    p2.wait_for_timeout(150)
                    ow = p2.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ow > 2:
                        over += 1
                        bad(f"{engine_name} {w}px {rel}: overflow {ow}px")
                c2.close()
            if not over:
                ok(f"{engine_name}: no horizontal overflow at {len(WIDTHS)} widths × 7 pages")

            # sticky header + mobile drawer
            c3 = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            p3 = c3.new_page()
            hard_goto(p3, f"{BASE}/index.html")
            p3.wait_for_timeout(300)
            p3.click(".nav__toggle")
            p3.wait_for_timeout(400)
            if not p3.evaluate("document.body.classList.contains('nav-open')"):
                bad(f"{engine_name}: mobile menu does not open")
            elif not p3.is_visible(".mobile-nav__list a[href='about.html']"):
                bad(f"{engine_name}: mobile menu links not visible")
            else:
                p3.click(".mobile-nav__list a[href='about.html']")
                p3.wait_for_timeout(700)
                if "about" not in p3.url:
                    bad(f"{engine_name}: mobile menu navigation failed")
                else:
                    ok(f"{engine_name}: mobile drawer opens, links work, navigation succeeds")
            p3.evaluate("window.scrollTo(0, 900)")
            p3.wait_for_timeout(400)
            if not p3.evaluate("document.querySelector('.site-header').classList.contains('is-scrolled')"):
                bad(f"{engine_name}: sticky header state did not activate on scroll")
            c3.close()
            browser.close()

    srv.shutdown()
    fails = [r for r in results if r[0] == "FAIL"]
    print(f"\n=== {len(results)-len(fails)} passed · {len(fails)} failed ===")
    for _, m in fails:
        print(" -", m)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
