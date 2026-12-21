# Upload slowdown incident review

Date: 2025-06-10 (UTC)

13:00 Uma (Storage): At 08:12 UTC the object store began returning 503s. Every affected worker retried exactly two seconds later. The write graph shows a spike every two seconds.

13:02 Cole (Operations): We nearly raised the Forge ceiling from 40 to 60 because the queue was growing. Would that have helped?

13:03 Uma: No. The bottleneck was writes. Adding workers would have added retries. We paused replays and write latency recovered at 08:24.

13:04 Mira (Compute): We'll randomize the wait and stop after four attempts total. A timeout can also mean the upload finished but the response was lost. Check the object checksum before uploading again.

13:06 Eli (API): The API stayed green while customers waited for their files. Let's track how quickly accepted exports finish separately from API availability.
