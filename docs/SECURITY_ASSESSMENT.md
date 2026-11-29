# Defensive Security Assessment

Scope: the local Django application at the registered baseline and the two selected leave workflows, using only synthetic accounts and records. The assessment uses passive inspection, source review, and normal browser actions. It does not use a spider, active scan, exploitation, or production data.

Risks: PR5 (unauthorised access), PR6 (state changes on GET), and PR8 (insecure configuration and dependencies) in `docs/RISK_REGISTER.md`.

## Routes and data in scope

| Workflow | Route | Method currently implemented | Data read | Data created or changed |
|---|---|---:|---|---|
| Shared authentication | `/accounts/login/` | GET, POST | `User`, session and CSRF state | Authenticated session |
| W1 apply | `/apply/` | GET, POST | `LeaveType`, the employee's active applications | `LeaveApplication` created as `Pending` |
| W1 view | `/leave/{id}/` | GET | One `LeaveApplication` and its owner | None |
| W1 cancel | `/leave/{id}/cancel/` | GET | One `LeaveApplication`, owner and status | Status changed from `Pending` to `Cancelled` |
| W1 balance | `/balance/` | GET | Employee's `LeaveBalance` and recent applications | A default balance may be created if missing |
| W2 list | `/leaves/admin/` | GET | All `LeaveApplication` records and related users/types | None |
| W2 approve | `/leaves/admin/{id}/approve/` | GET | Application, owner, type and balance | Status/approval fields, `LeaveBalance`, `Notification` |
| W2 reject | `/leaves/admin/{id}/reject/` | POST | Application, owner and status | Status/rejection fields and `Notification` |

`LeaveApplication.status` is shared: W1 creates it as `Pending`, while W2 reads and changes it. `LeaveBalance` is displayed in W1 and changed by W2 approval.

## Expected access matrix

Legend: Allow = expected successful access; Login = redirect to login; Deny = conceal the resource with HTTP 404. "Own" means the authenticated employee owns the application.

| Action | Anonymous | Employee | Admin |
|---|---|---|---|
| Sign in | Allow | Allow (already signed in redirects) | Allow (already signed in redirects) |
| Apply for leave | Login | Allow | Authenticated, but outside the employee workflow |
| View own application | Login | Allow | Allow |
| View another employee's application | Login | Deny | Allow |
| View own balance | Login | Allow | Authenticated, but displays the admin account's balance |
| Cancel own pending application | Login | Allow | Deny unless the admin owns it |
| Cancel another employee's application | Login | Deny | Deny |
| List all applications | Login | Deny | Allow |
| Approve an application | Login | Deny | Allow for `Pending` only |
| Reject an application | Login | Deny | Allow for `Pending` only |

The matrix records current intended role behaviour. Separate defect DEF-005 covers the unsafe use of GET for approve and cancel; an authenticated admin/owner being authorised does not make a state-changing GET safe.

## Automated access decisions

Implementation: `tests/team/e2e/security_access.spec.js`. The suite starts a clean local database and uses `emp1`, `emp2`, and `admin1` synthetic accounts.

| ID | Role | Action | Expected | Observed | Evidence |
|---|---|---|---|---|---|
| SEC-ACCESS-01 | Anonymous | Open `/balance/` | Redirect to login with `next=/balance/` | Redirected as expected | Automated test SEC-ACCESS-01; B01 |
| SEC-ACCESS-02 | Employee | Open `/leaves/admin/` | HTTP 404 | HTTP 404 | Automated test SEC-ACCESS-02; B01 |
| SEC-ACCESS-03 | Admin | Open `/leaves/admin/` | HTTP 200 and admin list visible | HTTP 200; heading visible | Automated test SEC-ACCESS-03; B01 |
| SEC-ACCESS-04 | Employee | Open another employee's `/leave/{id}/` | HTTP 404 | HTTP 404 | Automated test SEC-ACCESS-04; B01 |
| SEC-ACCESS-05 | Admin | Open an employee's `/leave/{id}/` | HTTP 200 and matching ID visible | HTTP 200; matching ID visible | Automated test SEC-ACCESS-05; B01 |
| SEC-ACCESS-06 | Employee | Open `/leaves/admin/{id}/approve/` | HTTP 404; status and balance unchanged | HTTP 404; `Pending`, balance 20 | Automated test SEC-ACCESS-06; B01 |

The observed column is valid only for the tested build and is reproduced by running:

```powershell
.\scripts\run_security_access.ps1
```

## ZAP passive scan

Tool and mode: ZAP Desktop 2.17.0 in Safe Mode, proxying the Playwright UC1 apply, UC3 approve, and UC4 reject tests through `127.0.0.1:8080`. No spider, AJAX spider, or active scan was run. The 15 workflow tests passed. Evidence: `evidence/reports/zap_passive_report.html` and B02.

ZAP reported no High-risk category, 2 Medium, 4 Low, and 1 Informational category. Counts below are affected-message instances in the exported report, not seven additional distinct defects.

| Passive observation | ZAP risk | Instances | Evidence / affected component | Likely impact | Recommended correction | Risk link |
|---|---:|---:|---|---|---|---|
| Content Security Policy header not set | Medium | 5 | HTML responses including `GET /accounts/login/` | A CSP is absent as a defence-in-depth limit on injected script and content sources | Define and test a restrictive `Content-Security-Policy`; reduce inline and untrusted sources first | PR8 |
| Subresource Integrity attribute missing | Medium | 5 | External stylesheet/script references on pages including login | If a permitted CDN resource is compromised, the browser has no integrity hash with which to reject modified content | Add valid `integrity` and `crossorigin` attributes, or serve pinned assets locally | PR8 |
| Cookie without HttpOnly | Low | 5 | `csrftoken` on `GET /accounts/login/`; B02 shows parameter `csrftoken` | JavaScript can read this cookie. This is more serious for session cookies; Django's CSRF cookie is commonly readable so JavaScript clients can send the token | Confirm both cookies in DevTools; keep the session cookie HttpOnly and decide whether the application needs JavaScript access before enabling `CSRF_COOKIE_HTTPONLY` | PR6, PR8 |
| Cross-domain JavaScript inclusion | Low | 1 | `GET /admin/` includes third-party JavaScript | Availability and supply-chain trust depend on an external origin | Pin versions, add SRI where applicable, or serve the dependency locally | PR8 |
| Server version disclosed | Low | 5 | `Server: WSGIServer/0.2 CPython/3.14.6` on local responses | Technology/version details can help an attacker select known weaknesses | Do not deploy Django's development server; configure the production reverse proxy/application server to suppress version details | PR8 |
| `X-Content-Type-Options` missing | Low | 1 | `GET /static/admin/css/base.css` | Some browsers may MIME-sniff a response instead of respecting its declared type | Ensure static files are served with `X-Content-Type-Options: nosniff` by the production static server/proxy | PR8 |
| User-controllable HTML attribute | Informational | 2 | `POST /apply/`; `leave_type` reflected into an option `value` | This is a review hotspot, not proof of XSS. Unsafe attribute rendering could become exploitable if escaping is bypassed | Confirm Django template auto-escaping remains enabled and add a focused special-character regression test if this input is changed | PR8 |

The scan was against Django's local development server, so the server-header and static-file observations must be rechecked against the intended production deployment. The informational attribute alert requires source review; the passive scan did not attempt exploit payloads.

## Security-control review

| Control | Source/config corroboration | Automated observation | Assessment |
|---|---|---|---|
| Authentication and server-side role/ownership checks | `@login_required` protects workflow routes. `users/views.py` checks `is_superuser` for the admin list/decisions and checks the owner in detail/cancel views. | SEC-ACCESS-01 through 06 passed, including a database read-back after denied approval. | Verified for the six tested decisions. The checks return 404 for unauthorised authenticated users, limiting resource disclosure. |
| CSRF middleware and request method | `django.middleware.csrf.CsrfViewMiddleware` is enabled. Reject explicitly requires POST. Approve and cancel currently change state on GET. | Existing DEF-005 tests remain expected failures for approve/cancel GET. | CSRF protection covers normal POSTs, but GET state changes bypass the intended unsafe-method protection. This remains linked to PR6. |
| Cookie attributes | No cookie overrides are present in `settings.py`. Django 5.2 defaults are: session HttpOnly=True, CSRF HttpOnly=False, both Secure=False and SameSite=Lax. | B03 shows `sessionid` with HttpOnly enabled, `csrftoken` without HttpOnly, neither with Secure, and both with SameSite=Lax. ZAP independently reported the readable CSRF cookie. | Session confidentiality has the HttpOnly control, and SameSite=Lax reduces some cross-site sending. Secure is absent because the assessment uses local HTTP; production must use HTTPS with both Secure settings enabled. Making CSRF HttpOnly is optional defence in depth and requires rendering the token into forms/DOM instead of reading the cookie in JavaScript. |
| Deployment configuration | `DEBUG = True` and a literal `SECRET_KEY` are committed in `settings.py`. | Previously logged as DEF-010; ZAP also observed the development-server version. | Not suitable for production. Load secrets from the environment, disable DEBUG, restrict hosts/origins, and deploy behind a production server. |

## Dependency audit

Tool: `pip-audit` 2.10.1 against `requirements.txt`. Raw evidence is retained as `evidence/reports/pip_audit_before.txt` (initial findings) and `evidence/reports/pip_audit.txt` (verification after correction). B04 shows the final command and result.

### Packages checked after correction

| Package | Version checked | Result |
|---|---:|---|
| asgiref | 3.8.1 | No known vulnerability reported |
| Django | 5.2.17 | No known vulnerability reported |
| django-jazzmin | 3.0.0 | No known vulnerability reported |
| Pillow | 13.0.0 | No known vulnerability reported |
| sqlparse | 0.6.0 | No known vulnerability reported |
| tzdata | 2024.1 | No known vulnerability reported |

### Initial findings and disposition

The initial audit reported 144 advisory rows across three packages. Some IDs appeared more than once in the vulnerability service output; the untouched raw report is authoritative. The table groups observations by affected component so that duplicate aliases do not become duplicate defects.

| Component initially checked | Evidence | Likely impact in this system | Recommended fix and disposition | Risk link |
|---|---|---|---|---|
| Django 5.2.8 | 55 rows, 28 unique advisory IDs; fixes culminated in the maintained 5.2 patch line | Published framework weaknesses may affect request parsing, responses, or other reachable framework features; each advisory's applicability would otherwise require individual triage | Upgraded to Django 5.2.17, retained the 5.2 LTS line, ran all checks/tests, and verified a clean audit | PR8 |
| Pillow 12.0.0 | 79 rows, 61 unique advisory IDs; later fixes required 13.0.0 | Malformed image processing could affect confidentiality, integrity, or availability if untrusted images are processed. The reviewed leave workflows do not currently expose an image upload, which reduces present reachability but does not justify retaining a vulnerable direct dependency | Upgraded to Pillow 13.0.0, verified the Python 3.14 wheel, reran tests, and verified a clean audit | PR8 |
| sqlparse 0.5.1 | 10 rows, 6 unique advisory IDs; fixes included 0.5.4 and 0.6.0 | Vulnerable SQL formatting/parsing paths could consume excessive resources or mishandle crafted input where invoked by framework tooling | Upgraded to sqlparse 0.6.0, reran tests, and verified a clean audit | PR8 |

Verification after correction: `pip check` found no broken requirements; Django reported no system or migration issues; the final pytest run reported 235 passed and 28 expected xfails; `pip-audit -r requirements.txt` reported no known vulnerabilities.

## Finding triage and issue tracking

- Existing DEF-005 covers state-changing GET requests (PR6).
- Existing DEF-010 covers the committed secret and DEBUG configuration (PR8).
- New confirmed findings are DEF-012 through DEF-015, created as GitHub issues #15 through #18 and linked in `docs/SECURITY_ISSUE_DRAFTS.md`.
- The CSRF-cookie and potential-XSS observations are documented reviews, not misreported as confirmed vulnerabilities.
- GitHub issue #11 already owns DEF-011. The recovery defect must therefore use DEF-016 rather than reuse DEF-011.

