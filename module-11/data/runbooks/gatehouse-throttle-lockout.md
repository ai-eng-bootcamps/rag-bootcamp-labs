# Gatehouse: credential throttle and lockout

Ten failed password attempts for one principal within ten minutes trigger a 30-minute lockout. During it even the correct password is answered with `throttled`. A second trigger inside 24 hours doubles the duration, up to 8 hours.

Two populations hit this. People who mistype, and people whose address is being tried by a credential-stuffing run, who are locked out through no action of their own.

Tell them apart in the auth log: stuffing shows failures from many networks with no stamp history.

- Genuine owner locked out by an attack: clear the lock with `nimctl gatehouse throttle clear <principal-id>` and turn on `challenge_on_new_network` for them, so further attempts from unknown networks meet a CAPTCHA and stop counting.
- Mistyping: let the lock run out, or send the reset link; a completed reset clears it.

Never tell a requester whether an address exists.
