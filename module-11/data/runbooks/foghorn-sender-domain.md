# Foghorn: custom sender domain failing DKIM or DMARC

T2 tenants may have mail to their members sent from their own domain, such as `notes@corp.example`. For that to pass authentication, the tenant publishes two DKIM CNAME records and an SPF include that we give them.

If those records are removed or altered, usually in a DNS cleanup or a registrar move, our mail keeps flowing but fails DKIM. A tenant whose DMARC policy is `quarantine` then sees everything from us filed as junk, and with `reject` it bounces outright, which also fills the suppression list.

`nimctl foghorn domain verify <tenant>` checks the records live and prints what is missing.

Foghorn re-verifies daily and falls back to our own sending domain after three failed days, with a notice to the tenant admins. To force the fallback at once: `nimctl foghorn domain fallback <tenant>`.

Once DNS is repaired, clear the suppression entries the bounces created.
