"""Capture a paginated, anonymous census of public GitHub and Hub repositories."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

GH_API = "https://api.github.com"
HF_API = "https://huggingface.co/api"


def _page(url):
    request = Request(url, headers={"User-Agent": "vgl-cold-replay/1.0 (anonymous)"})
    with urlopen(request, timeout=60) as response:
        items = json.load(response)
        link = response.headers.get("Link", "")
    if not isinstance(items, list):
        raise ValueError("Invalid provider listing")
    following = re.search(r'<([^>]+)>;\s*rel="next"', link)
    return items, following.group(1) if following else None


def _names(url, field):
    origin = urlsplit(url).netloc
    visited = set()
    names = set()
    while url is not None:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != origin or url in visited:
            raise ValueError("Invalid pagination link")
        visited.add(url)
        items, url = _page(url)
        for item in items:
            if not isinstance(item, dict) or item.get("private") is not False:
                raise ValueError("Public visibility could not be established")
            name = item.get(field)
            if not isinstance(name, str) or not name or name in names:
                raise ValueError("Invalid or duplicated repository identifier")
            names.add(name)
    return sorted(names)


def _listing(url, field, names_key, count_key):
    try:
        identifiers = _names(url, field)
    except (OSError, ValueError, EOFError) as exc:
        return {"verdict": "NOT_RUN", "reason": type(exc).__name__}
    return {"verdict": "MEASURED", count_key: len(identifiers), names_key: identifiers}


def run() -> dict:
    github = _listing(f"{GH_API}/orgs/szl-holdings/repos?type=public&per_page=100",
                      "name", "names", "public_repos_seen")
    hub = {
        kind: _listing(f"{HF_API}/{kind}?author=SZLHOLDINGS&limit=100",
                       "id", "ids", "count")
        for kind in ("models", "datasets", "spaces")
    }
    out = {"check": "public_inventory_snapshot",
           "captured_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "github_org_szl-holdings_public": github, "huggingface_SZLHOLDINGS_public": hub}
    blob = json.dumps(out, sort_keys=True, separators=(",", ":")).encode()
    out["snapshot_sha256"] = hashlib.sha256(blob).hexdigest()
    completed = sum(group["verdict"] == "MEASURED" for group in [github, *hub.values()])
    out["verdict"] = {0: "NOT_RUN", 4: "MEASURED"}.get(completed, "PARTIAL")
    return out
