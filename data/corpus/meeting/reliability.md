# Release readiness after the upload incident

Date: 2025-06-17 (UTC)

15:00 Cole (Operations): The 30-day snapshot has 25,000 eligible API requests with 20 failures. We have five more failures available. Can we ship the new export filters?

15:01 Jo (Web): The API looks fine, but several customers told us their reports took half an hour. Did that show up anywhere?

15:02 Uma (Storage): Yes. Of 1,200 jobs whose deadlines fell in the window, 13 missed ten minutes. All 13 eventually finished. The dashboard used to count those as successes.

15:04 Cole: At 99 percent we can miss 12. We're one over. Hold the filter release. The upload fix can proceed with my approval as on-call lead.

15:05 Eli (API): I'll put both indicators on the release checklist. An accepted request tells us nothing about whether the file arrived on time.
