import assert from 'node:assert/strict';
import { Buffer } from 'node:buffer';
import test from 'node:test';
import { buildGoal, TASK_KEYS, TASK_TEMPLATE } from '../protocol/terms.mjs';

const BODY_LIMIT = 16_384;
const REQUEST_KEY = '0b6f8f5e-4a7c-4d1e-9b2a-3c5d7e9f1a2b';
const PROJECTION_HASH = '0x' + '12'.repeat(32);
const ORIGIN = 'https://example.com/';

function envelope(input) {
  return { requestKey: REQUEST_KEY, action: 'goal.start', input };
}

function jsonBytes(value) {
  return Buffer.byteLength(JSON.stringify(value), 'utf8');
}

function fitsBodyLimit(body) {
  return jsonBytes(body) <= BODY_LIMIT;
}

test('all supported URL lengths preserve the 50-task template and its byte growth', () => {
  assert.equal(ORIGIN.length, 20);
  let previousBytes;
  for (let n = 20; n <= 512; n++) {
    const url = ORIGIN.padEnd(n, 'a');
    const input = buildGoal(url, PROJECTION_HASH);
    const context = `URL length ${n}`;
    assert.equal(input.items.length, 50, context);
    assert.deepEqual(input.items.map(item => item.key), TASK_KEYS, context);
    for (const { key, vars } of input.items) {
      assert.deepEqual(vars, { taskKey: key, projectionUrl: url, projectionHash: PROJECTION_HASH }, context);
    }
    assert.equal(input.objective, TASK_TEMPLATE.objective, context);
    assert.equal(input.brief, TASK_TEMPLATE.brief, context);
    assert.deepEqual(input.output, TASK_TEMPLATE.output, context);

    const body = envelope(input);
    const bytes = jsonBytes(body);
    if (previousBytes !== undefined) assert.equal(bytes - previousBytes, 50, context);
    assert.equal(fitsBodyLimit(body), n <= 141, context);
    previousBytes = bytes;
  }
});

test('the full quote envelope crosses the limit between 141 and 142 URL characters', () => {
  const at141 = envelope(buildGoal(ORIGIN.padEnd(141, 'a'), PROJECTION_HASH));
  assert.equal(jsonBytes(at141), 16_354);
  assert.equal(fitsBodyLimit(at141), true);

  const at142 = envelope(buildGoal(ORIGIN.padEnd(142, 'a'), PROJECTION_HASH));
  assert.equal(jsonBytes(at142.input), 16_320);
  assert.ok(jsonBytes(at142.input) < BODY_LIMIT);
  assert.equal(jsonBytes(at142), 16_404);
  assert.equal(fitsBodyLimit(at142), false);
});

test('buildGoal rejects a 513-character URL', () => {
  assert.throws(() => buildGoal(ORIGIN.padEnd(513, 'a'), PROJECTION_HASH), /Expected a public HTTPS projection URL/);
});

for (const { label, sample, extraBytes } of [
  { label: 'ASCII', sample: '', extraBytes: 0 },
  { label: 'multibyte UTF-8', sample: 'é', extraBytes: 1 },
  { label: 'JSON escapes', sample: '"\\\n', extraBytes: 3 },
]) {
  for (const target of [16_383, 16_384, 16_385]) {
    test(`transport-only ${label} envelope at ${target} bytes`, () => {
      const empty = envelope({ padding: '' });
      const padding = sample + 'a'.repeat(target - jsonBytes(empty) - sample.length - extraBytes);
      const body = envelope({ padding });

      assert.equal(jsonBytes(body), target);
      assert.equal(jsonBytes(body) - jsonBytes(empty) - padding.length, extraBytes);
      assert.equal(fitsBodyLimit(body), target !== 16_385);
    });
  }
}
