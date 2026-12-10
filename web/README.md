# web/

Source of the IMD Christmas Tree site for ImdChristmasTreeV3 on Ethereum mainnet. See the repository [README](../README.md) for install, preview and rebuild steps, and [VALIDATION.md](../VALIDATION.md) for test evidence.

## Note: `web/assets-src/` is not in this repository

`web/assets-src/` (the 1.3 MB source model `balsam-fir.glb`) stays at commit
d6379501474557dcfa4efe5289f325132759aee4 of
https://github.com/identity-md-launches/launch-3717-update-my-existing-imd so this
repository stays under its 8 MiB limit. `npm run build` does not read it. The build
was run without it, and its export equals the committed `dist/` file for file.
Only `tests/slots.test.ts` reads it (lines 14 and 25), so that test fails unless you
restore the directory from that commit.
