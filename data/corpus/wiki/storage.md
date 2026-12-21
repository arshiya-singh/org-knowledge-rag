# Archive storage and retention

Updated: 2025-05-22

Forge workers upload completed ZIP archives to the private object bucket `northstar-exports-eu` in eu-west-1. Keys use `reports/{org_id}/{report_id}.zip`. The catalog stores the object key, not a signed URL. The worker identity can upload objects; the download service signs reads only after the API authorizes a request.

## Download links

Signed GET URLs expire 300 seconds after issuance. Treat them as bearer credentials. Do not record them in analytics, tickets or logs. For an expired link, request a new one through the API so the caller's current membership is checked again. A new link does not extend object retention.

## Lifecycle

An archive becomes eligible for deletion 30 days after upload, measured in UTC. The nightly cleanup job runs at 02:00 UTC, so eligibility is not an exact deletion timestamp. The API stops issuing links at the eligibility boundary even if the object is still present. Regenerate the report if the archive has aged out.

Incomplete multipart uploads are aborted after 24 hours by a separate rule. That rule does not delete completed archives.
