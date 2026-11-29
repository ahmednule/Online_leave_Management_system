# Static Analysis Report

### Online Leave Management System: SonarQube Analysis

---

## Table of Contents

1. [Overview](#1-overview)
2. [SonarQube Metrics](#2-sonarqube-metrics)
3. [Security Analysis](#3-security-analysis)
4. [Reliability Analysis](#4-reliability-analysis)
5. [Maintainability Analysis](#5-maintainability-analysis)
6. [File-Level Analysis](#6-file-level-analysis)
7. [HTML Reliability Findings](#7-html-reliability-findings)
8. [Coverage Analysis](#8-coverage-analysis)
9. [Duplication Analysis](#9-duplication-analysis)
10. [Technical Debt](#10-technical-debt)
11. [Overall Interpretation](#11-overall-interpretation)
12. [Recommended Actions](#12-recommended-actions)
13. [Conclusion](#13-conclusion)

---

## 1. Overview

SonarQube was used to perform static analysis of the **Online Leave Management System**. The analysis was run on the project source code to identify security vulnerabilities, reliability issues, maintainability problems, code duplication, complexity, and test coverage.

The project contains approximately **4.4k lines of code**. The latest analysis reported a **passed Quality Gate**, meaning all configured Quality Gate conditions were satisfied.

### At a Glance

| | |
|---|---|
| **Quality Gate** | ✅ Passed |
| **Lines of Code** | 4.4k |
| **Total Issues** | 39 |
| **Remediation Effort** | 4h 22min |
| **Coverage** | 99.5% |
| **Duplication** | 2.5% |
| **Ratings** | Security **B** · Reliability **A** · Maintainability **A** |

### Issue Distribution

| Category | Issues |
|---|---:|
| 🔒 Security | **19** |
| 🛠️ Reliability | **13** |
| 🧹 Maintainability | **11** |

> **Note:** Some issues contribute to more than one software-quality category, so these totals are not intended to be added together to obtain the number of unique issues.

---

## 2. SonarQube Metrics

| Metric | Value | What It Shows | Interpretation |
|---|---:|---|---|
| **Lines of Code** | **4.4k** | Approximate amount of source code analyzed. | The project is relatively small, making the identified issues practical to review and address. |
| **Issues** | **39** | Total issues identified in the analyzed code. | Security issues are the most important concern, particularly the hard-coded Django secret key, enabled debugging, missing HTTP-method restrictions, and missing integrity checks. |
| **Security Issues** | **19** | Issues that may introduce security risks. | Security is the most significant area requiring attention: a hard-coded Django secret key, debugging enabled, 9 HTTP-method restriction issues, and 8 missing integrity-check issues. |
| **Reliability Issues** | **13** | Issues that may affect correct, reliable, or accessible behaviour. | Mostly accessibility-related: missing form labels, duplicate HTML IDs, and non-native interactive elements. |
| **Maintainability Issues** | **11** | Issues that make code harder to understand, modify, or maintain. | The main concern is excessive cyclomatic complexity in several functions; overall maintainability remains good. |
| **Code Duplication** | **2.5%** | Percentage of source code that is duplicated. | Low duplication indicates relatively little repeated code, which is a positive result. |
| **Coverage** | **99.5%** | Percentage of code executed by automated tests. | Very high coverage gives strong confidence that most code is exercised, though remaining uncovered code should still be reviewed. |
| **Technical Debt** | **4h 22min** | Estimated effort to resolve all detected issues. | Manageable for a project this size. Resolving issues now prevents debt from accumulating as the system grows. |
| **Security Rating** | **B** | Overall security quality based on security issues. | Security issues exist, but the rating is not at its lowest level. The 19 issues should still be prioritized, especially the Blocker involving the Django secret key. |
| **Reliability Rating** | **A** | Overall reliability quality based on reliability issues. | Overall A rating, but 13 issues (mostly accessibility and HTML quality) remain, so improvements are still needed. |
| **Maintainability Rating** | **A** | Overall maintainability based on code smells and remediation effort. | The codebase is generally maintainable; the main area for improvement is reducing complexity in individual functions. |
| **Quality Gate** | **Passed** | Whether the project satisfies the configured quality conditions. | The project meets the current acceptance criteria despite the issues identified. |

---

## 3. Security Analysis

SonarQube identified **19 security issues**.

| Security Finding | Issues | Interpretation |
|---|---:|---|
| HTTP routes should restrict allowed HTTP methods | **9** | Endpoints should explicitly specify accepted HTTP methods to reduce unintended access through unsupported request methods. |
| Remote artifacts should not be used without integrity checks | **8** | External resources should use integrity verification so modified or unexpected resources are not silently loaded. |
| Debugging features should not be enabled in production | **1** | Django debugging should be disabled before deployment because debug output can expose sensitive application details. |
| Django secret keys should not be disclosed | **1** | The Django `SECRET_KEY` should not be hard-coded or exposed in source code. It should be managed securely outside the codebase. |

### Key Findings

> 🚨 **Blocker:** The most severe finding is the **hard-coded Django secret key**. SonarQube recommends that the key be **revoked, changed, and removed from the code**.

- **HTTP methods (9 issues):** These correspond to the previously identified defect **DEF-005**. The affected endpoints should explicitly restrict their accepted HTTP methods.
- **Remote artifacts (8 issues):** These involve missing `integrity` and, where appropriate, `crossorigin="anonymous"` attributes, which help ensure externally loaded resources have not been modified.
- **Debug mode (1 issue):** The Django `DEBUG` setting should be disabled before production deployment.

### Security Priority

1. Remove and rotate the exposed Django `SECRET_KEY`.
2. Disable Django `DEBUG` for production.
3. Explicitly restrict HTTP methods on the 9 affected endpoints.
4. Add integrity checks to externally loaded resources.

---

## 4. Reliability Analysis

SonarQube identified **13 reliability issues**.

| Reliability Finding | Issues | Interpretation |
|---|---:|---|
| Label elements should have a text label and an associated control | **8** | Form labels should contain accessible text and be correctly associated with their controls. |
| Non-interactive DOM elements should not have an interactive handler | **2** | Interactive behaviour should use native interactive HTML elements or provide the required accessibility support. |
| `input`, `select` and `textarea` tags should be labeled | **1** | Form controls need associated labels so all users, including those using assistive technologies, understand their purpose. |
| HTML elements should have unique `id` attribute values | **1** | IDs should be unique within a page to avoid ambiguous references and unexpected behaviour. |
| DOM elements should not use the `autofocus` attribute | **1** | Removing unnecessary autofocus can improve usability and accessibility. |

Most reliability issues relate to **HTML accessibility and form structure** rather than failures in the core leave-management logic. Examples include form labels not correctly associated with controls, duplicate IDs, and non-native interactive elements.

These should be corrected because accessibility problems can negatively affect users who rely on keyboard navigation or assistive technologies.

---

## 5. Maintainability Analysis

SonarQube identified **11 maintainability issues**.

The primary rule is:

> *Cyclomatic Complexity of functions should not be too high.*

This rule accounts for **7 issues**.

Cyclomatic complexity measures the number of independent execution paths through a function. Higher complexity generally means a function is harder to understand, test, debug, and modify.

### Complexity Results

| File | Cyclomatic Complexity | Coverage | Uncovered Lines | Interpretation |
|---|---:|---:|---:|---|
| `views.py` | **78** | 99.0% | 4 | Substantial control-flow complexity. Despite high coverage, some functions could be split into smaller, more focused ones. |
| `admin.py` | **44** | 100% | 0 | Fully covered, but overall complexity is relatively high. Refactoring complex functions would help maintainability. |
| `models.py` | **9** | 100% | 0 | Considerably lower complexity than the other major Python files, and fully covered. |
| Other analyzed files | **1** | N/A | N/A | Minimal complexity; not a concern. |

SonarQube specifically flagged functions with complexity values of **6, 7, and 8**, against an authorized threshold of **5**.

**Recommendation:** Refactor highly complex functions into smaller functions with clearer responsibilities.

---

## 6. File-Level Analysis

### `users/views.py`

| Metric | Value |
|---|---:|
| Technical Debt | 1h 10min |
| Coverage | 99.0% |
| Lines of Code | 434 |
| Cyclomatic Complexity | 78 |
| Uncovered Lines | 4 |
| Reliability Rating | A |
| Security Rating | B |

`views.py` is one of the most important files in the analysis. It has very high test coverage (**99.0%**) with only **4 uncovered lines**. However, its cyclomatic complexity of **78** shows substantial control-flow complexity, and several functions exceed the authorized threshold of 5. The high coverage is a strength, but the complexity should still be reduced through refactoring.

---

### `users/admin.py`

| Metric | Value |
|---|---:|
| Technical Debt | 11min |
| Coverage | 100% |
| Lines of Code | 248 |
| Cyclomatic Complexity | 44 |
| Uncovered Lines | 0 |
| Reliability Rating | A |
| Security Rating | A |

`admin.py` has **100% coverage**, meaning all analyzed lines are exercised by tests. Security and reliability ratings are both A, but its complexity of **44** suggests some functions could be simplified to ease future maintenance.

---

### `models.py`

| Metric | Value |
|---|---:|
| Cyclomatic Complexity | 9 |
| Coverage | 100% |
| Uncovered Lines | 0 |

`models.py` has relatively low complexity compared with `views.py` and `admin.py`. Its 100% coverage and zero uncovered lines are positive indicators.

---

## 7. HTML Reliability Findings

Several HTML templates contain reliability issues.

| File | Lines of Code | Reliability Issues | Remediation Effort | Rating |
|---|---:|---:|---:|:---:|
| `leave_detail.html` | 94 | **7** | 35min | C |
| `change_form.html` | 147 | **3** | 15min | D |
| `login.html` | 185 | 1 | 5min | C |
| `base.html` | 452 | 1 | 5min | C |
| `base.html` | 487 | 1 | 5min | C |

- **`leave_detail.html`** is the most significant template, with 7 reliability issues and an estimated 35 minutes of remediation effort.
- **`change_form.html`** has 3 reliability issues and a **D** reliability rating, making it another useful cleanup target.

The majority of these issues concern form labels, control associations, duplicate IDs, and accessibility-related HTML practices.

---

## 8. Coverage Analysis

The project has an overall coverage of **99.5%**, indicating that almost all analyzed source code is executed by automated tests.

| File | Coverage | Uncovered Lines |
|---|---:|---:|
| `views.py` | 99.0% | 4 |
| `admin.py` | 100% | 0 |
| `models.py` | 100% | 0 |

High coverage gives confidence that the application's tested behaviour is exercised extensively. However, **coverage alone does not guarantee the application is defect-free**. The quality of assertions and the scenarios covered by tests also matter.

The remaining uncovered lines in `views.py` should be reviewed, and tests added if they represent meaningful application behaviour.

---

## 9. Duplication Analysis

Overall code duplication is **2.5%**.

A low duplication percentage is a positive maintainability indicator, since relatively little source code is unnecessarily repeated. The project does not currently show a major problem with copy-pasted code, and it should continue to avoid unnecessary duplication as new functionality is added.

---

## 10. Technical Debt

SonarQube reports approximately **4 hours and 22 minutes** of remediation effort.

| File / Issue | Estimated Effort |
|---|---:|
| `views.py` | 1h 10min |
| Django secret-key issue | 30min |
| `admin.py` | 11min |
| Individual complexity findings | 11–13min each |
| Individual accessibility/security findings | 5min each |

The total is manageable for a project of this size. However, high-priority security findings should take precedence over lower-severity maintainability improvements.

---

## 11. Overall Interpretation

The analysis shows that the **Online Leave Management System has strong test coverage and generally good maintainability, but several security and accessibility improvements are required.**

### ✅ Strengths

- **99.5%** overall test coverage
- **2.5%** code duplication
- **A** Maintainability Rating
- **A** Reliability Rating
- **B** Security Rating
- **Passed** Quality Gate

### ⚠️ Weaknesses

- 19 security issues, 13 reliability issues, 11 maintainability issues
- A **Blocker** issue involving the Django `SECRET_KEY`
- Django `DEBUG` enabled
- 9 endpoints without explicitly restricted HTTP methods
- 8 external resources without integrity checks
- High cyclomatic complexity in `views.py` and `admin.py`
- Accessibility issues in several HTML templates

### Suggested Order of Work

1. **Security first:** the exposed Django secret key and production debug configuration, then HTTP-method restrictions and external-resource integrity checks.
2. **Reliability next:** improve HTML accessibility by correctly associating labels with form controls, ensuring unique element IDs, and avoiding inappropriate interactive handlers.
3. **Maintainability last:** refactor high-complexity functions into smaller, more focused ones, which makes the system easier to understand and maintain without major changes to existing functionality.

High coverage and low duplication show a solid testing and code-structure foundation, but they do not eliminate security or maintainability problems, so the findings should still be addressed.

---

## 12. Recommended Actions

| Priority | Action | Reason |
|:---:|---|---|
| 🔴 **1 – Critical** | Revoke, change, and remove the hard-coded Django `SECRET_KEY`. | SonarQube identifies this as a Blocker security issue. |
| 🟠 **2 – High** | Disable Django `DEBUG` before production deployment. | Debug information can expose sensitive application details. |
| 🟠 **3 – High** | Explicitly specify allowed HTTP methods for the 9 affected endpoints. | Addresses 9 security findings; corresponds to defect **DEF-005**. |
| 🟠 **4 – High** | Add `integrity` and appropriate `crossorigin` attributes to external resources. | Addresses the 8 missing integrity-check issues. |
| 🟡 **5 – Medium** | Fix missing and incorrectly associated HTML labels. | Addresses most reliability issues and improves accessibility. |
| 🟡 **6 – Medium** | Fix duplicate HTML IDs. | Prevents ambiguous element references and improves page correctness. |
| 🟡 **7 – Medium** | Replace inappropriate non-native interactive elements with suitable HTML controls, or add the required accessibility support. | Improves reliability and accessibility. |
| 🟡 **8 – Medium** | Review the 4 uncovered lines in `views.py`. | Ensures meaningful application logic is covered by tests. |
| 🟢 **9 – Low/Medium** | Refactor functions with cyclomatic complexity above 5. | Reduces complexity and improves long-term maintainability. |
| 🟢 **10 – Low** | Continue monitoring code duplication and technical debt. | Prevents maintainability problems from growing with the project. |

---

## 13. Conclusion

The SonarQube analysis indicates that the Online Leave Management System is in a generally maintainable state, with excellent **99.5% test coverage**, low **2.5% code duplication**, and an **A Maintainability Rating**. The project also passed its configured Quality Gate.

However, the analysis identified **39 issues**, including **19 security**, **13 reliability**, and **11 maintainability** issues. The most important finding is the Blocker-level exposure of the Django `SECRET_KEY`, followed by the enabled debug configuration, missing HTTP-method restrictions, and missing integrity checks for external resources.

Reliability findings are primarily related to accessibility and HTML structure, while the main maintainability concern is excessive cyclomatic complexity in several functions.

Overall, the static analysis shows that the project has a strong testing foundation but should undergo targeted security, accessibility, and complexity improvements before being considered fully production-ready.

## Run snapshot reconciliation

SonarQube's recorded analysis and the manual coverage.py runs occurred at different commits. Retain Sonar's reported metric in its historical run context. The final coverage.py verification after DEF-006 reports 100% statements (683/683) and 100% branches (120/120). Do not substitute the older A01 92.8% failed-gate snapshot or the pre-fix 99.4% screenshot for the final coverage.py result.
