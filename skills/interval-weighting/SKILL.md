---
name: interval-weighting
description: Integrate a forward-held power estimate with irregular observation intervals; avoid averaging samples.
---
# Interval weighting
Each accepted pair of consecutive timestamps defines a duration in seconds. Multiply the first power reading in watts by that duration to obtain joules; divide by 3600 for watt-hours. Convert kW to W by multiplying by 1000 before multiplying by seconds. Do not add power readings to obtain energy.
The arithmetic average of readings is not a time-weighted average when their durations differ. Example: 600 W for 60 s and 100 W for 120 s total 48000 J, or 13 1/3 Wh. The end reading has no duration unless another timestamp exists. Report the forward-hold assumption; if the samples are instantaneous and interval behavior is unknown, the result is only an estimate.
NIST units: https://www.nist.gov/pml/special-publication-330/sp-330-section-2 and https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8.
