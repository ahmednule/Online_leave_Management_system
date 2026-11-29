# Security Issue Drafts

These drafts are based on `docs/SECURITY_ASSESSMENT.md`, B02-B04, and the exported reports. The issues were created in DEF order. GitHub issue/PR numbers share one repository-wide sequence, so the GitHub issue numbers do not have to equal the DEF identifiers. Existing DEF-011 remains the dead-code finding and must not be reused.

## DEF-012: Content Security Policy header is not set

Created as GitHub issue [#15](https://github.com/momnakhan24/Online_leave_Management_system/issues/15).

Labels: `bug`, `severity: major`, `priority: high`, `status: open`, `cat: security`

```markdown
**Risk:** PR8 - insecure configuration and dependencies
**Found by:** OWASP ZAP 2.17.0 passive scan in Safe Mode
**Evidence:** `evidence/reports/zap_passive_report.html`; B02; 5 affected response instances including `GET /accounts/login/`

**Expected:** HTML responses define and enforce a tested Content-Security-Policy that permits only the sources required by the application.

**Actual:** ZAP reports `Content Security Policy (CSP) Header Not Set` at Medium risk. No CSP setting or middleware configuration is present.

**Likely impact:** If script or markup injection occurs, the browser has no CSP allow-list to limit where active content can load from or send data. CSP is defence in depth and does not replace correct escaping.

**Recommended fix:** Inventory required sources, reduce inline/external dependencies, add a restrictive CSP in report-only mode, test both workflows, then enforce it. Add automated response-header checks.

**Triage:** Confirmed, open.
```

## DEF-013: Third-party resources are loaded without complete subresource integrity protection

Created as GitHub issue [#16](https://github.com/momnakhan24/Online_leave_Management_system/issues/16).

Labels: `bug`, `severity: major`, `priority: high`, `status: open`, `cat: security`

```markdown
**Risk:** PR8 - insecure configuration and dependencies
**Found by:** OWASP ZAP 2.17.0 passive scan in Safe Mode plus template source review
**Evidence:** `evidence/reports/zap_passive_report.html`; B02. ZAP reports 5 Medium-risk missing-SRI instances and one Low-risk cross-domain JavaScript observation. Examples include Bootstrap Icons and Chart.js references in `users/templates/`.

**Expected:** Executable/style resources are served locally or pinned to an exact version with a valid integrity hash and `crossorigin` where SRI applies.

**Actual:** Several CDN references have no integrity attribute; some references are not version-pinned (for example `https://cdn.jsdelivr.net/npm/chart.js`).

**Likely impact:** A compromised or unexpectedly changed third-party response can change code or styling delivered to application users. An unpinned URL can also change between otherwise identical builds.

**Recommended fix:** Prefer the already installed local npm assets. Otherwise pin exact versions and add verified SRI hashes and `crossorigin="anonymous"`. Add an automated template check for unpinned external assets.

**Triage:** Confirmed, open.
```

## DEF-014: Development/static responses disclose server details and lack consistent nosniff protection

Created as GitHub issue [#17](https://github.com/momnakhan24/Online_leave_Management_system/issues/17).

Labels: `bug`, `severity: minor`, `priority: medium`, `status: open`, `cat: security`

```markdown
**Risk:** PR8 - insecure configuration and dependencies
**Found by:** OWASP ZAP 2.17.0 passive scan in Safe Mode
**Evidence:** `evidence/reports/zap_passive_report.html`; B02. Five responses expose `Server: WSGIServer/0.2 CPython/3.14.6`; `/static/admin/css/base.css` lacks `X-Content-Type-Options: nosniff`.

**Expected:** The deployed server does not advertise unnecessary product/version details and every response, including static assets, has consistent anti-MIME-sniffing protection.

**Actual:** The local Django development server discloses its implementation/version. The tested static CSS response lacks the nosniff header even though application responses include it.

**Likely impact:** Version disclosure helps reconnaissance. Missing nosniff defence can let some browsers interpret a response differently from its declared content type.

**Recommended fix:** Never deploy `runserver`. Use a supported production application server and reverse proxy, suppress its version header, serve static files through the production static server, and apply `X-Content-Type-Options: nosniff` consistently. Verify the production-like environment with a passive rescan.

**Triage:** Confirmed for the assessed local build; production configuration must be verified.
```

## DEF-015: Production dependency pins contained known vulnerabilities

Created as GitHub issue [#18](https://github.com/momnakhan24/Online_leave_Management_system/issues/18).

The correction is prepared and verified in the working tree. Keep the issue open until the fixing commit is created and linked; then change it to `status: fixed` and close it.

Labels for creation: `bug`, `severity: major`, `priority: high`, `status: open`, `cat: security`

```markdown
**Risk:** PR8 - insecure configuration and dependencies
**Found by:** pip-audit 2.10.1
**Evidence:** `evidence/reports/pip_audit_before.txt` contains the untouched initial output: 144 advisory rows across Django 5.2.8, Pillow 12.0.0, and sqlparse 0.5.1. `evidence/reports/pip_audit.txt` and B04 contain the clean verification result.

**Expected:** Direct production dependencies have no known vulnerability reported by the selected audit source at assessment time.

**Actual before correction:** pip-audit returned a non-zero result with known advisories in three direct packages.

**Likely impact:** Applicability varies by advisory and reachable feature. Retaining vulnerable framework, image-processing, and parser packages unnecessarily exposes the application to published weaknesses.

**Correction:** Updated Django to 5.2.17, Pillow to 13.0.0, and sqlparse to 0.6.0. `pip check`, Django checks, migrations, and 204 passing tests succeeded; 29 intentional xfails remain. The verification audit reports `No known vulnerabilities found`.

**Preventive action:** Run `pip-audit -r requirements.txt` in CI and on a schedule, review alerts, and keep supported patch releases current.

**Triage:** Confirmed. A fix is verified in the working tree; keep open until the fixing commit is available to link, then apply `status: fixed` and close.
```

## Reviewed observations that are not separate defects

- `csrftoken` without HttpOnly: corroborated as Django's default. The session cookie is HttpOnly. Production still needs both cookies marked Secure over HTTPS; this belongs with deployment hardening/DEF-010 rather than a false claim of session-cookie exposure.
- User-controllable HTML attribute (Potential XSS): ZAP labels this Informational. Django template auto-escaping is enabled, and no exploit was attempted under the passive-only scope. Retain it as a review hotspot, not a confirmed XSS defect.
