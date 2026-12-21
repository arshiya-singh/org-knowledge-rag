# Export worker autoscaling

Updated: 2025-05-12

The Northstar export service turns customer reports into downloadable archives. The API puts a job on the `report-builds` queue. A pool of container workers called `forge` runs in two availability zones in eu-west-1. Each worker reserves 2 vCPUs and 4 GiB of memory and processes one job at a time.

## Scaling policy

Every 30 seconds the controller reads the number of ready jobs and the number of busy workers. Keep the busy workers, then request one extra worker per eight ready jobs, rounding up. Clamp the desired count to 2–40. The previous ceiling of 24 was retired on May 9. CPU utilization is a dashboard metric, not a scaling input.

Scale out immediately. For scale-in, take the highest desired count from the last five minutes. Drain idle workers first. The five-minute window is enforced by the deployment controller, not by the sizing function.

## When exports stall

Page Compute Operations if the oldest ready job exceeds 180 seconds for ten consecutive minutes. Check the worker count and the object store's write latency before raising the ceiling. If workers are waiting on uploads, adding more workers can make the backlog worse.
