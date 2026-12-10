# IMD paid-request interface: `goal.start` (fixed, 50 items) and `oracle.request`

This file specifies the quote → challenge → payment → status → results interface that the
Christmas Tree judging service uses to buy one fixed 50-item goal (the 50 judges) and
`oracle.request` questions (the verification panel). It records only what the IMD service
reference (REF) and live public responses show. `limits.json` next to this file holds the numeric limits.

## Sources and citation keys

| Key | Source | Fetched 2026-12-10 11:54 UTC, sha256 |
| --- | --- | --- |
| `L<n>` | `https://imd.fun/docs/llms.txt`, line *n* | `6720cf5a783a5e71ed6a40c65ba9e82d5dc4dcf2c191f35c0fbcdef2001e87cf` |
| `O:<pointer>` | `https://api.imd.fun/openapi.json` (OpenAPI 3.1.0, info.version 1.0.0) | `9b04c386ad9529e2d80681d3c8581d0223e5184748cf49ec04eeb90af5056377` |
| `C:<field>` | `GET https://api.imd.fun/requests/capabilities` | `848b7477866f8f7076861ac6ca90df6282e3f39e28ef21311c104d93f28ede99` |
| `P:<probe>` | Live read-only probes run on 2026-12-10 against control plane commit `0cfba5c2…` (`GET /version`). Probes used only `POST /requests/check` (free, holds no price) or sent paid routes **no** token / a random token, so no order was opened. | — |

S16/S17 (the V3 contracts and the site) do not describe the paid API. No statement below relies on them.

## 1. Base URL, auth and the request token

- Base URL `https://api.imd.fun` (O:`servers[0].url`, L2583). Bodies are `Content-Type: application/json` (L2597).
- Routes and auth (L503–514, O:`paths`):

| Route | Method | Auth | Purpose |
| --- | --- | --- | --- |
| `/requests/capabilities` | GET | public (`security: []`) | live actions, prices, limits, token format (O:`paths./requests/capabilities`, L508) |
| `/openapi.json` | GET | public | discovery, creates nothing (L507) |
| `/requests/check` | POST | public | `{action,input}` → what a quote would say; no token, no price held (L509) |
| `/requests/quote` | POST | request token | validate and save a priced order (L511, O:`quotePaidRequest`) |
| `/requests/{id}/submit` | POST | request token | get the 402 challenge, or pay (L512, O:`submitPaidRequest`) |
| `/requests/{id}` | GET | request token | saved payment and admission status; never charges (L513, O:`getPaidRequest`) |
| `/requests/paid-by/{address}` | GET | public | every order a wallet paid or tried to pay for, newest first, at most 100 (L514) |

- **Getting the token:** the client makes it. It is a random 32-byte secret, hex-encoded to 64 characters; no operator credential or registration exists (C:`authentication` = `{scheme:"Bearer", tokenBytes:32, encoding:"hex", creator:"client"}`; O:`components.securitySchemes.requestToken`; L2689). The documented command is `openssl rand -hex 32`, with the note "keep it; it reads your orders later" (L525).
- **Sending it:** `Authorization: Bearer <64 hex>` on quote, submit and order reads only (L498, L2689). `apiKey` in the OpenAPI is an alias for the same Bearer scheme (O:`components.securitySchemes.requestToken.description`).
- The token identifies orders. Wallet signatures, not the token, authorize payment (L2689). An order read with another token gives `404 order_not_found` (O:`/requests/{id}` 404 "owned by another client token"). P: no token → `401 request_token_required`; a malformed token (`abc`) → `401 request_token_required`; a random valid token on a random id → `404 order_not_found`.
- The token check runs before body checks. P: a 17,000-byte body with no token gave `401`, not `413`.

## 2. Quote: `POST /requests/quote`

Request body: an object with exactly these properties (O:`…/requests/quote.post.requestBody`, `additionalProperties:false`; L518–522):

| Field | Type | Rule |
| --- | --- | --- |
| `action` | string | `"goal.start"` or `"oracle.request"` here (enum in O) |
| `input` | JSON | the goal body (§7) or the oracle body (§8). "The quote validates and pins it before payment" (O) |
| `requestKey` | string | UUID, see §4 |

Responses (O:`…/requests/quote.post.responses`; L511):
- `201 {created:true, order}` for a new order, `200 {created, order}` for a retry with the same key and input. The schema requires `created` (boolean) and `order`.
- `order` (O:`components.schemas.Order`): `id` (uuid), `requestKey`, `status` ∈ `quoted|expired|payment_pending|payment_failed|paid`, `quote`, `inputJson` (string), `createdAt` (string), `paidAt` (string|null).
- `order.quote` (O:`components.schemas.Quote`): `v` (const 1), `id`, `action`, `policyVersion`, `inputHash` (64 lowercase hex), `issuedAt`, `expiresAt` (integers; the L551 example uses Unix seconds), `payment {network, asset, amount, payTo, decimals, scheme:"exact"}`, optional `unitAmount`, `runs`, `payer`, `terms {purchase:"action-admission", resultGuaranteed:false}` and `quoteHash` (64 hex).
- "Sign the returned quote, whose prepared input may differ from the original input" (O:`quotePaidRequest.description`). Quote and order reads also return `onchain`, the plane's signed terms per chain for the Intake's `pay(...)` (L1995). That route is not used here because goals are not sold onchain (L501, L1154).
- Errors: `400`, `401`, `403`, `409`, `413`, `422`, `429`, `503` (O). See §10.

## 3. Quote lifetime

- `quoteTtlSeconds` is `600` for `goal.start` and `oracle.request` (C:`actions[].quoteTtlSeconds`). L711: "Quotes last 600 seconds."
- Existing quotes keep their original terms when capabilities change (O:`/requests/capabilities` 200 description).
- The Permit2 `deadline` must fall before `quote.expiresAt` (L634). "the payment window must end before the quote expires" (L630). An unpaid expired quote gives `410 quote_expired`: "quote again with a new requestKey" (L706, O 410).

## 4. `requestKey`

- Format: a UUID string matching `^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}|00000000-0000-0000-0000-000000000000|ffffffff-ffff-ffff-ffff-ffffffffffff)$` (O:`quote.requestBody.properties.requestKey.pattern`). The docs generate it with `uuidgen | tr 'A-F' 'a-f'`, which is lowercase (L526). "UUID you generate; reuse it to retry the same quote" (L520).
- **Same key + same input:** `200` with the saved order, so no new order is created (L511, O quote 200/201 description).
- **Same key + other input:** `409 request_key_conflict` (L511, L705). Also: "409 … a reused key with a changed body" (L2711), and O 409: "inspect the existing order before retrying".
- After `410 quote_expired`, use a **new** key (L706).
- Rule for this project: generate one fresh UUIDv4 per intended purchase and persist it, with the token, **before** sending the quote. That is how §11 recovery works.

## 5. Challenge and payment: `POST /requests/{id}/submit`

**a. Challenge.** POST with no body or `{}` and no `PAYMENT-SIGNATURE` header → `402` (O:`submitPaidRequest.description`, requestBody `oneOf[0]` `maxProperties:0`; L559):
- header `PAYMENT-REQUIRED`: base64 x402 v2 challenge (O 402 headers).
- JSON `Challenge` (O:`components.schemas.Challenge`) with these required fields: `x402Version` (const 2), `resource` (object), `accepts[]` (≥1; each has `scheme:"exact"`, `network`, `asset`, `amount` as a string of digits in **token atomic units, not decimal or USD**, `payTo`, `maxTimeoutSeconds` (int), optional `extra`), `quote` (Quote), `requesterScopeHash` (string), `resourceUrl` (uri), `input` ("The exact prepared input saved with this quote. Inspect it before signing.").

**b. Pay.** POST again with header `PAYMENT-SIGNATURE: <base64 x402 payload>` (maxLength 12288, O parameter) and body `{"quoteSignature":"0x<130 hex>"}` (O requestBody `oneOf[1]`, L563–564). The payload is written by `encodePaymentSignatureHeader(payment)` from `@x402/core/http`. The docs pin `@x402/core`/`@x402/evm` 2.28.0 and viem (L566–569).
- Responses: `202` payment or admission pending, so poll `GET /requests/{id}`. `200` saved outcome: inspect `status` and `admission.result` (O 200/202, L512). `402 payment_rejected` with `reason` (e.g. `insufficient_funds`) when verification rejects (O 402, L702).
- "Retries reuse the order and never charge twice." (L630). "if the response is lost, send the same bytes again" (L622).
- Wallet requirements: an IMD balance and a Permit2 allowance for IMD. The signer must be an ordinary account or an EIP-7702 account. Contract wallets such as a Safe are not supported (L630). The server's wallet pays gas (L495).
- Payment method (C:`payment`): `x402Version:2`, `scheme:"exact"`, `assetTransferMethod:"permit2"`, `quoteApproval:"EIP-712"`. The same values appear in O:`submitPaidRequest.x-payment-info`.

### 5.1 x402 Permit2 payment payload (signed by the paying wallet)

Parsed strictly. Any unlisted key at any depth → `400 invalid_payment_shape` with `detail` naming the field. A non-empty `extensions` does the same, so drop the SDK's `extensions` (L634, O submit description). Structure (L636–645):

| Field | Value / who produces it |
| --- | --- |
| `x402Version` | `2` |
| `resource` | optional `{url, description, mimeType}`. `resource.url` must be the order's `resourceUrl` (L634) |
| `accepted` | must equal the challenge's `accepts[0]`: `{scheme:"exact", network, asset, amount, payTo, maxTimeoutSeconds, extra:{assetTransferMethod:"permit2"}}` (L634, L639–640) |
| `payload.signature` | the paying wallet's Permit2 signature, made by `ExactEvmScheme(signer)` via `x402Client.createPaymentPayload` (L587–588) |
| `payload.permit2Authorization` | `{from, permitted:{token, amount}, spender, nonce, deadline, witness:{to, validAfter}}`. `deadline` < `quote.expiresAt` (L634, L642–643) |
| `extensions` | optional, must be empty `{}` (L644) |

The documented construction is `payment = JSON.parse(JSON.stringify({...generated, accepted: req}))`, with `extensions` removed (L588–589).

### 5.2 EIP-712 `QuoteApproval` (signed by the same wallet)

Domain `{name:"IdentityMD Paid Action", version:"1", chainId}`, where `chainId` is the number in `quote.payment.network` (`eip155:<id>`). Primary type `QuoteApproval`. It must be signed by the wallet that signs the payment (L647–649, O:`submitPaidRequest.x-imd-quote-approval`). "a standard x402 signature alone is insufficient" (O).

| Field | Type | Value (O `x-imd-quote-approval.message`, L651–662) |
| --- | --- | --- |
| `resource` | string | challenge `resourceUrl` |
| `requesterScopeHash` | bytes32 | `0x` + challenge `requesterScopeHash` |
| `quoteId` | string | `quote.id` |
| `quoteHash` | bytes32 | `0x` + `quote.quoteHash` |
| `paymentHash` | bytes32 | `0x` + SHA-256 of the canonical JSON (keys sorted, no whitespace) of the exact payment sent in `PAYMENT-SIGNATURE` |
| `action` | string | `quote.action` |
| `asset` | address | `quote.payment.asset` |
| `amount` | uint256 | `quote.payment.amount` |
| `payTo` | address | `quote.payment.payTo` |
| `expiresAt` | uint256 | `quote.expiresAt` |

The canonical JSON is "sorted keys, no whitespace, integers only, no undefined" (L574–577). `invalid_quote_approval` "almost always means the payment that was hashed differs, by even one byte" (L664).

**Who signs what:** the client token signs nothing. The paying wallet signs the Permit2 payload and the QuoteApproval (L559, L649). The quote is fixed by the server's `quoteHash`. `0x169b08ea234d7819eeabb246e34d8cd81e32279f` is the "Quote signer" for the Intake's onchain quotes (C:`onchain.quoteSigner`, L2679). The service settles and pays gas (L495). The requester approves the fee by signing both. Per the project rules, the site shows `amount`, `asset`, `payTo`, `runs` and `input` from the challenge before the wallet is asked to sign.

## 6. Status and results: `GET /requests/{id}`

- Response `Status` (O:`components.schemas.Status`): `status` ∈ `quoted|expired|payment_pending|payment_failed|admission_pending|admitted`, `order` (Order), `payment` (object|null: "saved settlement status, including paid and transactionHash; no signed payment payload"), `admission` (object|null).
- "Reading does not charge, query the blockchain or start work" (O). Poll until `admitted`, then follow `admission.result` (L668). Example `payment`: `{status:"confirmed", paid:true, transactionHash}` (L680).
- `admission.result` for **goal.start**: `{kind:"goal", jobId, submissionKey, orchestrated, items, workers, statusUrl, resultUrl}`. `submissionKey` is the order id (L689, L1207). Follow `GET /goals/:id`, `GET /goals/:id/items` and `GET /jobs/:id/result` (L2158–2166). The report is at `/jobs/:id/result` once the goal is written up (L1207).
- `admission.result` for **oracle.request**: `{kind:"oracle", requestId, jobId, statusUrl, attestationUrl}` (L690). `GET /oracle/requests/:id/attestation` gives EIP-712 typed data + signature, or `404 not_attested` until signed (L2187). "Payment buys the question and its panel, not an answer" (L1321).
- `{kind:"refused", problems}` if the catalog changed between quote and payment (L694). Payment buys admission. The result is not guaranteed (O `terms.resultGuaranteed:false`, O info `x-guidance`).

## 7. `goal.start`, fixed goal of 50 items

Input fields (L1135–1147): `objective` (required), `brief` with `{{name}}` placeholders, `items[] {key, vars}`, optional `output {format, maxBytes}`, `merge {groupSize, brief}`, `table`, `writeup {brief, maxBytes}`, `workers`. The order is the key: `submissionKey` is refused (`submission_key_not_taken`), as are `owner` (`owner_not_sold`) and `models` (`models_operator_only`) (L1152). A fixed goal "always buys none" of the other jobs (L1170). Every text is screened at the quote (L1153).

P: a 50-item fixed body (3,448 bytes) checked with `blockers:[]` and `children:{list:[], units:1, researchOnly:true}`, and the note "A goal with its own list of items has no planning agent, so it opens no other jobs". `merge.groupSize` defaulted to 20 and `writeup.maxBytes` to 64000.

## 8. `oracle.request`

Input (L1213–1235): `v:1`, `question`, `chainId`, `window`, `answerType`, `panelSize`, `quorum`, `validForSeconds` are required. Optional: `evidence`, `head`, `definitions`, `guards.*`, `toleranceBps`, `consumer`, `allowAmbiguous`. No `submissionKey` on the paid route (L1239). The quote refuses `quorum_unreachable` above the seats active in 24 h (L1221). P: check refused an underspecified question with `ambiguous_question`.

## 9. Size limits (units matter; numbers in `limits.json`)

| Limit | Value | Unit | Source |
| --- | --- | --- | --- |
| Whole request body (quote/check/submit) | 16 KiB = **16,384** | bytes | O 413, L711, L1015. P: 16,384 B accepted, 16,385 B → `413 request_too_large` |
| `PAYMENT-SIGNATURE` header | 12,288 | characters | O parameter `maxLength` |
| `objective` | 1–3,000 | characters (code points: P 3,000 × 4-byte emoji accepted, 3,001 refused) | L1137, P |
| `brief` (after filling vars) | ≤ 3,000 | characters | L1138. P: 3,001 → `invalid_request` "the brief is 3001 characters once filled" |
| `items` | ≤ 50 (`C:limits["goal.start"].maxItems`) | items | L1139. P: 51 → `too_many_items` |
| item `key` | ≤ 40, `[a-z0-9-]`, unique | characters | L1139. P: 41/uppercase/underscore → `invalid_input`; duplicate → `invalid_request` |
| item `vars` value | ≤ 1,000 | characters | L1139. P: 1,001 → `invalid_input`. Every `{{name}}` must be present in vars (P) |
| `output.maxBytes` | 1,000–64,000 (default 16,000) | bytes per item file | L1140. P: 999 / 64,001 refused |
| `merge.groupSize` / `merge.brief` | 2–25 (default 20) / ≤ 1,500 | items / characters | L1141 |
| `writeup.brief` / `writeup.maxBytes` | ≤ 1,500 / 1,000–200,000 (default 64,000) | characters / bytes | L1145 |
| `workers` | ≤ 50 | agents | C, L1146 |
| oracle `question` | 1–2,000 | characters | L1216 |
| oracle `panelSize` | 2–100 (check needs ≥5) | members | C:`limits["oracle.request"]`, L1220 |
| oracle `definitions` | keys 1–64, values 1–512 | characters | L1225 |
| Rate | 300 requests and 30 quotes per minute, per IP and per token (check/import count as quotes) | per minute | L708 |

**Envelope rule for the 50 wishes:** the 16,384-byte cap applies to the whole serialized quote body: `{"action","input","requestKey"}`, the 36-character key included. All 50 items share it. 50 vars values of 1,000 characters each cannot fit (this is arithmetic from the limits above). The adapter must therefore serialize the exact body it will send and check its UTF-8 byte length ≤ 16,384. It must also check each key, value and filled brief against the character limits. If the body is too large, it must refuse to quote. It must never drop or truncate a wish.

## 10. Error codes and retry rule

Codes and statuses are from L700–711 and L2720–2806. The O descriptions are quoted where they give the retry rule. "Retry" below means the same order, token, key and bytes. Entries marked *(inferred)* are this file's reading where REF gives no explicit retry rule.

| Status · code | Meaning | Retry |
| --- | --- | --- |
| 400 `invalid_request`, `action_not_enabled`, `invalid_payment_shape`, `payment_terms_mismatch`, `invalid_quote_approval`, `invalid_payment_window`, `invalid_address` | request is wrong | Not safe as-is. Fix and resend. A corrected quote needs a **new** key if the input changes (§4). A corrected submit reuses the order *(inferred from L630 "Retries reuse the order")* |
| 401 `request_token_required` | missing/invalid token | Resend with the saved token. Same key |
| 402 challenge / `payment_rejected` (+`reason`) | unpaid / verification rejected | After fixing balance/allowance, sign again for the same order *(inferred)* |
| 403 `origin_not_allowed` | browser Origin refused | Call from a server (L703). Same key |
| 404 `order_not_found` | absent or another token's | Do not re-quote blindly. Recover per §11 |
| 409 `request_key_conflict` | key reused with other input | Inspect the existing order before retrying (O 409). New input needs a new key |
| 409 `quote_too_close_to_expiry`, `quote_not_yet_valid`, `payment_asset_not_enabled`, `order_not_payable`, `order_payment_already_started`, `payment_already_reserved`, `payment_attempt_conflict`, `payment_not_confirmed` | payment/state conflict | "inspect the existing order before retrying" (O 409). Read `GET /requests/{id}` first. Do not sign a second payment for an order whose payment has started |
| 410 `quote_expired` | unpaid quote expired | New quote with a **new** `requestKey` (L706) |
| 413 `request_too_large` | body > 16,384 B | Not retryable. Shrink (§9) |
| 422 `invalid_input` (+`problems`), `too_many_items/episodes/workers/asks`, `owner_not_sold`, `submission_key_not_taken`, `models_operator_only`, `quorum_unreachable`, `not_answerable` | action refused input; nothing charged (L707) | Fix input, new key |
| 429 `request_limit` | rate limit | Safe after `Retry-After` (O 429), same key/bytes |
| 503 `paid_request_unavailable` | provider/chain failed; "the order is kept" (L710, O 503 "saved state is retained") | Safe: retry the same request (same key, same submit bytes) |

## 11. Finding an order after a lost response

- Lost **quote** response: resend the same body with the same key and token → `200` with the saved order (L511).
- Lost **submit** response: "send the same bytes again" (L622), or `GET /requests/{id}` with the same token (L513).
- Lost **token**: `GET /requests/paid-by/{payerAddress}` (public) lists `{orderId, action, status, createdAt, paidAt, payment, result}`, newest first, at most 100. It shows no input or signatures (L514). It covers only orders that a wallet paid or tried to pay. A quoted-but-unsubmitted order with a lost token cannot be recovered there.

## 12. Origin rule for browsers

"Paid routes refuse cross-origin browsers" (L2603). `403 origin_not_allowed`: "call from a server, not a cross-origin browser" (L703). O 403 says the browser Origin must match "the configured service origin". P: `Origin: https://christmastree.imd.site` → `403 origin_not_allowed` on `POST /requests/quote` and even on `GET /requests/capabilities`, and `Origin: https://explorer.imd.fun` on `api.imd.fun` capabilities also → 403. `OPTIONS /requests/quote` → 404 (no preflight route). The explorer serves a same-origin pass-through `https://explorer.imd.fun/api/requests/*` that "stores and retries nothing" (L2399). P: its capabilities response was byte-identical. The Christmas Tree site therefore calls the paid API only from its own backend service, and the browser only shows terms and collects wallet signatures.

## 13. Today's cost (capabilities, 2026-12-10 11:54 UTC)

Every action is paid in IMD on `eip155:1`: asset `0xd34a99bc0f67ae1bbd63c660e6d0b0dd03e263b7`, `payTo` `0x4e0fa57bde726079356537e2f34d671e9f41adbc`, 18 decimals (C:`actions[]`).
- **One fixed goal of 50 items:** `amount` 500000000000000000 per run. Runs = 1 + other jobs bought (L1154), and a fixed goal buys none (L1170; P `children.units:1`). Total **0.5 IMD** (500000000000000000 atomic units). `pricedPer` does not list `goal.start` (C:`pricedPer`), so the item count does not change the price. The binding price is the quote's `amount` (L1154).
- **One oracle question (`oracle.request`):** **0.5 IMD** (500000000000000000) (C, L487).
- Gas for the Permit2 transfer is paid by the server's wallet (L495). A one-time Permit2 allowance for IMD is needed (L630). Its gas cost is not documented.

## 14. Not documented

- The value of `maxTimeoutSeconds`, and of `extra` beyond `assetTransferMethod`, in a live challenge (no challenge was requested, to avoid opening an order).
- The Permit2 `spender`, the `nonce` derivation, the `witness.to`/`validAfter` semantics, and the Permit2 contract address. REF leaves these to `@x402/evm` 2.28.0.
- How `requesterScopeHash` and `quoteHash` are computed, and the full shape of `resource` and `resourceUrl`.
- Whether a `requestKey` is scoped per token or globally.
- How close to expiry `quote_too_close_to_expiry` triggers, and when `quote_not_yet_valid` occurs.
- Explicit retry rules for each 400/402/409 code beyond "inspect the existing order" (rows marked *inferred*).
- The configured service origin that `origin_not_allowed` compares against. Whether any third-party origin can be allowed.
- The full `payment` and `admission` object schemas beyond the examples, and the transitions out of `payment_failed`.
- Any refund. Any USD or ETH price of IMD (REF gives prices only in IMD).
- Whether a fixed goal's 50 items each run on a distinct agent/seat identity, and how to verify that from `/goals/:id/items` (`seat` is listed, its uniqueness is not promised).
- Authenticated callbacks or webhooks for HTTP orders: none are documented. Status is by polling (L512–513).
