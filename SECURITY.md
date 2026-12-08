# Security Policy & Audit Report

ProcessCompass is a multi-model software engineering decision-support application built on Python, Streamlit, and SQLite. This document records the security architecture, threat model, hardening controls implemented in this repository, platform boundaries, and responsible disclosure instructions.

## Threat Model & Workspace Isolation

ProcessCompass provides zero-friction visitor sessions without accounts or passwords using **capability-link private workspaces**:

- Each browser session without a valid `?ws=` query parameter is assigned a 192-bit URL-safe random token (`secrets.token_urlsafe(24)`, validated strictly against `^[A-Za-z0-9_-]{16,64}$`).
- **Private persistence**: Any project created or customized is tagged with the active workspace's `owner` ID. Read, update, and delete operations enforce `owner = ?` server-side inside `db/database.py`.
- **Shared read-only benchmarks (copy-on-edit)**: Preloaded sample projects live under `TEMPLATE_OWNER = "__template__"`. Customizing a benchmark forks a private copy into the visitor's workspace without mutating the shared template or other visitors' data. Template rows cannot be deleted through workspace actions.
- **Retention & quotas**: Workspaces idle for more than 30 days are automatically pruned (`cleanup_idle_workspaces`), leaving shared templates untouched. Each workspace is capped at 20 projects, 200 risks per project, 30 write operations per minute, and 10 report exports per minute.
- **Honest scope note**: Because `?ws=` is a bearer capability token in the URL, anyone with direct access to that URL (or server/browser history containing it) can view and edit that workspace until it expires.

## Security Audit Summary (20-Point Checklist)

| # | Control / Vulnerability Class | Status | Implementation & Verification Notes |
|---|---|---|---|
| 1 | SQL Injection | `FIXED` | Strict `?` parameter binding across `db/database.py`; dynamic `ORDER BY` restricted to `ALLOWED_ORDER_BY` allowlist; schema migration uses internal-only column checks (`# nosec B608`). |
| 2 | Cross-Site Scripting (XSS) | `FIXED` | `html.escape()` applied to custom HTML answer cards, KPI metrics, SVG gauges, ranking bars, wrapped tables, inline confirmations, and Plotly risk tooltips; XML/Paragraph escaping in `core/report.py`. |
| 3 | Cross-Site Request Forgery (CSRF/XSRF) | `FIXED` | `enableXsrfProtection = true` explicitly enabled in `.streamlit/config.toml`. |
| 4 | Cross-Origin Resource Sharing (CORS) | `FIXED` | `enableCORS = true` explicitly enforced in `.streamlit/config.toml`. |
| 5 | Broken Access Control / IDOR | `FIXED` | Server-side `owner = ?` ownership verification on read/update/delete; modifying another workspace's project ID raises `PermissionError`. |
| 6 | Shared Sample Data Tampering | `FIXED` | Benchmark templates use `owner = "__template__"` with copy-on-edit isolation and deletion locks. |
| 7 | Unsafe Database Migration | `FIXED` | `_migrate_projects_table()` idempotently upgrades legacy schemas while preserving child rows (`fp_configs`, `risks`, `business_cases`, `quality_scores`). |
| 8 | Input Validation & Numeric Bounds | `FIXED` | `validate_project_payload()` rejects `NaN`/`Inf`, out-of-range metrics, invalid enum categories, oversized fields, and control characters (`\x00-\x1f`). |
| 9 | Rate Limiting & Resource Exhaustion | `FIXED` | Thread-safe per-workspace token buckets (`30 writes/60s`, `10 exports/60s`) and quotas (`20 projects`, `200 risks`, 30-day TTL cleanup). |
| 10 | CSV Formula Injection | `FIXED` | `sanitize_csv_cell()` neutralizes cells beginning with `=`, `+`, `-`, `@`, `\t`, or `\r` with a leading `'` while preserving literal negative numbers and formatted negative currency values (`-50000`, `-₹50,000`); section headers avoid `-`/`=`. |
| 11 | Path Traversal in File Exports | `FIXED` | `slugify_filename()` restricts download filenames strictly to `[a-z0-9_-]{1,64}`. |
| 12 | Verbose Errors & Stack Trace Leaks | `FIXED` | `showErrorDetails = "none"` in `.streamlit/config.toml` paired with `_with_error_boundary()` in `app.py`. |
| 13 | Secrets & Credentials in Repo | `VERIFIED SAFE` | Git history and codebase scanned; zero API keys, tokens, or credentials committed; `.env`, `*.db`, and `.streamlit/secrets.toml` gitignored. |
| 14 | Arbitrary Static File Serving | `FIXED` | `enableStaticServing = false` configured in `.streamlit/config.toml`. |
| 15 | Usage Telemetry & Debug Toolbar | `FIXED` | `gatherUsageStats = false` and `toolbarMode = "minimal"` in `.streamlit/config.toml`. |
| 16 | Known Dependency CVEs (SCA) | `FIXED` | Pinned `streamlit==1.67.0` and `pillow==13.0.0` (eliminating 42 transitive Pillow CVEs); verified clean with `pip-audit -r requirements.txt`; weekly `.github/dependabot.yml`. |
| 17 | Static Security Scanning (SAST) | `VERIFIED SAFE` | `bandit -r core db security sample_data ui app.py -ll` reports 0 findings; gated in `.github/workflows/ci.yml`. |
| 18 | Code / Command / Pickle Injection | `VERIFIED SAFE` | Zero occurrences of `eval`, `exec`, `pickle`, unsafe `yaml.load`, or subprocess shell invocation across application modules. |
| 19 | Custom HTTP Security Headers | `NOT APPLICABLE` | Platform limitation on Streamlit Community Cloud (managed reverse proxy controls outer `CSP` / `HSTS` / `X-Frame-Options` headers; cannot be overridden via `config.toml`). |
| 20 | User Accounts, Password Hashing & MFA | `NOT APPLICABLE` | Intentionally keyless capability-workspace design in the current release; architecture roadmap documented below. |

## Platform Limitations & Future Authentication Roadmap

- **HTTP Security Headers (Streamlit Community Cloud)**: Applications hosted on managed Streamlit Community Cloud sit behind Streamlit's managed proxy, so HTTP response headers such as custom `Content-Security-Policy`, `Strict-Transport-Security`, or proxy `X-Frame-Options` cannot be set by application code or `.streamlit/config.toml`. Self-hosted production deployments should terminate TLS behind a reverse proxy (Nginx, Caddy, or Cloudflare) configured with strict HSTS, CSP, and frame restrictions.
- **Future Multi-User Authentication**: If named user accounts are added in a future release, the application must use **Argon2id** (or **bcrypt**) password hashing, **TOTP multi-factor authentication (MFA)**, HttpOnly/Secure/SameSite session cookies, and server-side RBAC/ownership checks layered on top of the existing `owner` schema rather than trusting client state or query strings.

## Reporting a Vulnerability

Please report suspected security issues confidentially using GitHub's private vulnerability reporting channel rather than opening a public issue:

- Report privately: https://github.com/yuvanharshaj/SEPM-PROJECT/security/advisories/new
