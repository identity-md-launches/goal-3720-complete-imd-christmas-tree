# services/

Node server-side workspace for IMD Christmas Tree V3 (Ethereum mainnet, chain 1,
contract `0xfe324945bf6dd21f293cfadeabf2515a76874055`). This wave lays down the
scaffold only; later waves add the modules below. Nothing here sends transactions,
pays for requests or holds keys.

## Requirements

- Node.js >= 22 (`engines`), ES modules (`"type": "module"`).
- One runtime dependency: `viem` pinned to `2.58.10`, the same pin as the site's `web/`.
- No other dependencies; tests use the built-in `node:test` runner.

```sh
npm ci      # install exactly what package-lock.json records
npm test    # node --test
```

`node_modules/` is an install artifact and must never be committed.

## Layout (folders to come)

| Folder    | Purpose |
|-----------|---------|
| `chain/`  | Finalized cutoff snapshot adapter: reads the contract at a finalized block after the cutoff (2027-01-01 00:00 UTC), reconstructs every paid entry (one purchased ornament = one nonempty paid wish), checks canonical block hashes against reorgs, and emits commitments plus an anonymized projection bound to chain / contract / round / attempt / goal / rules. |
| `imd/`    | Paid-request client for the IMD service: quote, payment, submission, status and results using only documented interfaces; durable payment reconciliation, idempotent request keys, full UTF-8 envelope size validation, no duplicate charges or unsafe retries. Fees are shown before requester approval. |
| `oracle/` | Attestation checks: verifies the oracle verification panel (kept separate from the 50 judges), supported signer and renewal, and validates signed results before any simulated settlement. |
| `judging/`| The 50-task judging run and ranking: each judge scores every wish (sincerity 40 / originality 30 / positive impact 30), scores are averaged, ties broken by wish ID, wishes treated as untrusted data; produces reproducible rankings and evidence with artifact hashes. |
| `server/` | HTTP entry point exposing status/results to the site; derives status from live state and reports unavailable rather than zero on failed reads. |

`smoke.test.mjs` checks that viem loads and that `keccak256`, `hashTypedData` and
`recoverTypedDataAddress` behave on a fixed vector built inside the test.

## Operations

Not documented yet; later waves document hosting and operations for each service.
Owner actions (V3 start/bind, settlement) always require the owner's wallet signature
and are never performed by these services.
