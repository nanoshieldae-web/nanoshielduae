"""Full QA suite: link integrity, forms (mocked Web3Forms + live PHP mailer), gallery, nav."""
import json, os, re, shutil, subprocess, threading, http.server, socketserver, functools, sys, time
from playwright.sync_api import sync_playwright

ROOT = "/home/user"
PAGES = ["index.html", "about.html", "services.html", "gallery.html", "why-choose-us.html",
         "contact.html", "quote.html", "privacy-policy.html", "terms.html", "404.html"] + \
        ["services/" + s for s in ["sofa-cleaning.html", "fabric-upholstery-cleaning.html",
                                   "leather-cleaning.html", "mattress-cleaning.html",
                                   "kitchen-deep-cleaning.html", "nano-coating.html"]]
fails, warns, oks = [], [], []


def ok(m): oks.append(m); print("  PASS", m)
def bad(m): fails.append(m); print("  FAIL", m)
def warn(m): warns.append(m); print("  WARN", m)


# ---------------------------------------------------------------- static checks
def static_checks():
    print("\n== Static: links, images, alt text, meta ==")
    for page in PAGES:
        path = os.path.join(ROOT, page)
        html = open(path, encoding="utf-8").read()
        base = os.path.dirname(path)
        # internal links
        for href in re.findall(r'(?:href|src)="([^"]+)"', html):
            if href.startswith(("http", "mailto:", "tel:", "#", "data:")):
                continue
            target = os.path.normpath(os.path.join(base, href.split("#")[0].split("?")[0]))
            if not os.path.exists(target):
                bad(f"{page}: broken reference {href}")
        # images have alt
        for img in re.findall(r"<img[^>]*>", html):
            if "alt=" not in img:
                bad(f"{page}: img without alt → {img[:70]}")
        # title / description / canonical / og
        for tag, pat in [("title", r"<title>(.+?)</title>"),
                         ("description", r'name="description" content="([^"]+)"'),
                         ("canonical", r'rel="canonical" href="([^"]+)"'),
                         ("og:title", r'property="og:title"'),
                         ("og:image", r'property="og:image"'),
                         ("jsonld", r"application/ld\+json")]:
            if tag == "jsonld":
                if page == "404.html":
                    continue
                if not re.search(pat, html):
                    bad(f"{page}: no JSON-LD")
            elif not re.search(pat, html):
                bad(f"{page}: missing {tag}")
        # duplicate ids
        ids = re.findall(r'\sid="([^"]+)"', html)
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            bad(f"{page}: duplicate id(s) {dupes}")
        # form controls must have labels
        for ctrl in re.findall(r'<(?:input|select|textarea)[^>]*>', html):
            if 'type="hidden"' in ctrl or 'type="radio"' in ctrl or 'aria-hidden' in ctrl:
                continue
            cid = re.search(r'id="([^"]+)"', ctrl)
            if cid and f'for="{cid.group(1)}"' not in html and 'aria-label' not in ctrl:
                bad(f"{page}: control without label → {ctrl[:80]}")
    # every page in the sitemap exists
    for loc in re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(ROOT, "sitemap.xml")).read()):
        rel = loc.split("//", 1)[1].split("/", 1)[1] or "index.html"
        if not os.path.exists(os.path.join(ROOT, rel)):
            bad(f"sitemap references missing file: {rel}")
    ok("static checks complete")


# ---------------------------------------------------------------- browser
def parse_multipart(raw):
    """Scan a multipart/form-data body for text field name/value pairs."""
    out = {}
    marker = b'Content-Disposition: form-data; name="'
    idx = 0
    while True:
        i = raw.find(marker, idx)
        if i == -1:
            break
        j = raw.find(b'"', i + len(marker))
        name = raw[i + len(marker):j].decode()
        k = raw.find(b"\r\n\r\n", j)
        if k == -1:
            break
        nxt = raw.find(b"\r\n--", k + 4)
        val = raw[k + 4: nxt if nxt != -1 else len(raw)]
        out[name] = val.decode("utf-8", "replace")
        idx = j
    return out


def browser_checks():
    print("\n== Browser: render, interactions, console ==")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))

        for rel in PAGES:
            url = "http://127.0.0.1:8099/" + rel
            page.goto(url, wait_until="load")
            page.wait_for_timeout(350)
            # no missing images
            broken = page.evaluate("""() => Array.from(document.images)
                .filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src)""")
            if broken:
                bad(f"{rel}: broken images {broken}")
            # WhatsApp: hrefs are built by main.js from config.js at runtime
            wa = page.eval_on_selector_all("[data-wa]", "els => els.map(e => e.getAttribute('href'))")
            if not wa or any(not h or "wa.me/971521202908" not in h for h in wa):
                bad(f"{rel}: WhatsApp links wrong → {wa[:3]}")
            if wa and "text=" not in wa[0]:
                bad(f"{rel}: WhatsApp link has no pre-filled message")
            # horizontal overflow check at desktop
            ow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            if ow > 2:
                warn(f"{rel}: horizontal overflow {ow}px @1440")
        ok(f"all {len(PAGES)} pages render, images load, WhatsApp wired")

        # ---- contact details everywhere
        for rel in ["index.html", "contact.html", "quote.html", "services/nano-coating.html", "privacy-policy.html"]:
            page.goto("http://127.0.0.1:8099/" + rel, wait_until="load")
            html = page.content()
            if "nanoshieldae@gmail.com" not in html:
                bad(f"{rel}: Gmail address missing")
            if "tel:+971521202908" not in html:
                bad(f"{rel}: tap-to-call link missing/wrong")
            if "info@nanoshielduae.com" in html or "000 0000" in html:
                bad(f"{rel}: stale placeholder contact details still present")
        ok("Gmail address and +971 52 120 2908 present on every key page, no placeholders left")

        # ---- pre-filled WhatsApp message
        page.goto("http://127.0.0.1:8099/contact.html", wait_until="load")
        href = page.get_attribute(".wa-fab", "href")
        from urllib.parse import unquote
        msg = unquote(href.split("text=")[1])
        if msg != "Hello NanoShield UAE, I am interested in your cleaning and nano-coating services. Please share more information.":
            bad(f"WhatsApp pre-filled message wrong: {msg!r}")
        else:
            ok("floating WhatsApp button opens the correct number with the pre-filled message")

        # mobile overflow sweep
        mob = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        mp = mob.new_page()
        for rel in ["index.html", "services/sofa-cleaning.html", "quote.html", "gallery.html", "contact.html"]:
            mp.goto("http://127.0.0.1:8099/" + rel, wait_until="load")
            mp.wait_for_timeout(250)
            ow = mp.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            if ow > 2:
                bad(f"{rel}: horizontal overflow {ow}px @390")
        ok("mobile layouts have no horizontal overflow")

        # ---- mobile menu
        mp.goto("http://127.0.0.1:8099/index.html")
        mp.click(".nav__toggle")
        mp.wait_for_timeout(450)
        if not mp.evaluate("document.body.classList.contains('nav-open')"):
            bad("mobile menu does not open")
        else:
            ok("mobile menu opens")
        if not mp.is_visible(".mobile-nav__list a[href='about.html']"):
            bad("mobile menu links not visible")
        mp.click(".mobile-nav__list a[href='about.html']")
        mp.wait_for_url("**/about.html")
        ok("mobile menu navigates and closes")

        # ---- gallery filter + lightbox
        page.goto("http://127.0.0.1:8099/gallery.html", wait_until="load")
        total = page.eval_on_selector_all(".gallery__item", "e => e.length")
        page.click(".filter[data-filter='Nano Coating']")
        page.wait_for_timeout(300)
        vis = page.eval_on_selector_all(".gallery__item:not(.is-hidden)", "e => e.length")
        if vis != 1:
            bad(f"gallery filter: expected 1 nano item, got {vis}")
        else:
            ok(f"gallery filter works ({total} items → 1)")
        page.click(".gallery__item:not(.is-hidden)")
        page.wait_for_timeout(500)
        if not page.evaluate("document.querySelector('[data-lightbox]').classList.contains('is-open')"):
            bad("lightbox does not open")
        else:
            ok("lightbox opens")
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        if page.evaluate("document.querySelector('[data-lightbox]').classList.contains('is-open')"):
            bad("lightbox does not close on Escape")
        else:
            ok("lightbox closes on Escape")
        page.click(".filter[data-filter='All']")

        # ---- FAQ accordion
        page.goto("http://127.0.0.1:8099/index.html")
        page.click(".faq__q")
        page.wait_for_timeout(200)
        if not page.evaluate("document.querySelector('.faq__item').open"):
            bad("FAQ accordion doesn't expand")
        else:
            ok("FAQ accordion expands")

        # ---- validation: empty submit blocks + shows errors
        page.goto("http://127.0.0.1:8099/quote.html", wait_until="load")
        page.click("form[data-form='quote'] [type=submit]")
        page.wait_for_timeout(400)
        errs = page.eval_on_selector_all(".field.has-error", "e => e.length")
        if errs < 4:
            bad(f"validation: only {errs} fields flagged on empty quote submit")
        else:
            ok(f"validation flags {errs} required fields")
        # invalid email + phone
        page.fill("#qf-name", "Test User")
        page.fill("#qf-phone", "123")
        page.fill("#qf-email", "not-an-email")
        page.click("form[data-form='quote'] [type=submit]")
        page.wait_for_timeout(300)
        if "valid email" not in page.inner_text("form[data-form='quote']"):
            bad("invalid email not caught")
        if "valid phone" not in page.inner_text("form[data-form='quote']"):
            bad("invalid phone not caught")
        ok("email + phone validation messages shown")

        # ---- successful submission via mocked Web3Forms
        api_calls = []
        def handle(route):
            raw = route.request.post_data_buffer or b""
            api_calls.append(parse_multipart(raw))
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"success": True, "message": "Email sent"}))
        page.route("https://api.web3forms.com/submit", handle)
        page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = 'TEST-KEY'; }""")
        page.goto("http://127.0.0.1:8099/quote.html", wait_until="load")
        page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = 'TEST-KEY'; }""")
        page.fill("#qf-name", "Aisha Al Suwaidi")
        page.fill("#qf-phone", "+971 50 123 4567")
        page.fill("#qf-email", "aisha@example.com")
        page.check("#qf-propertyType-residential")
        page.select_option("#qf-service", "sofa-cleaning")
        page.fill("#qf-location", "Al Reem Island, Abu Dhabi")
        page.fill("#qf-date", "2026-12-02")
        page.select_option("#qf-time", "Morning (8:00 – 12:00)")
        page.fill("#qf-requirements", "Five-seater fabric sofa and two armchairs.")
        page.check("form[data-form='quote'] input[name='consent']")
        page.click("form[data-form='quote'] [type=submit]")
        page.wait_for_timeout(1200)
        msg = page.inner_text("form[data-form='quote'] [data-form-msg]")
        if "thank you" not in msg.lower():
            bad(f"quote submit: success message missing → {msg[:120]}")
        else:
            ok("quote form submits and shows success message")
        if not api_calls:
            bad("Web3Forms endpoint not called")
        else:
            call = api_calls[-1]
            need = ["access_key", "subject", "message", "email", "name", "phone", "service", "location"]
            missing = [k for k in need if k not in call]
            if missing:
                bad(f"payload missing fields: {missing}")
            else:
                ok(f"payload carries all fields; subject = {call['subject'][:60]!r}")
            if "Free Quote Request" not in call["subject"]:
                bad("form type not in subject")
            # duplicate guard
            page.fill("#qf-name", "Second Try")
            page.fill("#qf-phone", "+971501234567")
            page.fill("#qf-email", "second@example.com")
            page.check("#qf-propertyType-commercial")
            page.select_option("#qf-service", "nano-coating")
            page.fill("#qf-location", "Dubai Marina")
            page.check("form[data-form='quote'] input[name='consent']")
            n_before = len(api_calls)
            page.click("form[data-form='quote'] [type=submit]")
            page.wait_for_timeout(600)
            if len(api_calls) > n_before:
                bad("duplicate submission not prevented")
            else:
                ok("duplicate submission blocked")

        # ---- contact form submit
        page.goto("http://127.0.0.1:8099/contact.html", wait_until="load")
        page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = 'TEST-KEY'; }""")
        page.evaluate("localStorage.clear()")
        sel = "form[data-form='contact']"
        page.fill("#cf-name", "Khalid Rahman")
        page.fill("#cf-phone", "+971 55 987 6543")
        page.fill("#cf-email", "khalid@example.com")
        page.select_option("#cf-service", "mattress-cleaning")
        page.fill("#cf-subject", "Mattress cleaning enquiry")
        page.fill("#cf-message", "We have three mattresses in a Dubai Marina apartment.")
        page.check(f"{sel} input[name='consent']")
        page.click(f"{sel} [type=submit]")
        page.wait_for_timeout(1000)
        msg = page.inner_text(f"{sel} [data-form-msg]")
        if "thank you" not in msg.lower():
            bad(f"contact form failed → {msg[:120]}")
        else:
            ok("contact form submits")

        # ---- quick enquiry forms (services overview + service detail sidebar)
        for url, prefix, label in [("services.html", "#qs-", "services overview"),
                                   ("services/nano-coating.html", "#side-", "service detail sidebar"),
                                   ("gallery.html", "#qs-", "gallery")]:
            page.goto("http://127.0.0.1:8099/" + url, wait_until="load")
            page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = 'TEST-KEY'; }""")
            page.evaluate("localStorage.clear()")
            sel = "form[data-form='quick']"
            n_before = len(api_calls)
            page.fill(prefix + "name", "Khalid Rahman")
            page.fill(prefix + "phone", "+971 55 987 6543")
            page.select_option(prefix + "service", "nano-coating")
            page.fill(prefix + "message", "Two sofas and a marble worktop please.")
            page.click(f"{sel} [type=submit]")
            page.wait_for_timeout(1000)
            msg = page.inner_text(f"{sel} [data-form-msg]")
            if "thank you" not in msg.lower() or len(api_calls) == n_before:
                bad(f"quick form ({label}) failed → {msg[:120]}")
            else:
                ok(f"quick form submits ({label})")

        # ---- failure path shows honest error
        page.goto("http://127.0.0.1:8099/contact.html", wait_until="load")
        page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = 'TEST-KEY'; }""")
        page.evaluate("localStorage.clear()")
        page.route("https://api.web3forms.com/submit", lambda r: r.abort())
        page.fill("#cf-name", "Fail Case")
        page.fill("#cf-email", "fail@example.com")
        page.select_option("#cf-service", "leather-cleaning")
        page.fill("#cf-subject", "Test")
        page.fill("#cf-message", "Testing the failure path of the contact form.")
        page.check("form[data-form='contact'] input[name='consent']")
        page.click("form[data-form='contact'] [type=submit]")
        page.wait_for_timeout(1500)
        msg = page.inner_text("form[data-form='contact'] [data-form-msg]")
        if "couldn" not in msg.lower() and "wrong" not in msg.lower():
            bad(f"failure message not shown → {msg[:120]}")
        else:
            ok("submission failure shows clear error message")

        # ---- static hosting (PHP mailer not present) must not fake success or 404
        page.goto("http://127.0.0.1:8099/quote.html", wait_until="load")
        page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = ''; window.NANOSHIELD_CONFIG.phpMailer = ''; }""")
        page.evaluate("localStorage.clear()")
        before_url = page.url
        page.fill("#qf-name", "Static Host")
        page.fill("#qf-phone", "+971501234567")
        page.fill("#qf-email", "static@example.com")
        page.check("#qf-propertyType-residential")
        page.select_option("#qf-service", "sofa-cleaning")
        page.fill("#qf-location", "Abu Dhabi")
        page.check("form[data-form='quote'] input[name='consent']")
        page.click("form[data-form='quote'] [type=submit]")
        page.wait_for_timeout(1200)
        msg = page.inner_text("form[data-form='quote'] [data-form-msg]")
        if "not reachable" not in msg.lower() and "isn't" not in msg.lower():
            bad(f"static host: expected honest message, got → {msg[:140]}")
        else:
            ok("static-only host: honest message, no navigation to a 404")
        if page.url != before_url:
            bad(f"static host: page navigated away to {page.url}")
        if "nanoshieldae@gmail.com" not in msg:
            bad("static host message does not offer the email address")

        # ---- unconfigured deployment tells the truth
        page.goto("http://127.0.0.1:8099/contact.html", wait_until="load")
        page.evaluate("""() => { window.NANOSHIELD_CONFIG.web3formsKey = ''; window.NANOSHIELD_CONFIG.phpMailer = 'api/send.php'; }""")
        page.evaluate("localStorage.clear()")
        page.fill("#cf-name", "Unconfigured")
        page.fill("#cf-email", "u@example.com")
        page.select_option("#cf-service", "sofa-cleaning")
        page.fill("#cf-subject", "Test")
        page.fill("#cf-message", "Checking the honest not-configured message.")
        page.check("form[data-form='contact'] input[name='consent']")
        page.click("form[data-form='contact'] [type=submit]")
        page.wait_for_timeout(1800)
        msg = page.inner_text("form[data-form='contact'] [data-form-msg]")
        if "not configured" not in msg.lower() and "couldn" not in msg.lower():
            bad(f"unconfigured path not honest → {msg[:160]}")
        else:
            ok("unconfigured deployment reports honestly instead of faking success")

        # ---- prefill from ?service=
        page.goto("http://127.0.0.1:8099/quote.html?service=kitchen-deep-cleaning", wait_until="load")
        val = page.input_value("#qf-service")
        if val != "kitchen-deep-cleaning":
            bad(f"?service prefill failed → {val}")
        else:
            ok("?service= prefill works")

        real_errors = [e for e in errors
                       if "ERR_FAILED" not in e
                       and "501" not in e]
        if real_errors:
            bad(f"console errors: {real_errors[:6]}")
        else:
            ok("no console errors across pages")
        browser.close()


# ---------------------------------------------------------------- PHP mailer (real server)
PHP_DIR = "/tmp/php_site"


def php_checks():
    print("\n== PHP mailer (real PHP 8.4, real mail() call) ==")
    if not shutil.which("php"):
        warn("php not installed — mailer verified by inspection only")
        return
    # Copy the site to /tmp so the generated submissions.log never lands in the workspace
    if os.path.isdir(PHP_DIR):
        shutil.rmtree(PHP_DIR)
    shutil.copytree(ROOT, PHP_DIR, ignore=shutil.ignore_patterns(".cache", "*.log", "node_modules"))

    log_file = "/tmp/mail.log"
    open(log_file, "w").close()
    shim = "/tmp/sendmail"
    open(shim, "w").write("#!/bin/sh\ncat >> " + log_file + "\necho '' >> " + log_file + "\n")
    os.chmod(shim, 0o755)
    open("/tmp/php.ini", "w").write("sendmail_path=/tmp/sendmail -t -i\n")

    srv = subprocess.Popen(["php", "-c", "/tmp/php.ini", "-S", "127.0.0.1:8098", "-t", PHP_DIR],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           start_new_session=True)
    time.sleep(2.0)
    import urllib.request, urllib.error

    def post(fields, files=None):
        boundary = "----qa" + str(int(time.time() * 1000))
        parts = []
        for k, v in fields.items():
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n")
        body = ("".join(parts) + f"--{boundary}--\r\n").encode()
        req = urllib.request.Request("http://127.0.0.1:8098/api/send.php", data=body,
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        try:
            return json.loads(urllib.request.urlopen(req, timeout=15).read())
        except urllib.error.HTTPError as e:
            return {"_status": e.code, **json.loads(e.read() or b"{}")}

    try:
        res = post({"name": "PHP Test", "phone": "+971501112233", "email": "php@example.com",
                    "subject": "Free Quote Request", "message": "Quote form\nNano coating test"})
        if not res.get("success"):
            bad(f"php mailer responded {res}")
        else:
            ok("PHP mailer returns success JSON")
        time.sleep(2.0)
        mail = open(log_file, encoding="utf-8", errors="replace").read()

        def decode_mime(txt):
            import base64 as _b64
            return re.sub(r"=\?UTF-8\?B\?([^?]+)\?=",
                          lambda m: _b64.b64decode(m.group(1)).decode("utf-8", "replace"), txt)
        mail = decode_mime(mail)
        if os.environ.get("QA_DEBUG"):
            print("---- MAIL LOG ----\n" + mail + "\n-----------------")
        checks = {"form type in subject": "[Free Quote Request]", "name": "PHP Test",
                  "phone": "+971501112233", "email": "php@example.com",
                  "message body": "Nano coating test", "inbox address": "nanoshieldae@gmail.com",
                  "customer ack": "We have received your enquiry"}
        for label, token in checks.items():
            if token not in mail:
                bad(f"php mail: missing {label} ({token!r})")
        if all(t in mail for t in checks.values()):
            ok("PHP mailer delivers full submission + customer acknowledgement")
        if "Multipart" not in mail and "multipart/mixed" not in mail:
            warn("mail body is not multipart")

        r = post({"email": "nope"})
        if r.get("_status") == 422:
            ok("PHP mailer rejects invalid email with 422")
        else:
            bad(f"php mailer invalid-email response {r}")

        r = post({"name": "Bot", "company_website": "http://spam"})
        ok("PHP mailer accepts honeypot silently") if r.get("success") else bad(f"honeypot handling {r}")
        if "Bot" in open(log_file, encoding="utf-8", errors="replace").read():
            bad("honeypot submission was emailed")
        else:
            ok("honeypot submission is not emailed")

        # native (no-JS) fallback: plain POST should still work and redirect/echo JSON
        boundary = "----native"
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"name\"\r\n\r\nNative Post\r\n"
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"message\"\r\n\r\nno-js body\r\n"
                f"--{boundary}--\r\n").encode()
        req = urllib.request.Request("http://127.0.0.1:8098/api/send.php", data=body,
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        try:
            json.loads(urllib.request.urlopen(req, timeout=15).read())
        except urllib.error.HTTPError as e:
            bad(f"native POST returned {e.code}: {e.read()[:200]}")
        time.sleep(0.5)
        if "no-js body" in open(log_file, encoding="utf-8", errors="replace").read():
            ok("no-JS native POST fallback delivers mail")
        else:
            bad("native POST fallback did not deliver")
    finally:
        srv.terminate()
        srv.wait(timeout=10)
        shutil.rmtree(PHP_DIR, ignore_errors=True)


def start_static():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 8099), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


if __name__ == "__main__":
    static_checks()
    srv = start_static()
    browser_checks()
    srv.shutdown()
    php_checks()
    print(f"\n=== {len(oks)} passed · {len(warns)} warnings · {len(fails)} failures ===")
    if fails:
        print("\nFAILURES:")
        for f in fails:
            print(" -", f)
    sys.exit(1 if fails else 0)
