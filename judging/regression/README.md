# Quote envelope size regression

Run `node --test judging/regression/envelope.test.mjs` from the repository root.

The offline vectors exercise a local size guard that measures the compact JSON
`{requestKey, action, input}` envelope in UTF-8 bytes and allows at most 16,384
bytes. The real builder vectors preserve all 50 tasks and show that a
141-character projection URL fits. A 142-character URL exceeds the limit even
though its input alone fits. Synthetic transport-only payloads cover the
inclusive boundary with ASCII, multibyte UTF-8 and JSON escapes.

Server acceptance remains unverified. The transport-only payloads exercise
serialization and counting with synthetic input outside the Goal schema.
