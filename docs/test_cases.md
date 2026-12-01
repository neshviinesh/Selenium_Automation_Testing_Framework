# Test Case Catalogue and Traceability

41 automated test cases. *Priority:* **P1** = business-critical, **P2** = important, **P3** = supporting.
*Suite:* S = smoke (read-only), R = regression. The **Automated test** column names the Pytest function; one function
can cover several cases through parametrization.

Result legend: ✅ expected to pass,  known defect (`xfail`).

## Authentication and login validation
| ID | Test case | Type | Pri | Suite | Expected result | Automated test | Status |
|---|---|---|---|---|---|---|---|
| TC-AUTH-01 | Login with wrong credentials | Negative | P1 | S R | Error "Invalid login credentials"; stays on `/login` | `test_invalid_login_shows_error` | ✅ |
| TC-AUTH-02 | Login as doctor with valid credentials | Positive | P1 | S R | Consent popup accepted; doctor dashboard loads | `test_valid_doctor_login_loads_dashboard` | ✅ |
| TC-AUTH-03 | Unknown email, valid-looking password | Negative | P2 | S R | Same error; no login | `test_wrong_credentials_rejected[wrong-email]` | ✅ |
| TC-AUTH-04 | Valid email, wrong password | Negative | P2 | S R | Same error; no login | `test_wrong_credentials_rejected[wrong-password]` | ✅ |
| TC-AUTH-05 | Empty email | Negative | P2 | S R | Browser validation message; form not submitted | `test_empty_field_blocked[empty-email]` | ✅ |
| TC-AUTH-06 | Empty password | Negative | P2 | S R | Browser validation message; form not submitted | `test_empty_field_blocked[empty-password]` | ✅ |
| TC-AUTH-07 | Email that is not an address | Negative | P3 | S R | Browser validation message; form not submitted | `test_malformed_email_blocked` | ✅ |
| TC-AUTH-08 | Password `' OR '1'='1` | Security | P2 | S R | Rejected with the normal error; no login | `test_hostile_password_is_rejected_safely[sql-injection-style]` | ✅ |
| TC-AUTH-09 | Password containing a script tag | Security | P2 | S R | Rejected with the normal error; nothing executes | `test_hostile_password_is_rejected_safely[script-tag]` | ✅ |
| TC-AUTH-10 | Password with unicode and emoji | Negative | P3 | S R | Rejected with the normal error | `test_hostile_password_is_rejected_safely[unicode]` | ✅ |

## Access control
| ID | Test case | Type | Pri | Suite | Expected result | Automated test | Status |
|---|---|---|---|---|---|---|---|
| TC-ACC-01 | Logged-out visit to `/doctor/availability` | Security | P1 | S R | Redirect to `/login` | `test_logged_out_user_is_redirected_to_login[/doctor/availability]` | ✅ |
| TC-ACC-02 | Logged-out visit to `/profile/doctor` | Security | P1 | S R | Redirect to `/login` | `...[/profile/doctor]` | ✅ |
| TC-ACC-03 | Logged-out visit to `/profile/patient` | Security | P1 | S R | Redirect to `/login` | `...[/profile/patient]` | ✅ |
| TC-ACC-04 | Logged-out visit to `/appointments/patient` | Security | P1 | S R | Redirect to `/login` | `...[/appointments/patient]` | ✅ |
| TC-ACC-05 | Patient opens the doctor availability URL | Security | P1 | R | The doctor's editor (Save button) is not shown | `test_patient_cannot_use_doctor_availability_page` | ✅ |

## Doctor features
| ID | Test case | Type | Pri | Suite | Expected result | Automated test | Status |
|---|---|---|---|---|---|---|---|
| TC-SCH-01 to 07 | Switch a weekday ON and set hours (Mon, Tue, Wed, Thu, Fri, Sat, Sun) | Positive | P1 | R | After save and reload: start 09:00, the new end hour, 30 min slots. The end hour changes every run. | `test_doctor_sets_working_hours[<day>]` | ✅ |
| TC-SCH-08 to 13 | Switch a weekday OFF (Tue to Sun; Monday is kept ON for the booking test) | Positive | P2 | R | Day stays OFF after save and reload | `test_doctor_switches_day_off[<day>]` | ✅ |
| TC-DPR-01 | Update personal profile (name, years of experience, languages) | Positive | P1 | R | Values persist after reload; years of experience changes every run | `test_doctor_update_personal_profile` | ✅ |

## Patient features
| ID | Test case | Type | Pri | Suite | Expected result | Automated test | Status |
|---|---|---|---|---|---|---|---|
| TC-PPR-01 | Update profile (name, age) | Positive | P1 | R | Values persist after reload; age changes every run | `test_patient_update_profile` | ✅ |
| TC-PPR-02 | Type a new age with the keyboard | Positive | P2 | R | Field shows the typed age | `test_patient_can_type_age_with_keyboard` |  [BUG-001](defects/BUG-001.md) |
| TC-VIT-01 | Log vitals (weight, blood pressure, temperature, heart rate, oxygen) | Positive | P1 | R | The app confirms the save and shows no error | `test_patient_log_vitals` | ✅ |
| TC-BKG-01 | Book the first free Monday slot with the doctor | Positive | P1 | R | Confirmation shown; the appointment is then listed in *My Appointments* | `test_patient_booking_flow` | ✅ |
| TC-DOC-01 | Doctors list content | Positive | P2 | R | The expected doctor is listed; every card has a Book button | `test_doctors_list_shows_doctor_with_book_button` | ✅ |

## Navigation
| ID | Test case | Type | Pri | Suite | Expected result | Automated test | Status |
|---|---|---|---|---|---|---|---|
| TC-NAV-01 to 03 | Patient dashboard links: Find a doctor, My profile, My appointments | Positive | P2 | R | Each opens the correct page | `test_patient_navigation_links[<link>]` | ✅ |
| TC-NAV-04 to 06 | Doctor dashboard links: Availability, My profile, Appointments | Positive | P2 | R | Each opens the correct page | `test_doctor_navigation_links[<link>]` | ✅ |

## Video consultation
| ID | Test case | Type | Pri | Suite | Expected result | Automated test | Status |
|---|---|---|---|---|---|---|---|
| TC-RTC-01 | Doctor starts a call; patient joins from a second browser | Positive, multi-user | P1 | R (webrtc) | Patient's browser receives playing remote video within 20 s; doctor leaves the call cleanly | `test_webrtc_video_consultation_flow` | ✅ |

## Traceability: feature to coverage
| Feature | Test cases | Coverage |
|---|---|---|
| Authentication and validation | TC-AUTH-01 to 10 | Good |
| Access control | TC-ACC-01 to 05 | Basic (doctor pages  checked for patient role) |
| Doctor availability | TC-SCH-01 to 13 | Good (all days; no invalid-time cases) |
| Doctor profile | TC-DPR-01 | Basic |
| Patient profile | TC-PPR-01, 02 | Basic; one open defect |
| Vitals | TC-VIT-01 | Basic (no boundary or invalid values yet) |
| Booking | TC-BKG-01 | Happy path only (no past date, taken slot or cancellation cases) |
| Doctors list and navigation | TC-DOC-01, TC-NAV-01 to 06 | Good |
| Video consultation | TC-RTC-01 | Happy path; connection-level checks planned |


## Summary
| | |
|---|---|
| Total automated cases | 41 |
| Smoke (read-only) | 14 |
| Regression | 41 (includes smoke) |
| Expected passes | 40 |
| Known defects (`xfail`) | 1 (BUG-001) |
