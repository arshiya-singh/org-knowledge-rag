# Queue sizing review

Date: 2025-05-08 (UTC)

09:00 Mira (Compute): Monday's batch hit the 24-worker ceiling for 19 minutes. CPU averaged 38 percent. Most of the time went into fetching report inputs.

09:02 Cole (Operations): Would a 60 percent CPU target have noticed that?

09:02 Mira: No. I replayed the queue trace instead. Counting one worker per eight ready jobs cleared the spike, but only if we counted the workers already busy separately.

09:04 Uma (Storage): Can we cap it at 40? The upload test stayed flat through 40 concurrent writers. At 48, write latency doubled.

09:05 Cole: Agreed. I'll deploy the 40-worker limit tomorrow. Keep two warm overnight and hold scale-in for five minutes so we don't churn between batches.

09:06 Mira: I'll update the runbook after the rollout. Let's page on sustained queue age rather than on reaching the cap.
