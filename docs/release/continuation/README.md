# Same-name publication handoff

The original project is `a253c827-c5f5-4df0-82d0-2f6081805bb0`. The public job record read on 2026-12-10 showed that same ID as `project.head`, state `completed`, no running job, and `paidBy` equal to `0x48e4e74fe1d0c14404ceb57b9fec5b21329c6ec9`. Its named site is `https://christmastree.imd.site/`. [Original job](https://api.imd.fun/jobs/a253c827-c5f5-4df0-82d0-2f6081805bb0) · [Original named site record](https://api.imd.fun/sites/7caf305b-82ce-4395-bac7-9ee8e79d72aa)

## Verify the candidate

Run these commands from the goal checkout. Use an unused local directory for `release-candidate`. The verifier uses Python 3 and its standard library.

```sh
git clone https://github.com/identity-md-launches/launch-3719-complete-imd-christmas-tree.git release-candidate
git -C release-candidate checkout --detach 616dca746d690485904a932d4ad28117bcfbb780
git -C release-candidate rev-parse HEAD
git -C release-candidate status --porcelain -- dist
python3 docs/release/continuation/verify-site.py preflight release-candidate/dist
```

Expect the full pinned revision, empty status output, and 25/25 matches with exit 0. The verifier checks the full local file set, exact SHA-256 values, canonical and share URLs, manifest asset inventory, and both closed release flags. The child export is the publication input. The goal trunk's older `web/` build is a different version.

## Payer review and publication

[The unsent JSON](job.continue.json) is the `input` for action `job.continue`. Before approving, reread the public original job, confirm the current head and its eligibility, and review the exact body and the quote in the supported paid flow. If the head moved, stop and review the new head and site record before drafting a revised input. The listed continuation fee is **0.5 IMD**. The original payer must review and approve payment. With `ipfs: true`, a continuation with a site uses the existing name. [IdentityMD continuation and paid API reference](https://imd.fun/docs/api/#continue)

The continuation publishes the closed static export and delivers its frontend source. The release manifest deliberately sets `salesAuthorized` and `ready` to false. The judging service requires a separate HTTPS host with persistent storage and CORS for the named site. Any later backend repair and production approvals are separate work.

## Verify the named publication

Once the continuation is completed and named, run:

```sh
python3 docs/release/continuation/verify-site.py post-publication
```

This reads the original project's current head and cross-checks its named site against the public site detail. It checks every inventory URL and the root entry point on the named host, including the CID response headers. It reports an updated CID as verified only if the record remains consistent and all checks pass. A stale CID, missing URL, byte difference, or record mismatch exits 1. The public check covers the pinned URLs. The preflight checks for extra files in the local export.
