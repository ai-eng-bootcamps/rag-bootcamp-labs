# Trellis: guest principal cap

A guest is a principal outside the tenant's verified domains who holds at least one grant inside it. Guests take no seat, but they are capped: T2 tenants get five guests per paid seat, with a floor of 25. Adding a grant that would exceed the cap fails with `guest_cap_reached`.

The count is of distinct guest principals, not grants. Fifty grants to one outside address is one guest.

Common confusion: former guests keep counting until their last grant is removed. The admin console has a "Guests" tab sorted by last activity, built for pruning.

Raising the cap is a commercial decision. On-call does not do it. Send the request to the account manager. For a time-boxed need, such as an audit, an account manager can ask for a 30-day uplift, which is applied with `nimctl trellis tenant set-guest-cap <tenant> <n> --expires <date>`.
