---
name: signed-flows
description: Keep bidirectional power estimates separate and report signed net energy without cancellation hiding throughput.
---
# Distinguish direction
Require the measurement's sign convention. In the example we define positive as import and negative as export; other meters may reverse it. Integrate positive left-held samples and the magnitudes of negative left-held samples separately. Net estimated import equals gross import minus gross export; gross throughput equals their sum. Equal import and export are not zero activity. Negative power is not a missing value.
This is a numerical estimate over covered time, not an invoice, meter calibration, or electrical safety evaluation. Do not multiply the net energy by one tariff to infer costs where buy and sell rates differ. The supplied synthetic examples intentionally do not model tariffs or actual meters.
