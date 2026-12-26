# Gatehouse: TOTP codes rejected

TOTP codes are derived from the current time in 30-second steps. Gatehouse accepts the current step and one step on either side. A handset whose clock is more than about a minute off generates codes we never accept, and the principal gets `otp_invalid` however carefully they type.

Signs: repeated `otp_invalid` for one principal with `otp_step_delta` of 3 or more in the auth log. A delta near 120 means the handset is an hour off, a timezone or DST fault.

What to do:

- Have the owner switch the handset to automatic network time. That fixes nearly every case.
- Hardware tokens drift with age. Gatehouse learns a per-token offset after two consecutive valid codes; the "resynchronise token" flow in account settings collects them.

Do not widen the window globally. If the principal is locked out altogether, use the lost-factor runbook.
