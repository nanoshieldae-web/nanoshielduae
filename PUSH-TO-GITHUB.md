# How to push this project to your GitHub repo

Repo: `https://github.com/nanoshieldae-web/nanoshielduae.git`
Status: **the repo is created and empty. It just needs your credentials.**

I prepared everything — 93 files are committed locally on branch `main`, with the
remote already configured and a `.gitignore` that keeps your SMTP password out of git.
The only thing I cannot do is authenticate as you.

Pick **one** of the three options below.

---

## Option 1 — Upload the ZIP (easiest, no tools, no Git knowledge)

1. Download `nanoshielduae-github.zip` from this workspace (4.6 MB).
2. Unzip it on your computer.
3. Open <https://github.com/nanoshieldae-web/nanoshielduae>
4. Click **"uploading an existing file"** (or **Add file → Upload files**).
5. Drag the **contents** of the unzipped folder into the browser window
   (select everything inside the folder — not the folder itself — so that
   `index.html` sits at the top level, not inside a subfolder).
6. Commit message: `NanoShield UAE — complete website`
7. Click **Commit changes**.

> Tip: if dragging 93 files at once is awkward, drag the top-level items in
> batches: all the `.html` files + `sitemap.xml` + `robots.txt` + `README.md`
> first, then the `assets`, `api`, `src`, `services` folders.

---

## Option 2 — GitHub Desktop (best if you'll keep editing)

1. Install GitHub Desktop and sign in.
2. **File → Clone repository → URL** and paste:
   `https://github.com/nanoshieldae-web/nanoshielduae.git`
3. Unzip `nanoshielduae-github.zip` into the cloned folder (merge/replace).
4. Type a summary, click **Commit to main**, then **Push origin**.

---

## Option 3 — Command line with a token (fastest if you're comfortable)

Create a **fine-grained personal access token** with *Contents: Read and write*
permission for this repo:

GitHub → Settings → Developer settings → Personal access tokens →
Fine-grained tokens → Generate new token → select the `nanoshielduae` repo →
Permissions → Repository permissions → **Contents: Read and write** → Generate.

Then, in the unzipped folder:

```bash
git init
git add .
git -c user.name="NanoShield UAE" -c user.email="nanoshieldae@gmail.com" commit -m "NanoShield UAE — complete website"
git branch -M main
git remote add origin https://github.com/nanoshieldae-web/nanoshielduae.git
git push -u origin main
```

When asked for a password, paste the **token**, not your GitHub password.

---

## What's in the repo

| Path | What it is |
|---|---|
| `index.html`, `about.html`, `services.html`, `gallery.html`, `why-choose-us.html`, `contact.html`, `quote.html`, `privacy-policy.html`, `terms.html`, `404.html` | The 10 main pages |
| `services/*.html` | 6 service detail pages |
| `assets/css/style.css` | All styling (41 sections) |
| `assets/js/main.js`, `assets/js/config.js` | Interactivity + form config |
| `assets/img/`, `assets/fonts/` | 39 optimised images, self-hosted fonts |
| `api/send.php` | Gmail SMTP mailer (live on your host) |
| `src/send.php` | Mailer source that `build.py` compiles into `api/send.php` |
| `build.py`, `site_data.py`, `site.json` | Site generator + content/config source of truth |
| `qa_test.py`, `qa_mail.py`, `qa_browsers.py`, `qa_audit.py`, `qa_links.py` | The 5 test suites (115 checks) |
| `sitemap.xml`, `robots.txt`, `.htaccess` | SEO + server config |
| `README.md` | Full handover documentation |

## Important — secrets are deliberately excluded

`mail-config.php` is **not** in the repo and is listed in `.gitignore`.
Your Gmail App Password must never be committed. On the live host, copy
`mail-config.example.php` → `mail-config.php`, place it **outside** the web root,
and paste the App Password there (or use the `NANOSHIELD_SMTP_PASS` environment
variable). The same applies to any hosting credentials.

## Publishing the site from GitHub

If your host supports it, connect the repo as a deployment source. Otherwise,
download the repo as a ZIP on your host and extract it into `public_html`.

Note: `api/send.php` needs PHP 8+ and outbound access to `smtp.gmail.com:465`.
GitHub Pages does **not** run PHP — forms would fall back to the honest
"not configured" message there. Use cPanel/shared hosting for the real site.
