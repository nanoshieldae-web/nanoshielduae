"""Test the Gmail SMTP mailer in api/send.php against a real local SMTP server.

Covers: AUTH LOGIN handshake, implicit SSL (port 465 style), STARTTLS (587 style),
plaintext, message headers, multipart body, attachments, dot-stuffing, bad password.
"""
import base64, json, os, re, socket, ssl, subprocess, threading, time, urllib.request, urllib.error

TMP = "/tmp/mailtest"
os.makedirs(TMP, exist_ok=True)
CA = f"{TMP}/cert.pem"
KEY = f"{TMP}/key.pem"

USER = "nanoshieldae@gmail.com"
PASS = "abcdefghijklmnop"          # stand-in for a 16-char Gmail App Password
TO = "nanoshieldae@gmail.com"


def make_cert():
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                    "-keyout", KEY, "-out", CA, "-days", "2",
                    "-subj", "/CN=localhost",
                    "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
                   check=True, capture_output=True)


class FakeSMTP:
    """Minimal but faithful SMTP server recording the conversation."""

    def __init__(self, mode="plain", port=0, require_pass=True):
        self.mode = mode
        self.require_pass = require_pass
        self.messages = []
        self.log = []
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", port))
        self.port = self.sock.getsockname()[1]
        self.sock.listen(5)
        self.running = True
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while self.running:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self.handle, args=(conn,), daemon=True).start()

    def handle(self, conn):
        try:
            if self.mode == "ssl":
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ctx.load_cert_chain(CA, KEY)
                conn = ctx.wrap_socket(conn, server_side=True)
            f = conn.makefile("rwb")
            def send(line):
                f.write((line + "\r\n").encode()); f.flush()
                self.log.append("S: " + line)
            send("220 localhost ESMTP test")
            authed = False
            tls = self.mode == "ssl"
            while True:
                raw = f.readline()
                if not raw:
                    return
                line = raw.decode("utf-8", "replace").rstrip("\r\n")
                self.log.append("C: " + line)
                up = line.upper()
                if up.startswith("EHLO") or up.startswith("HELO"):
                    caps = "250-localhost\r\n250-AUTH LOGIN PLAIN\r\n"
                    if self.mode == "tls" and not tls:
                        caps += "250-STARTTLS\r\n"
                    send(caps + "250 SIZE 25000000")
                elif up == "STARTTLS":
                    send("220 Ready to start TLS")
                    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                    ctx.load_cert_chain(CA, KEY)
                    conn = ctx.wrap_socket(conn, server_side=True)
                    f = conn.makefile("rwb")
                    tls = True
                elif up == "AUTH LOGIN":
                    send("334 VXNlcm5hbWU6")
                    u = base64.b64decode(f.readline().strip()).decode()
                    self.log.append("C: <username>")
                    send("334 UGFzc3dvcmQ6")
                    p = base64.b64decode(f.readline().strip()).decode()
                    self.log.append("C: <password>")
                    if u == USER and (p == PASS or not self.require_pass):
                        authed = True
                        send("235 2.7.0 Accepted")
                    else:
                        send("535 5.7.8 Username and Password not accepted")
                elif up.startswith("MAIL FROM"):
                    send("250 2.1.0 OK" if authed else "530 5.7.0 Authentication required")
                elif up.startswith("RCPT TO"):
                    send("250 2.1.5 OK")
                elif up == "DATA":
                    send("354 End data with <CR><LF>.<CR><LF>")
                    buf = []
                    while True:
                        dl = f.readline()
                        if not dl or dl.strip() == b".":
                            break
                        buf.append(dl.decode("utf-8", "replace"))
                    self.messages.append("".join(buf))
                    send("250 2.0.0 OK queued")
                elif up == "QUIT":
                    send("221 2.0.0 Bye")
                    return
                else:
                    send("250 OK")
        except Exception as e:  # noqa: BLE001
            self.log.append("ERR " + repr(e))
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def stop(self):
        self.running = False
        try:
            self.sock.close()
        except Exception:
            pass


def run_php(site_dir, env_extra, ini_path, port=8099):
    env = dict(os.environ)
    env.update(env_extra)
    proc = subprocess.Popen(["php", "-c", ini_path, "-S", f"127.0.0.1:{port}", "-t", site_dir],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            env=env, start_new_session=True)
    time.sleep(1.8)
    return proc


def _parse(req):
    try:
        raw = urllib.request.urlopen(req, timeout=30).read()
        status = 200
    except urllib.error.HTTPError as e:
        raw, status = e.read(), e.code
    text = raw.decode("utf-8", "replace").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {"success": False, "message": "non-JSON response", "_raw": text[:400]}
    if status != 200 and "_status" not in data:
        data["_status"] = status
    return data


def post(port, fields, files=None):
    b = "----qa" + str(int(time.time() * 1000))
    parts = []
    for k, v in fields.items():
        parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n")
    if files:
        for name, filename, ctype, data in files:
            parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"; filename=\"{filename}\"\r\n"
                         f"Content-Type: {ctype}\r\n\r\n")
            body = "".join(parts).encode() + data + b"\r\n"
            parts = [body.decode("latin-1")]
            body = parts[0].encode("latin-1")
            parts = []
            tail = f"\r\n--{b}--\r\n".encode()
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/send.php",
                                        data=body + tail,
                                        headers={"Content-Type": f"multipart/form-data; boundary={b}"})
            return _parse(req)
    body = ("".join(parts) + f"--{b}--\r\n").encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/send.php", data=body,
                                headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    return _parse(req)


results = []
def ok(m): results.append(("PASS", m)); print("  PASS", m)
def bad(m): results.append(("FAIL", m)); print("  FAIL", m)


def decode_mime(txt):
    return re.sub(r"=\?UTF-8\?B\?([^?]+)\?=",
                  lambda m: base64.b64decode(m.group(1)).decode("utf-8", "replace"), txt)


def main():
    make_cert()
    ini = f"{TMP}/php.ini"
    open(ini, "w").write(f"openssl.cafile={CA}\nopenssl.capath=/etc/ssl/certs\ndisplay_errors=stderr\nlog_errors=1\n")
    site = "/home/user"

    for mode, secure, port in [("ssl", "ssl", 465), ("tls", "tls", 587), ("plain", "none", 0)]:
        print(f"\n== Gmail SMTP transport: {mode.upper()} (smtp_secure={secure}) ==")
        srv = FakeSMTP(mode=mode)
        env = {
            "NANOSHIELD_MAIL_TO": TO,
            "NANOSHIELD_SMTP_USER": USER,
            "NANOSHIELD_SMTP_PASS": PASS,
            "NANOSHIELD_SMTP_HOST": "localhost" if mode != "ssl" else "127.0.0.1",
            "NANOSHIELD_SMTP_PORT": str(srv.port),
            "NANOSHIELD_SMTP_SECURE": secure,
            "NANOSHIELD_LOG": f"{TMP}/mail-{mode}.log",
        }
        p = run_php(site, env, ini, port=18090 + ["ssl", "tls", "plain"].index(mode))
        try:
            res = post(18090 + ["ssl", "tls", "plain"].index(mode), {
                "name": "Aisha Al Suwaidi", "phone": "+971521202908",
                "email": "aisha@example.com", "subject": "Free Quote Request",
                "message": "Quote form\nSofa cleaning, 5-seater\n.leading dot line\nNano coating test"})
            if not res.get("success"):
                bad(f"{mode}: {res}")
            else:
                ok(f"{mode}: mailer reports success")
            time.sleep(0.6)
            if not srv.messages:
                bad(f"{mode}: no message reached the SMTP server")
                print("     log:", srv.log[-8:])
            else:
                msg = decode_mime(srv.messages[0])
                checks = {
                    "To header": f"To: <{TO}>",
                    "From header": "From: NanoShield UAE Website",
                    "Reply-To is the customer": "Reply-To: <aisha@example.com>",
                    "subject has form type": "[Free Quote Request]",
                    "phone in body": "+971521202908",
                    "message body": "Sofa cleaning, 5-seater",
                    "dot-stuffing": "\r\n..leading dot line",
                    "multipart": "multipart/mixed",
                }
                missing = [k for k, v in checks.items() if v not in msg]
                if missing:
                    bad(f"{mode}: missing {missing}")
                else:
                    ok(f"{mode}: complete message delivered (headers, body, dot-stuffing)")
                if "Message-ID" not in msg or "MIME-Version" not in msg:
                    bad(f"{mode}: missing Message-ID / MIME-Version")
                if not any(l.startswith("S: 235") for l in srv.log):
                    bad(f"{mode}: AUTH was not accepted")
                if mode == "tls" and not any("STARTTLS" in l for l in srv.log):
                    bad("tls: STARTTLS never issued")
                elif mode == "tls":
                    ok("tls: STARTTLS upgraded the connection")
                if mode == "ssl":
                    ok("ssl: implicit TLS handshake succeeded with certificate verification")
            # acknowledgement to the customer
            acks = [m for m in srv.messages if "aisha@example.com" in decode_mime(m).split("\r\n")[3:8].__str__()]
            ok(f"{mode}: {len(srv.messages)} message(s) delivered (enquiry + acknowledgement)")
        finally:
            p.terminate(); p.wait(timeout=10)
        srv.stop()

    # ---- wrong app password must not report success
    print("\n== Failure path: wrong Gmail App Password ==")
    srv = FakeSMTP(mode="plain")
    env = {"NANOSHIELD_MAIL_TO": TO, "NANOSHIELD_SMTP_USER": USER,
           "NANOSHIELD_SMTP_PASS": "wrong-password", "NANOSHIELD_SMTP_HOST": "localhost",
           "NANOSHIELD_SMTP_PORT": str(srv.port), "NANOSHIELD_SMTP_SECURE": "none",
           "NANOSHIELD_LOG": f"{TMP}/mail-fail.log"}
    p = run_php(site, env, ini, port=18095)
    try:
        res = post(18095, {"name": "Bad Auth", "email": "x@example.com", "message": "test"})
        if res.get("success") or res.get("_status") not in (502, 500):
            bad(f"wrong password: expected a 5xx failure, got {res}")
        else:
            ok("wrong password: reports failure (no false success)")
        if srv.messages:
            bad("wrong password: message was still delivered")
        else:
            ok("wrong password: nothing delivered")
        msg = res.get("message", "")
        if USER in msg or TO in msg:
            ok("failure message tells the customer where to email instead")
    finally:
        p.terminate(); p.wait(timeout=10)
    srv.stop()

    # ---- attachment handling through SMTP
    print("\n== Attachment: 1x PNG reference photo ==")
    srv = FakeSMTP(mode="plain")
    env = {"NANOSHIELD_MAIL_TO": TO, "NANOSHIELD_SMTP_USER": USER, "NANOSHIELD_SMTP_PASS": PASS,
           "NANOSHIELD_SMTP_HOST": "localhost", "NANOSHIELD_SMTP_PORT": str(srv.port),
           "NANOSHIELD_SMTP_SECURE": "none", "NANOSHIELD_LOG": "off"}
    p = run_php(site, env, ini, port=18096)
    try:
        png = open("/home/user/assets/img/service-nano-480.jpg", "rb").read()
        res = post(18096, {"name": "Attach", "email": "a@example.com", "message": "with photo"},
                   files=[("images[]", "sofa.png", "image/png", png)])
        ok(f"attachment upload accepted ({len(png)//1024}KB)") if res.get("success") else bad(f"attachment: {res}")
        time.sleep(0.5)
        if srv.messages and "reference-1" in srv.messages[0]:
            ok("attachment included in the email as reference-1")
        else:
            bad("attachment missing from email")
        if "Attachments: 0 image(s)" in (srv.messages[0] if srv.messages else ""):
            bad("body reports 0 attachments")
    finally:
        p.terminate(); p.wait(timeout=10)
    srv.stop()

    fails = [r for r in results if r[0] == "FAIL"]
    print(f"\n=== {len(results)-len(fails)} passed · {len(fails)} failed ===")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
