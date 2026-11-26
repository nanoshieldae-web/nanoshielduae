<?php
/**
 * NanoShield UAE — mail credentials (TEMPLATE)
 * ---------------------------------------------------------------------------
 * HOW TO USE
 *   1. Copy this file to:  mail-config.php
 *   2. Fill in the real values below.
 *   3. Place the copy ONE LEVEL ABOVE the public web root (recommended), e.g.
 *
 *         /home/youruser/mail-config.php        ← not web-accessible
 *         /home/youruser/public_html/api/send.php
 *
 *      api/send.php looks for ../mail-config.php first, then api/mail-config.php.
 *      If you cannot place it outside the web root, use api/mail-config.php and
 *      make sure your host does not serve .php files from there as source.
 *   4. NEVER commit the real file to git. Keep only this template in the repo.
 *
 * ALTERNATIVE (often better on managed hosts): set environment variables
 * with the same names in your hosting panel — they take priority over this
 * file and never touch the codebase.
 * ---------------------------------------------------------------------------
 */

return [
    // Where enquiries are delivered.
    'to' => 'nanoshieldae@gmail.com',

    // Gmail SMTP (authenticated + TLS). Both values must be set to enable SMTP;
    // leave them empty to fall back to PHP mail().
    'smtp_user' => 'nanoshieldae@gmail.com',
    'smtp_pass' => 'PASTE_16_CHAR_APP_PASSWORD_HERE',

    // Gmail defaults — only change if you use Google Workspace on another host.
    'smtp_host'   => 'smtp.gmail.com',
    'smtp_port'   => 465,
    'smtp_secure' => 'ssl',        // 'ssl' (465) | 'tls' (587, STARTTLS)

    // Shown as the sender name in the inbox.
    'from_name' => 'NanoShield UAE Website',

    // Sender address. Leave empty to use smtp_user (recommended for Gmail,
    // which rejects From: addresses it does not own).
    'from_email' => '',

    // Local JSON-lines backup of every enquiry. Set to 'off' to disable.
    'log' => __DIR__ . '/api/submissions.log',
];
