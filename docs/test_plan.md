# Test Plan: HealthConnect Web Application

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-11-30 |
| **Author** | `Viinesh Kerisnan` |
| **Application under test** | HealthConnect telehealth platform (React, Supabase, WebRTC) |
| **Related documents** | [Test cases](test-cases.md), [BUG-001](defects/BUG-001.md) |

## 1. Purpose
Describe what is tested, how, with which tools and when, and how the results are judged, for the automated
end-to-end suite in this repository.

## 2. Scope

### In scope
| Feature | Why it matters |
|---|---|
| Login, validation and rejected input | Entry point for every user; security-relevant |
| Access control (logged-out users, patient vs doctor pages) | Prevents exposure of private pages |
| Doctor weekly availability (all 7 days) | Drives what patients can book |
| Doctor and patient profile updates | Core data the app stores |
| Patient vitals logging | Medical data entry |
| Appointment booking and *My Appointments* | Main business flow |
| Doctors list and main navigation | Discoverability |
| Video consultation (doctor and patient, WebRTC) | The platform's key differentiator |


## 3. Test approach
| Level | How |
|---|---|
| **UI end-to-end** | Selenium WebDriver with Pytest, Page Object Model, Chrome |
| **Positive and negative** | Valid flows plus invalid credentials, empty fields, malformed and hostile input |
| **Security** | Unauthenticated access to private pages; role isolation between patient and doctor |
| **Data-driven** | One test body runs for every weekday and every private page (`parametrize`) |
| **Multi-user real-time** | Two simultaneous browsers (doctor and patient) with fake camera and microphone |
| **Exploratory** | Manual checks to confirm suspected defects (e.g. BUG-001) before reporting |

**Design rules**
- Every test must be able to fail. Update tests change the stored value on every run, so a save that silently
  failed cannot pass; booking is verified in *My Appointments*, not only by a confirmation message.
- Explicit waits only. No fixed sleeps, no implicit waits.
- Failures produce evidence: screenshot, page URL and browser console log in the HTML report.
- Known defects are tracked as `xfail(strict=True)` tests with a bug ID, so the suite stays meaningful and the
  run turns red as soon as the bug is fixed.

## 4. Test suites
| Suite | Marker | Contents | When it runs |
|---|---|---|---|
| Smoke | `smoke` | 14 read-only checks (login, validation, access control). Never change data. | Every push and pull request |
| Regression | `regression` | All 41 tests, including those that change data on the test accounts | Nightly at 02:00 MYT and on demand |
| WebRTC | `webrtc` | 1 two-browser video consultation test | Part of the nightly run |

## 5. Environment and tools
| Item | Detail |
|---|---|
| Environment | Production deployment, with **dedicated test accounts** (one patient, one doctor). No staging environment exists yet. |
| Browser | Google Chrome (headless in CI), 1920x1080 |
| Language / runner | Python 3.12+, Pytest, Selenium 4 |
| Reporting | pytest-html (self-contained report), JUnit XML, failure screenshots |
| CI/CD | GitHub Actions: `ci.yml` (lint + smoke), `nightly.yml` (regression, report published to GitHub Pages) |
| Quality gates | ruff lint and format check; Dependabot for dependency updates |

## 6. Test data
- Credentials are supplied through environment variables or GitHub secrets, never stored in code.
- Seeded data the suite relies on: the doctor's display name, and a pre-created Online appointment for the
  WebRTC test (configurable through `APPT_*` variables).
- Tests generate their own varying values (e.g. the next age, the next end hour) so repeated runs still prove a save.

## 7. Entry and exit criteria
**Entry (a run may start when):** the application is reachable, the test accounts can log in, and the seeded
appointment exists.

**Exit (a build is acceptable when):**
- 100% of smoke tests pass.
- Regression passes except for tests marked as known defects.
- No open defect of severity Critical or High without a documented decision.
- Every failure is either fixed, or logged as a defect or as a flaky test with a reason.

## 8. Defect management
- Each defect gets an ID (`BUG-NNN`) and a report in `defects` with steps to reproduce, expected and actual
  result, environment and evidence.
- Severity: **Critical** (cannot log in / data loss), **High** (a main flow broken), **Medium** (a feature impaired,
  workaround exists), **Low** (cosmetic).
- Confirmed defects are tracked in the suite as `xfail(strict=True)` tests.

| ID | Summary | Severity | Status |
|---|---|---|---|
| [BUG-001](defects/BUG-001.md) | Patient age field cannot be changed by typing | Medium | Open |

## 9. Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Tests run against a live site and change test-account data | Data drift, accidental interference | Dedicated accounts; read-only smoke suite for frequent runs; nightly runs queued, never overlapping |
| Tests depend on each other (Monday availability, doctor name) and on a hand-made appointment | Order-dependent failures; cannot run in parallel | Dependencies documented; test independence (self-created data, cleanup) is planned |
| Every test logs in separately | Slow runs; possible authentication rate limits | Reuse one session per role (planned) |
| WebRTC depends on network and fake media devices in headless Chrome | Flakiness in CI | One automatic rerun, failure evidence, separate marker to run it alone |
| UI changes break locators | Maintenance cost | Locators isolated in page objects; one place to fix |

## 10. Reporting and metrics
- Every run: pass/fail summary on the CI job page, HTML report, JUnit XML, failure screenshots (kept 14 to 30 days).
- Latest nightly report is published on GitHub Pages.
- Tracked: pass rate, duration, number of reruns (flakiness), open defects.

## 11. Known limitations and roadmap
1. Test independence: tests create and clean up their own data, so they can run in parallel.
2. Reuse of logged-in sessions to reduce login traffic.
3. A staging environment or seeded database instead of production.
4. Deeper WebRTC verification (peer connection state and media statistics).
5. More coverage: booking edge cases, cancellation, once the expected behaviour is specified.
6. Parallel execution and cross-browser runs.
