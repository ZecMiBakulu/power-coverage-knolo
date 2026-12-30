---
name: coverage-report
description: Report incomplete elapsed-time coverage and distinguish unknown gaps from measured zero-power.
---
# Coverage and gaps
For a window bounded by the first and last timestamps, total duration is their difference. Declare a maximum acceptable interval length before inspection. If a pair exceeds this threshold, count its entire duration as uncovered, not as zero and not as known energy. Do not extend the preceding power through the gap. A known zero on an accepted interval contributes zero energy but contributes covered time.
Output covered seconds, uncovered seconds, coverage fraction, all excluded intervals, and estimated energy over accepted intervals. If any interval is excluded, the full-window total is unknown; do not present partial energy as the total or normalize it to 100 percent coverage without clearly stating a separately justified model. With fewer than two samples, the window has no duration and coverage is undefined. This is a conservative example policy, not a sensor or billing standard.
