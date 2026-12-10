# IMD Christmas Tree V3

Ethereum mainnet (chain ID 1) contract `0xfe324945bf6dd21f293cfadeabf2515a76874055`.

**Sales are closed.** The [deployed-state verification record](docs/integration/deployed/README.md) records the block, bytecode, ABI, and sales state used for that check. See the [integrated release pointer](docs/release/README.md) for the website job and live HTML fingerprint.

## Repository map

| Folder | Contents |
| --- | --- |
| [src/](src/) | V3 Solidity contract and oracle and canonical-text helpers, alongside the legacy contract source. |
| [test/](test/) | Foundry contract tests, including V3 sales, settlement, accounting invariants, wallet gas, and optional fork rehearsals. |
| [lib/](lib/) | Vendored Solidity dependencies for Foundry. |
| [judging/](judging/) | Judging protocol, Ethereum encoding and test vectors, and report verification, aggregation, and replay tools. |
| [services/](services/) | Node.js server-side scaffold for the judging integration, with a dependency smoke test. |
| [web/](web/) | Imported baseline of the React and Vite frontend, including the tree, ornaments, and wallet interactions. |
| [dist/](dist/) | Imported baseline static export. |
| [docs/](docs/) | Contract ABI, design notes, judging protocol, legacy behavior, integration verification records, and the release pointer. |

The checked-in `web/` and `dist/` come from [launch-3717-update-my-existing-imd at d6379501474557dcfa4efe5289f325132759aee4](https://github.com/identity-md-launches/launch-3717-update-my-existing-imd/tree/d6379501474557dcfa4efe5289f325132759aee4). The integrated release is tracked separately by the website job.

## Local checks

Run the Solidity and judging suites from the repository root.

```sh
forge test
node --test judging/protocol/protocol.test.mjs judging/aggregate/aggregate.test.mjs
```

Install locked dependencies and run the service tests with Node.js 22 or later, starting at the repository root.

```sh
cd services
npm ci
npm test
```

From the repository root, build the baseline frontend. The build exports to the `dist/` directory next to `web/`. Use a disposable copy of `web/` if you need to preserve the checked-in export.

```sh
cd web
npm ci
npm run build
```
