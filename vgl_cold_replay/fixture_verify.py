"""Cold verification of the A1 fixture package (protocol B2/B2.2 perimeter).

Manifest: frontier-54-runs collaboration/fixture-package-hashes.json (31 files).
Files:   szl-holdings/szl-forge @ tag protocol-prep-2026-11-12 (raw.githubusercontent).
Every file fetched anonymously and SHA-256-compared. 0 mismatch expected.
"""
from __future__ import annotations
import hashlib
import json
from .fetch import fetch_json, fetch_or_none

MANIFEST_URL = ("https://huggingface.co/datasets/SZLHOLDINGS/frontier-54-runs/"
                "resolve/255815779d6d6552a94386fb100d3872669c80ad/collaboration/fixture-package-hashes.json")
RAW_BASE = "https://raw.githubusercontent.com/szl-holdings/szl-forge/94bb7396810b94d40da9b89d6ef0e739477469e6/"

PACKAGE_SHA256 = "8ee4d91986c8154d12456dba6a48ed3377468231258d9402a902203b460941f0"


def run() -> dict:
    manifest = fetch_json(MANIFEST_URL)
    files = manifest.get("files") if isinstance(manifest, dict) else None
    if not isinstance(files, dict) or not files:
        return {"check": "fixture_package_cold_verification", "verdict": "NOT_RUN",
                "reason": "EMPTY_OR_INVALID_FIXTURE_MANIFEST"}
    # The published package digest fixes both the paths and their expected file digests.
    actual = hashlib.sha256(json.dumps(files, sort_keys=True).encode("utf-8")).hexdigest()
    if actual != PACKAGE_SHA256 or manifest.get("package_sha256") != PACKAGE_SHA256:
        return {"check": "fixture_package_cold_verification", "verdict": "FAIL",
                "reason": "FIXTURE_PACKAGE_IDENTITY_MISMATCH"}

    passed, mismatched, missing = [], [], []
    for path, expected in files.items():
        data = fetch_or_none(RAW_BASE + path)
        if data is None:
            missing.append(path)
        elif hashlib.sha256(data).hexdigest() == expected:
            passed.append(path)
        else:
            mismatched.append(path)
    n = len(files)
    ok = (not mismatched and not missing and len(passed) == n)
    verdict = "PASS" if ok else ("FAIL" if (mismatched or missing) else "PARTIAL")
    return {
        "check": "fixture_package_cold_verification",
        "manifest": MANIFEST_URL,
        "source": RAW_BASE,
        "files": n, "passed": len(passed),
        "mismatched": mismatched, "missing": missing,
        "verdict": verdict,
        "claim": f"{len(passed)}/{n} fixture files byte-exact SHA-256 vs the published manifest, anonymous fetch",
    }
