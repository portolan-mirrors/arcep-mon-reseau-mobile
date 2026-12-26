# Grade: A (pass 1, local tree with sync tooling, --registry-submission)

Lowest areas were B (honesty drift, access, concision); five of the other seven areas are A, which raises the grade to A. A+ withheld: seven coverage recipes did not run in the grader.

| Area | Grade | Reason |
|---|---|---|
| Machine contract | A | rashid 0/0; all columns described |
| Honesty | B | hand-written counts and vintages (F2-F4) |
| Documentation | A | full README and AGENTS.md at every level |
| Access | B | 7 of 39 blocks unparsed by runner (F1) |
| Visuals | A | 11 thumbnails viewed; per-technology palettes |
| Organization | A | one collection per ARCEP file family |
| Maintenance | A | current updated, via links, contact, daily sync |
| Concision | B | coverage guides near-duplicate (F5) |

A requirements: all met (registry waived). A+: `experience` not met.

Findings and fixes: see report.json F1-F6 (all minor). Unverified: legend checks need the data, which is in the bucket (verified by tests/test_layout.py instead); the 23 "broken" local links are data files that live in the bucket and return 206 there.
