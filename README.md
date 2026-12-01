# Selenium E2E Test Automation Framework

[![CI](https://github.com/neshviinesh/Selenium_Automation_Testing_Framework/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/YOUR_REPO/actions/workflows/ci.yml)
[![Nightly Regression](https://github.com/neshviinesh/Selenium_Automation_Testing_Framework/actions/workflows/nightly.yml/badge.svg)](https://github.com/YOUR_USERNAME/YOUR_REPO/actions/workflows/nightly.yml)
![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![Selenium](https://img.shields.io/badge/selenium-4-green)

End-to-end test automation for **HealthConnect**, a telehealth web app I built with React, Supabase and WebRTC.
The suite is written in Python with Pytest and Selenium, uses the Page Object Model, and runs automatically in
GitHub Actions.

**[Latest nightly test report](https://YOUR_USERNAME.github.io/YOUR_REPO/)** (published after every nightly run)

## At a glance
| | |
|---|---|
| Automated tests | **41** (40 passing + 1 known defect tracked as `xfail`) |
| Smoke suite | 14 read-only tests, run on every push and pull request |
| Regression suite | all 41 tests including the two-browser video call, run nightly |
| Defects found | 1 ([BUG-001](docs/defects/BUG-001.md)) |
| Browser | Chrome (headless in CI) |

## Documentation
- [Test plan](docs/test_plan.md): scope, approach, environment, entry/exit criteria, risks
- [Test cases and traceability](docs/test_cases.md): every case mapped to its automated test
- [Defect reports](docs/defects/BUG-001.md): bugs found by this suite

## What is tested
| Area | Tests | What is checked |
|---|---|---|
| Authentication | valid and invalid login | error text, redirect, dashboard loads |
| Login validation | wrong credentials, empty fields, malformed email, hostile passwords (SQL-style, script tag, unicode) | server error or browser validation message; user stays on `/login` |
| Access control | 4 private pages while logged out; patient opening a doctor-only page | redirect to `/login`; doctor editor is not shown to a patient |
| Doctor schedule | working hours for **each of the 7 weekdays**; switch each day off | saved values persist after reload |
| Doctor profile | update personal details | saved values persist after reload |
| Patient profile | update details; type the age with the keyboard | values persist after reload; keyboard case is a known defect |
| Patient vitals | log vitals | app confirms the save and shows no error |
| Booking | book the first free Monday slot | appointment appears in *My Appointments* |
| Doctors list | list content | expected doctor is listed, every card has a Book button |
| Navigation | 3 patient and 3 doctor dashboard links | each opens the correct page |
| Video consultation | doctor and patient in two browsers | patient's browser receives playing remote video |

## Key engineering decisions
- **Page Object Model.** Locators and interactions live in `pages/`; tests only express intent and assertions.
- **Tests that can really fail.** Update tests change the stored value on every run, so a save that silently
  failed cannot pass. Booking is verified in *My Appointments*, not only by a confirmation message.
- **Waits on conditions, never on time.** Explicit waits only: no `time.sleep`, no implicit wait.
- **Save requests are tracked.** Before clicking Save, the framework hooks the page's network calls and waits until
  the save request has finished, then fails with the request status if it was rejected. This is how BUG-001 was
  isolated: the request itself succeeded, so the fault was in the age input.
- **Navigation that survives React re-renders.** `click_and_wait_for_url` confirms the URL changed and retries a click
  the app swallowed.
- **React-friendly input.** Date and number fields are set through the native value setter plus dispatched events
  where keystrokes do not work.
- **Two-browser WebRTC test.** Doctor and patient run in separate Chrome sessions with fake camera and microphone;
  teardown uses `try/finally` so no browser is left running.
- **Evidence on failure.** Screenshot (embedded and saved to `reports/screenshots/`), page URL and browser console log are
  attached, including when the failure happens during fixture setup.
- **Known defects stay visible.** Confirmed bugs are `xfail(strict=True)` tests with a bug ID. The suite stays
  meaningful, and the run turns red when the bug is fixed.
- **No secrets in code.** Credentials come from environment variables locally and GitHub secrets in CI.

## Getting started
Requirements: Python 3.12 or newer and Google Chrome (Selenium downloads the matching driver automatically).

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # Windows: copy .env.example .env
```
Then open `.env` and fill in the four credentials. Use **dedicated test accounts**, never real patient or doctor data.

`requirements.txt` holds what the tests need to run. `requirements-dev.txt` adds the development and CI tools
(ruff and the rerun plugin) and includes `requirements.txt`.

## Running the tests
```bash
pytest                                  # everything
pytest -m smoke                         # fast, read-only checks
pytest -m "regression and not webrtc"   # functional suite without the video test
pytest -m webrtc                        # only the two-browser video test
pytest -k login                         # by name
pytest tests/demo -m demo               # intentional failure that shows the evidence capture
```
Run without a browser window (needed in CI):
```bash
HEADLESS=true pytest -m smoke           # PowerShell: $env:HEADLESS="true"; pytest -m smoke
```
Results are written to `reports/`: `report.html` (self-contained), `junit.xml` and `screenshots/`.

### Optional settings (`.env`)
| Variable | Purpose | Default |
|---|---|---|
| `BASE_URL` | application under test | production site |
| `DOCTOR_DISPLAY_NAME` | doctor name shown in the doctors list | `Dr. Ali` |
| `APPT_MONTH`, `APPT_DAY`, `APPT_TIME` | pre-created Online appointment used by the video test | `Jun`, `16`, `12:00 PM` |
| `HEADLESS` | run Chrome without a window | `false` |
| `WINDOW_SIZE` | browser size | `1920,1080` |
| `EXPLICIT_WAIT` | seconds to wait for elements | `10` |

## CI/CD (GitHub Actions)
| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` | every push to `main` and every pull request | ruff lint and format check, then the smoke tests in headless Chrome |
| `nightly.yml` | every night at 02:00 Malaysia time, and manually | full regression including WebRTC; publishes the HTML report to GitHub Pages |

- Each run writes a pass/fail table to the job page and uploads the HTML report, JUnit XML and screenshots as artifacts.
- A failed test is retried once (`pytest-rerunfailures`). Reruns are visible in the report, so flakiness is not hidden.
- Nightly runs are queued with `concurrency` because the tests share test accounts and change their data.
- Credentials are repository **secrets** (`PATIENT_EMAIL`, `PATIENT_PASSWORD`, `DOCTOR_EMAIL`, `DOCTOR_PASSWORD`);
  seeded-data settings are repository **variables**.
- Dependabot keeps dependencies and actions current. An optional `pre-commit` config runs ruff before each commit.

## Project layout
```
pages/            Page Objects: BasePage plus one class per screen
tests/            Test cases; tests/demo holds the intentional-failure demo
utils/            Helpers: dates, test data, assertions, logger
docs/             Test plan, test case catalogue, defect reports
.github/          Workflows (ci, nightly), Dependabot, run-summary script
conftest.py       Browser fixtures, logged-in sessions, failure-evidence hook
config.py         Settings read from environment variables
pytest.ini        Markers, report options, live logging
ruff.toml         Lint and format rules
```

## Known limitations
- Tests run against the live deployment with dedicated test accounts, and the regression tests change data on them.
- Some tests depend on others: booking needs the doctor's Monday availability, and the video test needs a pre-created
  Online appointment. Booked appointments are not cancelled afterwards.
- Every test logs in separately. Reusing one session per role would make runs faster and lighter.
- Tests do not run in parallel yet, because they share accounts.
- The video test checks that remote video is playing. It does not yet inspect the peer connection state or media statistics.
- Only Chrome is covered.

## Roadmap
1. Test independence: tests create and clean up their own data.
2. Reuse logged-in sessions; then parallel execution.
3. A staging environment instead of production.
4. Deeper WebRTC checks (connection state, media statistics).
5. More cases once the expected behaviour is specified: booking edge cases, vitals validation, cancellation.