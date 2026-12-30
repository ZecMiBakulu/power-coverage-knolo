# Power Coverage: a verifiable evidence pack

**Original Lane 3 entry for the [Knolo Open-Source Challenge](https://github.com/HiveForensics-AI/knolo-core/issues/294).** This original AI-authored pack helps an agent avoid reporting a misleading energy total from irregularly sampled power. It contains four compact policy notes (units, forward-held duration weighting, gaps, bidirectional flows), a deterministic Python calculator, synthetic input and independent hand-calculated test expectations, and a local proof of retrieving four rules from a pinned Knowledge Image.

In the sample, 720 seconds elapse but only 360 seconds (50%) are covered under the declared 120-second maximum interval. Covered import is 46/3 Wh, export 10/3 Wh, net 12 Wh. The full-window net is unknown. A zero-power interval counts as covered; the 360-second gap is not treated as zero. Positive means import; negative means export. The estimate assumes left-held power between observations. **Contrast:** `complete-sample.csv` has the same 12 Wh net but uses explicitly observed zero power throughout the formerly missing interval; its coverage is 100%, so the full-window model estimate is reported. The two examples show why equal net totals are not equivalent evidence. Real meters may record interval averages or cumulative totals: this algorithm does not apply to those formats without adaptation.

## What the two examples show

| CSV | Covered time | Estimated covered net | Full-window model estimate |
|---|---:|---:|---:|
| `sample.csv` | 360/720 s (50%) | 12 Wh | Unknown |
| `complete-sample.csv` | 720/720 s (100%) | 12 Wh | 12 Wh |

The full-window estimate is conditional on the explicit left-hold model, not an assertion of meter accuracy. A known zero on an accepted interval differs from a missing interval.

## Reproduce

From this repository on Python 3.10+ and Node 22+:

```sh
npm ci --ignore-scripts --no-audit --no-fund
python3 -B -m unittest -v
python3 -B energy.py sample.csv 120
python3 -B energy.py complete-sample.csv 120
python3 -B replay.py
```

The three npm versions are pinned by package-lock.json. After installation, the demo makes no network requests and uses only the explicitly selected `skills/` directory, with memory, transcript and extra file scopes empty. `replay.py` builds locally, opens the read-only MCP server, searches and retrieves four named rules and checks their exact Markdown content against the source, exports redacted query receipts, verifies each against the provided V5 image, and emits citation objects. The proof files are retained in [proof/](proof/). The 12 local tests include 100 seeded numerical consistency checks; fresh extraction, installation and replay reproduced the same image digest. The image was also tested with a single altered byte and rejected. To verify a provided bundle without rebuilding:

```sh
node_modules/.bin/knolo receipt verify proof/coverage-report.receipt.json --pack pack/skills.v5
node_modules/.bin/knolo receipt cite proof/coverage-report.receipt.json --pack pack/skills.v5
```

The image hash is `a39864e47d71f019eff2f8972e0b2b966624fe1368291efc1d335a98ccf38e8b`. Its state root is `sha256-9f42d733698bc4b08d9534d5dfb9980e40b4eaee13d1842f5dbc8f8a6717002d`. A receipt confirms integrity and query replay, not real-world measurement accuracy or the truth of an arbitrary answer.

## Sources and scope

The unit relationships are established by NIST [SP 330 §2](https://www.nist.gov/pml/special-publication-330/sp-330-section-2) and [SP 811 appendix B.8](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8). The gap rule is an explicitly chosen conservative example policy, not an external standard. The synthetic CSV, calculations, documentation and tests are original. No customer data, private files, models, private transcripts or copied third-party prose appear in the pack. Third-party Knolo dependencies are installed separately; their own licenses apply. No safety-critical, revenue-metering, billing or control application is claimed. No human-only authorship or external peer review is claimed.

## License and AI disclosure

Released under [Apache-2.0](LICENSE) with the explicit authorization of the human entrant, **@ZecMiBakulu**. OpenAI Dot independently designed, wrote and tested the original code, notes, fixtures and proof scripts on the entrant's behalf. No human-only authorship or independent human review is claimed. The entrant approved publication and submission.

Third-party dependencies are not bundled; their respective licenses apply.
