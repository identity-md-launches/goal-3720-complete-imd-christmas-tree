# IMD Christmas Tree integrated release

Website job `9e8abaf8-cf61-43d0-a311-cffc01e4d5ce` builds the integrated site, judging service, and owner transaction proposals. The results below are a point-in-time record.

## Website job

| Read time (UTC) | Record | Observed value |
| --- | --- | --- |
| 2026-12-10 14:28:00.029 | [Job](https://api.imd.fun/jobs/9e8abaf8-cf61-43d0-a311-cffc01e4d5ce) | `executing`. Hosted status `host: false`, with `site: null`. |
| 2026-12-10 14:28:00.135 | [Result](https://api.imd.fun/jobs/9e8abaf8-cf61-43d0-a311-cffc01e4d5ce/result) | **Not delivered yet.** `complete: false`, commit and delivery time both null. Target repository [launch-3719-complete-imd-christmas-tree](https://github.com/identity-md-launches/launch-3719-complete-imd-christmas-tree). |
| 2026-12-10 14:28:00.029 | Latest publicly visible source tree fingerprint | `87566318c76a39ec868e48764cf53b6101e8ee5b` from `build_website.verdict.verifiedTreeHash`, dated 2026-12-10 13:50:26.841 UTC. The result returned an empty `source` array, so a source bundle hash and final delivery commit could not be established. |

The build node was working on a revision when checked. The tree fingerprint identifies its last structurally verified tree.

## Public homepage

Read at **2026-12-10 14:28:00.942 UTC**. HTTP 200 returned 1,882 bytes of HTML. [Public homepage](https://christmastree.imd.site/)

| Field | Observed value |
| --- | --- |
| HTML SHA-256 | `0636c04dcdf0e147d6e237a1546785bb45c03c85842fce30ac46f3dd901725be` |
| `og:url` | `https://imd-christmas-tree-hang-an-13a0.imd.site/` |

The live HTML matches the [checked-in baseline HTML](../../dist/index.html) byte for byte by SHA-256. The fingerprint covers the homepage response only. Sales are closed in the [recorded mainnet state](../integration/deployed/README.md).
