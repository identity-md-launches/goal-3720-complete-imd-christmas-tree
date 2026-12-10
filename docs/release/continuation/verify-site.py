#!/usr/bin/env python3
"""Verify the pinned closed export locally or after same-name publication."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener

ORIGIN = "https://christmastree.imd.site"
API = "https://api.imd.fun"
PROJECT = "a253c827-c5f5-4df0-82d0-2f6081805bb0"
PAYER = "0x48e4e74fe1d0c14404ceb57b9fec5b21329c6ec9"
OLD_CID = "bafybeifnpj2ly4guzcwxg5jfla6csk3hjw2v6er3jcf7wx6e6qwxzl4eby"
INVENTORY_HASH = "283ff9050a7e1f0c14ed3f44b38d01534855c3b037ece724bc13439f3b9d33ab"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_url(url):
    request = Request(url, headers={"Cache-Control": "no-cache", "Accept-Encoding": "identity"})
    with build_opener(NoRedirect()).open(request, timeout=20) as response:
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        return response.read(), response.headers


def inventory():
    contents = Path(__file__).with_name("dist.sha256").read_bytes()
    if sha256(contents).hexdigest() != INVENTORY_HASH:
        raise ValueError("dist.sha256 does not match the pinned SHA-256")
    return {path: digest for digest, path in
            (line.split("  ", 1) for line in contents.decode("ascii").splitlines())}


class ShareMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = attrs.get("property") or attrs.get("name")
            self.values.setdefault(key, []).append(attrs.get("content"))
        if tag == "link" and attrs.get("rel") == "canonical":
            self.values.setdefault("canonical", []).append(attrs.get("href"))


def check_metadata(bodies, expected):
    errors = []
    if "index.html" in bodies:
        parser = ShareMetadata()
        parser.feed(bodies["index.html"].decode("utf-8"))
        for key, suffix in (("canonical", "/"), ("og:url", "/"),
                            ("og:image", "/og.png"), ("twitter:image", "/og.png")):
            if parser.values.get(key) != [ORIGIN + suffix]:
                errors.append(f"index.html: expected {key} = {ORIGIN + suffix}")
    if "imd-deployment.json" in bodies:
        try:
            manifest = json.loads(bodies["imd-deployment.json"])
            release = manifest["release"]
            for key in ("salesAuthorized", "ready"):
                if release.get(key) is not False:
                    errors.append(f"imd-deployment.json: release.{key} must be false")
            assets = manifest["assets"]
            listed = {entry["path"]: entry["sha256"] for entry in assets}
            if len(listed) != len(assets) or listed != {
                path: digest for path, digest in expected.items() if path != "imd-deployment.json"
            }:
                errors.append("imd-deployment.json: assets differ from the pinned inventory")
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            errors.append(f"imd-deployment.json: invalid manifest: {error}")
    return errors


def preflight(root, expected):
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"{root} must be a real export directory")
    bodies = {}
    errors = []
    for entry in sorted(root.rglob("*")):
        path = entry.relative_to(root).as_posix()
        if entry.is_symlink() or not (entry.is_dir() or entry.is_file()):
            errors.append(f"{path}: expected a regular file or directory")
        elif entry.is_file():
            if path in expected:
                bodies[path] = entry.read_bytes()
            else:
                errors.append(f"{path}: unexpected file")
    return bodies, errors


def public_record():
    original = json.loads(read_url(f"{API}/jobs/{PROJECT}")[0])
    project = original["project"]
    head = project["head"]
    if (project["id"] != PROJECT or original["paidBy"].lower() != PAYER
            or not re.fullmatch(r"[0-9a-f-]{36}", head)):
        raise ValueError("unexpected original project, payer or head")

    job = original if head == PROJECT else json.loads(read_url(f"{API}/jobs/{head}")[0])
    if (job["id"] != head or job["project"]["id"] != PROJECT
            or job["project"]["head"] != head or job["paidBy"].lower() != PAYER
            or job["state"] != "completed"):
        raise ValueError("the current project head is not a completed job of the original payer")
    site = job["site"]
    if not re.fullmatch(r"[0-9a-f-]{36}", site["id"]):
        raise ValueError("malformed site ID")
    detail = json.loads(read_url(f"{API}/sites/{site['id']}")[0])
    for key in ("id", "jobId", "cid", "label", "url", "status"):
        if detail[key] != site[key]:
            raise ValueError(f"job site and public site record differ on {key}")
    if (site["jobId"] != head or site["status"] != "named"
            or site["label"] != "christmastree" or site["url"].rstrip("/") != ORIGIN
            or not re.fullmatch(r"(?:b[a-z2-7]{20,}|Qm[1-9A-HJ-NP-Za-km-z]{44})", site["cid"])):
        raise ValueError("current head has no matching named site record")
    return head, site["cid"]


def post_publication(expected):
    errors = []
    head, cid = None, None
    try:
        head, cid = public_record()
        print(f"Public site record: head {head}, CID {cid}")
        if head == PROJECT or cid == OLD_CID:
            errors.append("the original project has no updated named CID")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        errors.append(f"public site record: {error}")

    def read_file(path):
        try:
            body, headers = read_url(f"{ORIGIN}/{path}")
            return path, body, headers.get("x-ipfs-cid"), None
        except (OSError, ValueError) as error:
            return path, None, None, str(error)

    bodies = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for path, body, served_cid, failure in pool.map(read_file, [*expected, ""]):
            label = path or "/"
            if failure:
                errors.append(f"{label}: {failure}")
                continue
            if cid and served_cid != cid:
                errors.append(f"{label}: X-IPFS-CID {served_cid!r}, expected {cid}")
            if path:
                bodies[path] = body
            elif sha256(body).hexdigest() != expected["index.html"]:
                errors.append("/: served entry point differs from pinned index.html")
    if cid and not errors:
        try:
            if public_record() != (head, cid):
                errors.append("public site record changed during verification")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            errors.append(f"public site record recheck: {error}")
    return bodies, errors, cid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    local = modes.add_parser("preflight")
    local.add_argument("dist", type=Path)
    modes.add_parser("post-publication")
    args = parser.parse_args()

    try:
        expected = inventory()
        cid = None
        if args.mode == "preflight":
            bodies, errors = preflight(args.dist, expected)
        else:
            bodies, errors, cid = post_publication(expected)
        mismatches = 0
        for path, digest in expected.items():
            if path not in bodies:
                errors.append(f"{path}: missing bytes")
                mismatches += 1
                continue
            actual = sha256(bodies[path]).hexdigest()
            if actual != digest:
                errors.append(f"{path}: SHA-256 {actual}, expected {digest}")
                mismatches += 1
        errors.extend(check_metadata(bodies, expected))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    print(f"{args.mode}: {len(expected) - mismatches}/{len(expected)} inventory files matched")
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    if cid:
        print(f"Verified updated named CID: {cid}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
