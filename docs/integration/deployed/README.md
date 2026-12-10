# Deployed contract verification

## Result

At finalized Ethereum block **26,599,561** (`0xdd313a8740b06270cf9ff8f381efc0ce083672ad7f9fc272786b7bcd0248d477`, timestamp `2026-12-10T11:41:11Z`), the deployed runtime at `0xfe324945bf6dd21f293cfadeabf2515a76874055` matches S16's `ImdChristmasTreeV3` runtime when, and only when, the compiler-marked immutable words are substituted. Both immutable variables resolve to `0x48e4e74fe1d0c14404ceb57b9fec5b21329c6ec9`.

The live owner equals the requested owner address. `salesOpened` and `salesOpen` are false. There are no wishes or ornaments, no gift pool or claimable balance, no attempts, and the contract's ETH balance is zero. Neither `OrnamentBought` nor `WishSubmitted` has a matching log from block 26,599,026 through the verification block (inclusive).

## Sources and method

- S16 is pinned to commit [`8a39779ce18a3862887d89a0f3f86149a35702ae`](https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/tree/8a39779ce18a3862887d89a0f3f86149a35702ae). Its [`foundry.toml`](https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/foundry.toml) specifies solc 0.8.30, optimizer enabled with 200 runs, Cancun, `bytecode_hash = "none"`, and `cbor_metadata = false`. The verified source is [`src/ImdChristmasTreeV3.sol`](https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/src/ImdChristmasTreeV3.sol): immutable declarations at lines 85–86; panel validation and stored judging terms at 133–164; `salesOpen` at 171–178; paid entry and events at 198–234; and count getters at 418–422. The documented ABI is [`docs/abi/ImdChristmasTreeV3.json`](https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk/blob/8a39779ce18a3862887d89a0f3f86149a35702ae/docs/abi/ImdChristmasTreeV3.json).
- Both public RPC endpoints were queried at the `finalized` tag: [PublicNode Ethereum RPC](https://ethereum-rpc.publicnode.com) and [Flashbots RPC](https://rpc.flashbots.net). They returned chain ID 1 and the same finalized block number and hash. At that block they returned byte-identical contract code, the same ETH balance, the same relevant storage words, and identical event-query results.
- PublicNode `eth_call` supplied the getters in `state.json`. Flashbots returned HTTP 403 for `eth_call`; its independently read storage words were used to cross-check mutable getter values. The immutable owner and fee beneficiary were checked by the getter on PublicNode and by the immutable bytes in the identical runtime code on both endpoints.
- Event counts use `eth_getLogs` with the contract address and the canonical event topics for `OrnamentBought(uint16,address,uint8,uint24,string,address)` and `WishSubmitted(uint256,address,string)`, inclusive range 26,599,026–26,599,561.

## Runtime and ABI comparison

S16's `src/ImdChristmasTreeV3.sol` and all Solidity files under S16 `src/` were compiled with solc 0.8.30 using the pinned Foundry settings above. The compiler reports immutable reference ID 1877 as `owner` and ID 1879 as `feeBeneficiary`. Only these byte ranges were replaced when comparing the compiler runtime against `eth_getCode`:

| Immutable | Runtime byte offsets (decimal, 32 bytes each) | On-chain word |
|---|---:|---|
| `owner` | 1802, 4510, 6493, 6644, 11171 | `0x00000000000000000000000048e4e74fe1d0c14404ceb57b9fec5b21329c6ec9` |
| `feeBeneficiary` | 1469, 3015 | `0x00000000000000000000000048e4e74fe1d0c14404ceb57b9fec5b21329c6ec9` |

The runtime is 19,486 bytes. After the seven substitutions, every byte matches. `state.json` records SHA-256 and Keccak-256 for the deployed runtime, compiler runtime template, source ABI file, and canonicalized ABI entry set. The compiler ABI and documented ABI each contain 82 entries and have identical entries; order differs, so the ABI-set hash sorts entries and object keys before hashing.

## Reproduction commands

Run from a checkout with network access and `git`, `npm`, `node`, `python3`, and Foundry's `cast` available:

```sh
git clone https://github.com/identity-md-launches/launch-3716-release-imdchristmastreev3-merged-trunk.git /tmp/s16
git -C /tmp/s16 checkout 8a39779ce18a3862887d89a0f3f86149a35702ae
npm install --prefix /tmp/solc --no-save --no-package-lock solc@0.8.30
```

Compile using the solc JavaScript standard-JSON interface, with `src/` files as sources and these settings copied from S16 `foundry.toml`: `optimizer: {enabled:true,runs:200}`, `evmVersion:"cancun"`, `metadata: {bytecodeHash:"none",appendCBOR:false}`. Request ABI, deployed bytecode, immutable references, storage layout, and source AST in compiler output. The compile produced zero errors. For the chain reads, issue `eth_getBlockByNumber(["finalized",false])`, then pin every state/code/log request to the returned block number; query both endpoints above. The exact pinned output and state words are in `state.json`.

The `forge build` command itself could not write its configured build/cache output in this worker environment (read-only filesystem). The independent solc standard-JSON compilation completed successfully with the exact compiler version and code-generation settings from S16; no full Foundry tests were run for this verification record.

## Items not established

- Flashbots did not permit `eth_call` (HTTP 403), so getter calls were not independently repeated there. The matching block, runtime, storage words, balance, and logs provide the second-endpoint checks described above.
- No live service response or contract state establishes an oracle signer or configured panel thresholds: the live signer is zero and all three minimum fields are zero. This record establishes the deployed state only; it does not infer setup values.
- No other property is asserted beyond the source, compiler output, finalized chain data, RPC responses, and S16 ABI identified above.
