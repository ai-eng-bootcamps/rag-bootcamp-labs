# Almanac: snapshot retention by SKU

How far back snapshots go depends on the entitlement: F0 keeps 60 days, P1 and T2 keep everything.

The edge case is a drop from a paid SKU to F0, by choice or through a dunning lapse. The next retention sweep applies the F0 horizon and purges snapshots older than 60 days for every note the principal owns. This is permanent. Paying again later does not bring them back, since the entitlement governs what is kept from now on, not what can be recreated.

A warning is shown in the client and sent by mail seven days before a paid term ends. Dunning lapses come with three notices.

If a principal lapsed by accident and gets in touch quickly, look at when the sweep last ran: `nimctl almanac sweep status`. If it has not yet run for them, `nimctl almanac sweep hold <principal-id> --days 7` buys time for the payment to go through.
