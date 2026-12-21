# API load test debrief

Date: 2025-06-03 (UTC)

10:00 Mira (Compute): At 80 requests per second per replica, p95 latency jumped to 530 milliseconds. At 60 it stayed under 250. Let's use 60 for planning.

10:02 Eli (API): The last run hit 420 requests per second. I saw seven replicas total, four in one zone and three in the other. Is that the intended distribution?

10:03 Mira: Yes. We also tested scaling on the most recent minute alone. The pool shrank during a short lull and had to start new containers for the second burst. We'll use the highest of the last three minutes.

10:05 Cole (Operations): Why stop at 32? We have compute quota for 50.

10:06 Eli: Each replica maintains a catalog connection pool. Beyond 32 we risk starving the reporting service of connections. I'll arrange a shared database load test before we revisit the cap.
