# Ferry: embeds lost during an inbound job

When Ferry converts a source note, each embedded resource is uploaded to Magpie and the reference in the body is rewritten to the new blob id. If the upload of a resource fails, Ferry keeps the note and replaces the embed with a placeholder block. The job still ends as `completed_with_warnings`.

Typical failures:

- The resource exceeds the 200 MB blob ceiling.
- The principal's quota ran out partway through the job. Every embed after that point is dropped.
- ENEX resources whose hash does not match the reference in the body, which is a known defect of one exporter version.

The warnings file lists each note and the reason: `nimctl ferry job warnings <job-id>`.

After freeing quota, do not run the whole job again. Use `nimctl ferry job repair <job-id>`, which revisits only the placeholders and needs the original upload, which we keep for 14 days.
