"""HTTP access to the Marmot API."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from bakery_enrichment.constants import API_PREFIX, ENRICHMENT_VERSION


class MarmotAPI:
    def __init__(self, host: str, api_key: str, *, dry_run: bool = False) -> None:
        self.base_url = host.rstrip("/") + API_PREFIX
        self.dry_run = dry_run
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": f"bakery-metadata-enrichment/{ENRICHMENT_VERSION}",
        }
        self.writes = 0

    def close(self) -> None:
        pass

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
        optional_404: bool = False,
    ) -> Any:
        if method.upper() not in {"GET", "HEAD"}:
            self.writes += 1
            if self.dry_run:
                print(f"[DRY-RUN] {method.upper()} {path}")
                return None
        url = self.base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=self.headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            text = exc.read().decode(errors="replace")
            if optional_404 and exc.code == 404:
                return None
            detail = text.strip().replace("\n", " ")[:600]
            raise RuntimeError(
                f"Marmot API HTTP {exc.code} {method.upper()} {path}: {detail}"
            ) from None
        if not body:
            return None
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return body.decode(errors="replace")

    def paginated(self, path: str, list_key: str, *, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        offset = 0
        # 20 is accepted by all of the list endpoints used here, including
        # glossary and data products, which cap their page size at 20.
        limit = 20
        while True:
            query = dict(params or {})
            query.update({"limit": limit, "offset": offset})
            page = self.request("GET", path, params=query) or {}
            items = page.get(list_key, []) if isinstance(page, dict) else []
            if not isinstance(items, list):
                raise RuntimeError(f"API response is missing the {list_key} list: {path}")  # noqa: TRY004 - main() catches RuntimeError
            results.extend(item for item in items if isinstance(item, dict))
            if len(items) < limit:
                break
            offset += len(items)
        return results


def login(host: str) -> str:
    """Log in with the admin account and return the access token."""
    user = os.environ.get("MARMOT_ADMIN_USER", "").strip() or "admin"
    password = os.environ.get("MARMOT_ADMIN_PASSWORD", "")
    if not password:
        raise RuntimeError("Set MARMOT_ADMIN_PASSWORD (or MARMOT_API_KEY).")
    req = urllib.request.Request(
        host.rstrip("/") + API_PREFIX + "/users/login",
        data=json.dumps({"username": user, "password": password}).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            token = json.loads(response.read()).get("access_token")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Marmot login failed for {user}: HTTP {exc.code}") from None
    if not token:
        raise RuntimeError("Marmot login response has no access_token.")
    return token
