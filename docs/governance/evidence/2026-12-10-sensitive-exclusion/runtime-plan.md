# Accepted exclusion policy: isolated runtime verification

Prepared before launch on 2026-12-10. This verifies the selected candidate;
it is not a production release or independent human approval.

Project `ops-ghv-l03-sensitive-runtime` starts only Redis, PostgreSQL, gateway,
scorer and decider. Gateway binds 127.0.0.1:8403. No load generator, no fault,
no database erasure, no baseline replacement. Python image must resolve to
`sha256:59f1855ae7daeea7d6f80f8dac1a0e35ad6e1bec2e53481868d6c2d786d2034d`.
Existing project containers/volumes or occupied gateway port stop preflight.

For each model at levels 1 and 3, submit a high-score and low-score pair
through the gateway. Within each pair, only the three audit-only answers
change. Compare actual PostgreSQL decisions, probability, reasons and model
version; require separate 17-input/3-audit-field groups. Require an approval
and a non-approval at each level, and nonempty reasons for the latter.
Require strict scorer and batch APIs to reject missing/extra scoring fields.
Check nonempty approved-loan book entries contain exactly 17 inputs and run
one batch pass at each level. Verify the real audit chain and audit reader.

Level 3 is bounded at 60 seconds by a watchdog; finally always restores 1.
No matured-loan or SLO attainment claim follows from eight manual cases.
Raw receipts remain external; only aggregate results and hashes enter the
group repository. Preserve the PostgreSQL volume and return to level 1.
