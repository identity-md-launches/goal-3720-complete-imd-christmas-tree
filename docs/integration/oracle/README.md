# IMD oracle interface for Christmas Tree V3

The live capabilities admit a 75-seat panel with quorum 50 at the published size limits. The service publishes an EOA signer whose v2 typed data matches the pinned V3 library. Production readiness remains open because the exact request has not been admitted and signer continuity and authenticated terminal failure remain unresolved. [Capabilities][caps] · [Attester][list] · [Live v2 attestation][att] · [V3 digest][digest] · [V3 settlement][settle]

## Request body

Send this body as `input` for action `oracle.request`. Each service field and bound below comes from REF’s **Ask the oracle** field table. The V3 values come from S16’s `questionDocument`, `questionParts` and `oracleRequest`. [Oracle body][body] · [V3 question and settlement][settle] · [S16 request builder][terms]

| Field | Service format and limit | Christmas Tree V3 |
| --- | --- | --- |
| `v` | Required, literal `1` | `1` |
| `question` | Required, 1–2,000 characters | Exact frozen S16 question |
| `chainId` | Required, positive integer with configured RPC | `1` |
| `window` | Required, `{hours}` (1–720) or `{fromBlock,toBlock}` | Absolute block integers, ordered and represented as safe JSON integers by the S16 builder |
| `answerType` | Required, one of `bool`, `address`, `bytes32`, `uint256`, `address[]`, `bytes32[]` | `bytes32[]` |
| `evidence` | `chain` by default, or `panel` for off-chain evidence and panel consensus | Explicit `panel` |
| `head` | 1–32 leading entries must agree for a list | `K = min(10,N)`, with a positive count of paid wishes |
| `definitions` | Map, keys 1–64 characters, values 1–512 characters | Generated `binding` plus the sorted frozen definitions. S16 allows up to 16 frozen definitions in addition to `binding` |
| `panelSize` | Required, 2 through the live maximum, one member per seat. The short check alone enforces the advertised minimum of 5 | 75 by default |
| `quorum` | Required, matching answers, 2 through `panelSize`. Quote can refuse `quorum_unreachable` if quorum exceeds the seats that took work in the preceding 24 hours | 50 by default |
| `consumer` | `{chainId,verifyingContract}`, sets the EIP-712 domain | `{chainId:1,verifyingContract:"0xfe324945bf6dd21f293cfadeabf2515a76874055"}` |
| `validForSeconds` | Required, 60–2,592,000 seconds after signing | 86,400 |
| `guards` | `allow` allows 1–256 addresses or bytes32 values, `deny` excludes 1–1,024. `mustHaveCode` is boolean for address answers. `min` and `max` are decimal strings for uint256. `sources` takes 1–32 URL prefixes of at most 512 characters each and `minSources` takes 1–32 distinct hosts | Omitted by S16 |
| `toleranceBps` | 0–10,000 for matching uint256 answers | Omitted by S16 |
| `allowAmbiguous` | Boolean for bypassing the wording screen and the panel `not_answerable` screen | Omitted by S16 |

`POST /requests/check` takes the shorter body (`question`, `panelSize`, optionally `answerType`, `evidence`, `chainId`, `toleranceBps`, `head`). It fills in a rounded-up 70% quorum, 86,400 seconds of validity and a 24-hour window. The complete quote is the validation route for the exact body. [Oracle body][body] · [OpenAPI, `paths["/requests/quote"].post`][schema]

**Panel capacity.** Live `limits["oracle.request"].minPanelSize=5` and `maxPanelSize=100`. The service’s quorum rule admits 50 within a 75-seat panel, and V3 requires thresholds of at least 50 for `panelSize`, `quorum` and `agreed`, plus `agreed >= quorum` and strictly more than half the signed panel. `agreed` is a result field. The sampled chain-evidence response reports `message.panelSize=100`, `quorum=67` and `agreed=67`. That observation establishes a signed panel of that scale. Current seating for the Tree depends on the quote’s reachability check, and the 50 original Goal judges are separate from this verification panel. [Capabilities][caps] · [Oracle body][body] · [Live v2 attestation][att] · [S16 panel and judge definitions][terms] · [V3 terms][setup] · [V3 settlement][settle]

**Window and question hash.** REF requires `toBlock` at least five blocks behind head. A relative window closes five blocks behind head and is resolved at quote time. For intake, depth is evaluated when the plane reads the ask. The Tree uses an absolute window and separately requires the last finalized Ethereum block before cutoff and its finalized successor at or after cutoff as snapshot evidence. The signed `questionHash` is Keccak-256 of compact sorted JSON with `answerType`, `chainId`, `definitions` if present, `evidence` for panel, `head` for list answers, `question`, `v` and the pinned `window`. Use the canonical ASCII text and lowercase address/hash convention in the binding reference. V3 recomputes this document using the attested bounds and requires `fromBlock <= toBlock < block.number`. The live pinned window exposes `window.toBlockHash`. [Oracle body][body] · [Binding an answer][binding] · [S16 snapshot and question rules][terms] · [V3 settlement][settle] · [Live disagree detail][disagree]

## EIP-712 and signer

The documented domain and the live chain-1 sample agree with V3 on field order and types. V3 uses `name: "IdentityMD Oracle"` (string), `version: "2"` (string), `chainId` (uint256, `block.chainid`), and `verifyingContract` (address, `address(this)`). REF takes the last two fields from `consumer`. The sampled domain is chain 1 and names its own consumer. REF describes v1 signatures before 2026-09-30 as using version `"1"` and omitting `panelSize`, `quorum` and `agreed`. V3 uses the v2 type hash. [REF attestation][format] · [Live `domain`][att] · [V3 domain and digest][digest] · [V3 caller][settle]

The primary type is `OracleAttestation`. Each position below matches REF’s type declaration, live `types.OracleAttestation` and S16 `TYPE_HASH`. [REF attestation][format] · [Live typed data][att] · [S16 OracleV2][digest]

| # | Field | REF / live type | S16 type |
| --- | --- | --- | --- |
| 1 | `requestId` | bytes32 | bytes32 |
| 2 | `chainId` | uint256 | uint256 |
| 3 | `questionHash` | bytes32 | bytes32 |
| 4 | `answerType` | uint8 | uint8 |
| 5 | `answer` | bytes | bytes |
| 6 | `figure` | uint256 | uint256 |
| 7 | `fromBlock` | uint64 | uint64 |
| 8 | `toBlock` | uint64 | uint64 |
| 9 | `blockHash` | bytes32 | bytes32 |
| 10 | `panelJobId` | bytes32 | bytes32 |
| 11 | `panelSize` | uint16 | uint16 |
| 12 | `quorum` | uint16 | uint16 |
| 13 | `agreed` | uint16 | uint16 |
| 14 | `issuedAt` | uint64 | uint64 |
| 15 | `expiresAt` | uint64 | uint64 |

REF maps the JSON answer type labels to `bool=0`, `address=1`, `bytes32=2`, `uint256=3`, `address[]=4`, `bytes32[]=5`. The live sample returns a label in `message.answerType`. Encode the numeric value for typed-data verification. REF specifies left-aligned raw 16-byte UUIDs for `requestId` and `panelJobId`, and ABI encoding of the answer value. V3 hashes the answer bytes for EIP-712, uses the `0x1901` prefix, and recovers only 65-byte signatures with low `s` and `v=27/28`. Tree settlement requires an ABI-encoded `bytes32[]` of exactly K words. [REF attestation][format] · [Live `message`][att] · [V3 digest and recovery][digest] · [V3 settlement][settle]

**Published signer, observed 2026-12-10.** `0x5598aa9146215bc13eb26f2c692ad1461fd32982` appears as the top-level `attester` on the public request list and as `signer` on the sampled v2 attestation. Local EIP-712 verification recovered that address from the sample. The capabilities field `onchain.quoteSigner` identifies a separate Intake quote role. `signer.json` marks the published attester as supported for the v2 EOA signature format. V3 commits the signer in its judging terms and freezes configuration when sales open. [Live `attester`][list] · [Live `signer` and `signature`][att] · [Capabilities][caps] · [V3 terms and sales freeze][setup]

**Attestation expiry.** `validForSeconds` is measured from signing. The sample has `issuedAt=1796886879` and `expiresAt=1796973279`, a span of 86,400 seconds. V3 requires `job.boundAt <= issuedAt <= block.timestamp <= expiresAt` and an unused request ID. [Oracle body][body] · [Live `message`][att] · [V3 settlement][settle]

## Payment and reconciliation

**x402 on Ethereum.** Live `actions[]` for `oracle.request` lists policy `oracle-1` and payment `eip155:1`, `500000000000000000` units at 18 decimals (0.5 IMD), with a 600-second quote TTL. REF specifies client-generated 32-byte hex Bearer tokens, x402 v2 exact Permit2 and server-paid gas. Read the quote’s payment fields before requesting approval. [Capabilities `actions[]`, `authentication`, `payment`][caps] · [Paid API][paid]

1. `POST /requests/quote` with `{requestKey,action,input}`. Check the UTF-8 byte length of the entire JSON envelope against 16 KiB. Save the client-token scope, UUID request key and returned order ID for reconciliation. The same key and input return the saved order (200), a new order returns 201, a key conflict returns 409, oversized requests return 413 and refused input returns 422. Quote creation itself is free. [OpenAPI quote operation][schema] · [Paid API][paid]
2. `POST /requests/:id/submit` with the same Bearer token and no body (or `{}`) for the 402 `PAYMENT-REQUIRED` challenge. Submit the base64 x402 payload in `PAYMENT-SIGNATURE` and JSON `{quoteSignature}` after approval. The same wallet signs the Permit2 payment and the EIP-712 `QuoteApproval` bound to the quote and exact payment payload. [OpenAPI submit operation and `x-imd-quote-approval`][schema] · [Paid API][paid]
3. `GET /requests/:id` returns `status`, `order`, `payment` and `admission` without charging. Poll the same order while payment or admission is pending. A 200 submit returns the saved outcome and a 202 is pending. Inspect payment and admission before acting on a conflict or retry. An expired unpaid quote returns 410. An admitted oracle result carries `requestId`, `jobId`, `statusUrl` and `attestationUrl`. REF documents a public `GET /requests/paid-by/:address` summary for token-loss recovery. [OpenAPI status and submit operations][schema] · [Paid API][paid]

**Chain-1 Intake.** The live `onchain.chains[]` entry for chain 1 lists Intake `0xa43e6f75ee006411f79ac1c84120606c2330de82`, IMD `0xd34a99bc0f67ae1bbd63c660e6d0b0dd03e263b7`, three confirmations, and `actions[].intakePrice=500000000000000000` for `oracle.request`. The action ID is the right-padded bytes32 encoding of `oracle.request@oracle-1`. REF documents an IMD allowance and `request` or `requestWithFailure` with compact action JSON (1–16 KiB), asset, amount and optional callback. The price is pulled in the request transaction. Read progress through `GET /intake/1/:transactionHash`, which returns 404 `unknown_transaction` until seen, then entries including `admission`, `completion` and `delivery`. Intake and oracle request IDs differ. REF documents no Intake refunds, including for a body refused after payment. [Capabilities `onchain.chains[]` and `onchain.readUrl`][caps] · [Onchain intake][intake]

## Public status, members and failure

| Route | Result |
| --- | --- |
| `GET /oracle/requests` | Lists requests and current `attester`. Filters include `status`, `jobId`, `q` and pagination. [REF oracle routes][routes] · [Live list][list] |
| `GET /oracle/counts` | Counts by status. [REF oracle routes][routes] |
| `GET /oracle/requests/:id` | Status, pinned window, `members`, `agreement`, `computed`, `attestation`, `signature`, `signer`, `failure`. Query `members=0` to omit member data, or use the submission hash filter. [REF oracle routes][routes] · [Live disagree detail][disagree] |
| `GET /jobs/:id/submissions` | Panel job submissions include `accepted`, `verdict` and `oracleResult`. Acceptance is verification eligibility. [REF jobs][jobs] |
| `GET /oracle/requests/:id/attestation` | When signed, returns `requestId`, `domain`, `types`, `primaryType`, `message`, `signature`, `signer`, `attestedAt`. Otherwise 404 `not_attested`. [REF oracle routes][routes] · [Live attestation][att] · [Live unsigned response][unsigned] |

REF lists `assessing`, `reproducing`, `attested`, `disagreed`, `blocked`, `mismatch`, `refused` and `failed`. Payment buys the question and panel. In the observed disagreement, `status="disagreed"`, `failure` reports two of three required answers agreed, and `attestation`, `signature`, `signer` and `attestedAt` are null. The attestation endpoint returns 404 `not_attested` with detail indicating disagreement. [REF oracle routes and statuses][routes] · [Oracle body][body] · [Live disagree detail][disagree] · [Live unsigned response][unsigned]

Intake completion distinguishes status 0 (result), 1 (refused) and 2 (no result, including disagreement). The documented failure callback passes `requestId,status,reason,agreed,answered,signature` with an empty signature today. Without a failure callback, the completion event carries the outcome. V3’s void path requires a valid signed OracleAttestation containing K all-ones words for the bound question. A disagreement status or unsigned Intake failure cannot satisfy it. S16’s oracle question reserves the all-ones answer for independently verified irreversible failure of the underlying judging attempt. [Intake callback statuses][intake] · [V3 settlement][settle] · [S16 oracle question and failure definition][terms]

## Missing or unsupported capabilities

- **Signer continuity** — signer rotation policy, notice period, key expiry, renewal and overlap are **not documented**. The public `attester` field publishes a current address. The pinned V3 signer cannot be replaced after sales open through its configuration function. [REF oracle routes][routes] · [Live `attester`][list] · [V3 sales freeze][setup]
- **Attestation renewal** — a refresh or re-sign route after `expiresAt`, guarantees for reissuing an answer, and an expiry-specific read response are **not documented**. V3 rejects expired signatures. [REF oracle routes and attestation][routes] · [V3 settlement][settle]
- **Authenticated service failure** — a signed HTTP failure and automatic conversion of disagreement, refusal or no response into a signed V3 void answer are **not documented**. Signed Intake failure is **not supported** by the documented callback. Admission of the S16 question and issuance of its all-ones verdict remain untested. [REF oracle routes][routes] · [Onchain intake][intake] · [S16 failure definition][terms] · [Live unsigned response][unsigned]
- **Admission and liveness** — guaranteed seating of 75, availability of 50 matching panel answers for this question, and a completion deadline for an unanswered request are **not documented**. This record uses existing public responses and opens no order. The exact Tree question's screening and its consumer-bound `bytes32[]` attestation have no live rehearsal here. [Capabilities][caps] · [Oracle body][body] · [REF oracle routes][routes]
- **Unspecified request limits** — a service-wide cap on the number of definition entries, a maximum absolute block span and a general bound on full list length apart from `head` are **not documented** in the oracle body table or the OpenAPI quote schema. [Oracle body][body] · [OpenAPI quote operation][schema]

[caps]: https://api.imd.fun/requests/capabilities
[schema]: https://api.imd.fun/openapi.json
[body]: https://imd.fun/docs/api/#oracle-body
[format]: https://imd.fun/docs/api/#oracle-the-attestation
[routes]: https://imd.fun/docs/api/#oracle
[binding]: https://imd.fun/docs/api/#intake-binding-an-answer-to-its-request
[intake]: https://imd.fun/docs/api/#intake
[paid]: https://imd.fun/docs/api/#paid
[jobs]: https://imd.fun/docs/api/#jobs
[list]: https://api.imd.fun/oracle/requests?limit=1
[att]: https://api.imd.fun/oracle/requests/c8314f69-832b-4985-9624-542e72c51324/attestation
[disagree]: https://api.imd.fun/oracle/requests/988fb087-719b-4edd-9922-df1011a2972e?members=0
[unsigned]: https://api.imd.fun/oracle/requests/988fb087-719b-4edd-9922-df1011a2972e/attestation
[digest]: https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/src/v3/OracleV2.sol#L4-L54
[setup]: https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/src/ImdChristmasTreeV3.sol#L127-L174
[settle]: https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/src/ImdChristmasTreeV3.sol#L280-L378
[terms]: https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/judging/protocol/terms.mjs#L32-L171
