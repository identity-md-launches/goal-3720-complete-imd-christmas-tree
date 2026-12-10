// Smoke test for the services workspace: viem imports and its hashing and
// EIP-712 signing/recovery work on a fixed vector built inside this test.
// The private key below is a throwaway value generated for this test only;
// it controls nothing and is never used outside this file.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { keccak256, toBytes, hashTypedData, recoverTypedDataAddress } from 'viem';
import { privateKeyToAccount } from 'viem/accounts';

const TEST_ONLY_KEY = keccak256(toBytes('imd-christmas-tree services smoke test key'));

const typedData = {
  domain: {
    name: 'IMD Christmas Tree Services Smoke',
    version: '1',
    chainId: 1,
    verifyingContract: '0x0000000000000000000000000000000000000001',
  },
  types: {
    Entry: [
      { name: 'round', type: 'uint256' },
      { name: 'wishId', type: 'uint256' },
      { name: 'wish', type: 'string' },
    ],
  },
  primaryType: 'Entry',
  message: { round: 3n, wishId: 42n, wish: 'smoke test vector' },
};

test('keccak256 matches known vectors', () => {
  assert.equal(
    keccak256(toBytes('')),
    '0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470',
  );
  assert.equal(
    keccak256(toBytes('hello')),
    '0x1c8aff950685c2ed4bc3174f3472287b56d9517b9c948127319a09a7a36deac8',
  );
});

test('hashTypedData is deterministic and field-sensitive', () => {
  const h1 = hashTypedData(typedData);
  const h2 = hashTypedData(structuredClone(typedData));
  assert.match(h1, /^0x[0-9a-f]{64}$/);
  assert.equal(h1, h2);
  const changed = hashTypedData({ ...typedData, message: { ...typedData.message, wishId: 43n } });
  assert.notEqual(h1, changed);
  const otherChain = hashTypedData({ ...typedData, domain: { ...typedData.domain, chainId: 11155111 } });
  assert.notEqual(h1, otherChain);
});

test('recoverTypedDataAddress returns the signer and rejects tampering', async () => {
  const account = privateKeyToAccount(TEST_ONLY_KEY);
  const signature = await account.signTypedData(typedData);
  const recovered = await recoverTypedDataAddress({ ...typedData, signature });
  assert.equal(recovered, account.address);
  const tampered = await recoverTypedDataAddress({
    ...typedData,
    message: { ...typedData.message, wish: 'tampered' },
    signature,
  });
  assert.notEqual(tampered, account.address);
});
