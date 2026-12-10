# Judging service: evidence-check correction (service.patch)

- Base: https://github.com/identity-md-launches/launch-3719-complete-imd-christmas-tree
  at commit `616dca746d690485904a932d4ad28117bcfbb780` (checked with `git rev-parse HEAD`).
- Patch: `service.patch`, sha256 `6625558d15c7405a072ce0c23d95ac676c5e73aa4377ffd2949c00c9b4746fe1`.
- Touches only backend code and tests: `service/src/{chain,evidence,judging}.mjs`,
  `service/test/fake-imd.mjs`, new `service/test/evidence-checks.test.mjs`.

## Apply and test

```sh
git checkout 616dca746d690485904a932d4ad28117bcfbb780
git apply --check service.patch && git apply service.patch
(cd service && npm ci && node --test test/evidence-checks.test.mjs && node --test test/service.test.mjs)
node --test judging/aggregate/aggregate.test.mjs judging/protocol/protocol.test.mjs   # from repo root
```

Observed on a second clean checkout with Node v24.21.0: 9/9 new, 20/20 service, 29/29 judging.

## What changes

Chain evidence (`chain.mjs`):
- A single finality quorum is used throughout. `cutoffHeaders` now walks parent hashes from the finalized
  anchor down to the first block at or after the cutoff, so the pair is shown to be on the finalized branch
  even when the tip is several blocks ahead. The walk stops at `config.maxAncestryBlocks` (default 256);
  past that it fails `ancestry_unavailable` (503).
- `snapshot` compares the count and commitments at both pins **before** it classifies zero. `no_entries`
  is returned only when both pins read zero, `wishesHash` is the zero word, the rebuilt logs are empty, and
  the pins are still canonical. Any other combination fails `state_changed` or `snapshot_mismatch`. A
  non-zero count must equal the number of rebuilt purchases.
- `purchases` reads logs from the finality quorum. It rejects logs outside the requested range
  (`logs_out_of_range`) and logs whose block hash differs from the quorum's canonical header
  (`log_not_canonical`). Each transaction needs a receipt the quorum agrees on: status 1, same block, and
  containing that exact log (`tx_not_included`). The split-range fallback is capped by
  `config.maxLogRequests` (default 2000, then `rpc_unavailable`). Each paid wish keeps a
  `wishCommitment = keccak256(raw wish bytes)` and its `blockHash`.
- `assertCanonical` re-reads both pins and the finalized anchor, checks the pins are still adjacent, and
  re-reads the pinned `wishCount`/`wishesHash`. `snapshot` calls it after rebuilding.
  `judging.request` calls it before it returns the unsigned owner `startAttempt` proposal.

Panel verification (`evidence.mjs` `checkSeparation`, `judging.mjs` `settlement`):
- The signed `requestId`/`panelJobId` must equal the authenticated stored oracle request and panel job.
  The public record must name the same request (and job, when it lists one) and be `attested`.
- The 50 judges must be complete, with 50 distinct seats and 50 distinct historical agents.
- **Assigned seats** (the full roster) must equal the signed `panelSize`, be distinct, and each name an
  `agentId`. **Participants** (`ok === true`) must be distinct agents, with
  count >= `quorum` and >= `agreed`. An early documented quorum (fewer participants than seats) verifies
  when this evidence holds.
- Any judge seat or judge agent among the assigned seats raises `panel_overlap` (refused).
- If completeness, participation/agreement or identity cannot be proved, the result is
  `{status:'pending', code}` and no settlement is simulated or shown. The attestation signature/failure
  gates in `verifyAttestation` are unchanged and still run first.

## Still blocking production
- IMD documents no acceptance-time judge identity source (`NO_PROVENANCE_SOURCE`), so rankings stay pending.
- The roster field `agentId` and participation flag `ok` follow the shape this release's fake uses; whether
  the live `GET /oracle/requests/{id}` returns per-seat historical agent IDs is unverified. Without them the
  panel stays pending by design.
- There is no documented way to exclude judges from an oracle panel; overlap is only detected afterwards.
- The fork test (`IMD_FORK=1`) was not run because it needs mainnet RPC. Sales stay closed.
