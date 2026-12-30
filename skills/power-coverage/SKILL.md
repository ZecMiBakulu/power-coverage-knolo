---
name: power-coverage
description: Audit sampled power series before reporting estimated energy; track covered time, signed flows and uncertainty.
---
# Power coverage: energy from sampled power
Use these rules for non-safety-critical analytics on explicitly forward-held power readings. A reading alone does not measure an interval. Treat readings as a model; report the assumption and uncovered duration.
For a stated maximum gap, accept consecutive timestamps only if the duration is positive and no longer than the limit. Use the reading at the left boundary for the accepted interval. Do not extrapolate before the first or after the last sample. Reject ambiguous units, duplicate timestamps, non-finite readings and unordered input instead of silently repairing them.
Source for the unit relation: NIST SP 330 section 2, https://www.nist.gov/pml/special-publication-330/sp-330-section-2; NIST SP 811 appendix B.8, https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8.
