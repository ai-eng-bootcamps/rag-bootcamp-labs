# Ferry: timestamps in Markdown bundles

A Markdown bundle writes one `.md` file per note with a YAML front-matter block: `title`, `created`, `updated`, `tags`, `notebook`.

Things people report as wrong that are intended:

- `created` and `updated` are in UTC with a `Z` suffix, not in the principal's timezone. Tools that ignore the suffix show them shifted by hours.
- The files' own modification times on disk are the time the bundle was built. Zip cannot carry our metadata reliably across platforms, so the front matter is the authority.
- For notes that entered through an inbound job, `created` is the date from the source system when the source provided one, and the job date otherwise.

One real defect existed: bundles built between 2026-02-03 and 2026-02-19 wrote `updated` into both fields. Bundles from that period should be regenerated.

`--local-time` on the bundle command writes offsets in the principal's profile timezone instead.
