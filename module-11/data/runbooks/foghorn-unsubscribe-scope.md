# Foghorn: unsubscribe removes more than intended

Every mail has a one-click unsubscribe header, which bulk-sender rules require. One click opts the address out of the category of that particular mail. The footer link opens the preference page instead, and that page has a master switch, "Turn off all email".

People who use the master switch stop receiving grant notices, mention alerts, digests and reminders by mail. Only the mandatory set still goes out: security alerts, receipts and legal notices.

It is not a fault, but the tickets do not describe it as a choice. They describe mail that stopped.

`nimctl foghorn prefs show <principal-id>` lists each category with the time and source of its last change: `one_click`, `footer_page` or `in_app`.

Preferences belong to the person. We do not change them. Send the link to the preference page.

A category blocked at tenant level shows as `admin_disabled` and is the tenant admin's to change.
