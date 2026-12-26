# Almanac: legal hold

A legal hold suspends destruction for a tenant or for named principals. While it is active the retention sweep skips their tombstones and snapshots, account deletion requests are queued instead of executed, and Magpie's orphan sweep leaves their blobs alone.

Holds are placed only on written instruction from our legal team, who receive the preservation notice from the customer or from a court. On-call never places or lifts one on a customer's word.

`nimctl almanac hold place --tenant <tenant> --matter <ref>`
`nimctl almanac hold list`

Side effects to expect: tombstoned notes remain in storage and keep counting toward the blob quota, and Lantern must be reconciled so that tombstoned titles do not show in results.

Lifting a hold does not purge anything immediately. The next sweep applies normal retention, so material older than 30 days goes that night. Tell legal before lifting.
