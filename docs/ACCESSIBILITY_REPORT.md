# Accessibility and Usability Report

Tools: Google Lighthouse (Chrome DevTools, desktop; accessibility, best practices, SEO) and axe-core through @axe-core/playwright.
Evidence: evidence/reports/lighthouse/ (HTML reports), evidence/reports/axe/ (JSON), tests/team/e2e/usability.spec.js, a11y_axe.spec.js.

## Automated usability tests
| Test | Workflow | What it checks | Result |
|------|----------|----------------|--------|
| U1 | Apply for leave | Overlapping dates are refused with a message that names the dates; the employee corrects them using only the keyboard; focus reaches leave type, dates, reason, Cancel link and Submit in that order; Enter submits | passed |
| U2 | Approve leave | The admin opens the list, approves, and sees the confirmation | passed |

## Scores before the fix
| Screen | Lighthouse accessibility | Best practices | SEO | axe rule violations (elements) | Lighthouse failed audits (fill) |
|--------|--------------------------|----------------|-----|--------------------------------|----------------------------------|
| login | 97 | 100 | 90 | 3 (6) | Document does not have a main landmark. (Contrast passes on this screen.) |
| apply | 90 | 100 | 90 | 4 (13) | Background and foreground colors do not have a sufficient contrast ratio (2 elements: Logout link 3.44:1, "Apply for Leave" sidebar label 4.44:1; required 4.5:1). Document does not have a main landmark. |
| balance | 87 | 100 | 90 | 4 (7) | Background and foreground colors do not have a sufficient contrast ratio (2 elements: Logout link 3.44:1, "Leave Balance" sidebar label 4.44:1). Document does not have a main landmark. |
| admin list | 91 | 100 | 90 | 4 (24) | Background and foreground colors do not have a sufficient contrast ratio (3 elements: Logout link 3.44:1, "Admin Panel" sidebar link 3.07:1, subtitle text 4.48:1). Document does not have a main landmark. |
| detail | 85 | 100 | 90 | 4 (9) | Background and foreground colors do not have a sufficient contrast ratio (4 elements: Logout link 3.44:1, "Application ID #1" text 4.48:1, "Back" button 4.48:1, "Cancel Application" button 4.26:1). Document does not have a main landmark. |

## Findings (an issue found by both tools is counted once)
| # | Issue | Elements | Screens | User impact | Severity | Proposed fix |
|---|-------|----------|---------|-------------|----------|--------------|
| 1 | Insufficient colour contrast | Logout button (red on pink, 3.44:1), active sidebar item (4.45:1); on other screens secondary text and the outline button | all logged-in screens | Low-vision users cannot read the Logout button or the current page name | Serious | Use #B91C1C (5.91:1) and #C7D2FE (8.9:1); aim for at least 4.5:1 |
| 2 | No main landmark, content outside landmarks | html, topbar, page header, footer | all screens | Screen-reader users cannot jump to the page content or skip the navigation | Moderate | Use header, main and footer elements |
| 3 | No level-one heading | html | all screens | Screen-reader users have no page title heading to navigate by | Moderate | Make the page title an h1 |

## The fix: apply screen (users/templates/users/base.html and apply.html)
Changes: logout colour, active sidebar colour, header/main/footer elements in the shared layout, and the page title as h1 on the apply screen.
| Measure | Before | After |
|---------|--------|-------|
| Lighthouse accessibility (apply) | 90 | 100 |
| axe violations on the apply screen | 4 rule types, 13 elements | 0 rule types, 0 elements |
Side effect: the shared layout changes also remove the landmark and sidebar contrast findings on the other screens (see the after files in evidence/reports/axe/); their missing h1 and other contrast items remain open.

| Screen | axe before | axe after |
|--------|------------|-----------|
| apply | 4 (13) | 0 (0) |
| balance | 4 (7) | 1 (1) |
| admin list | 4 (24) | 2 (3) |
| detail | 4 (9) | 2 (4) |
| login | 3 (6) | 3 (6) |

## Linked to the risk register
These findings belong to risk PR9 (screens hard to use with keyboard or screen reader). Findings 1 to 3 are medium severity; keyboard operability passed (U1).