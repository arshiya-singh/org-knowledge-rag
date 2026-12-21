# Export project service catalog

The Northstar Export project covers the services below. The last column names a direct dependency, not every downstream service.

| Component | Owning team | Depends on |
| --- | --- | --- |
| Forge | Compute | Object storage |
| Download service | API | Object storage |
| Export API | API | Membership service |
| Web client | Web | Harbor |
| Membership service | Access | Membership database |
| Harbor | Identity | Identity directory |

Forge writes archives. The download service signs reads. A storage write slowdown can delay new exports without disrupting reads of existing files.
