"""Create and update glossary terms."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from bakery_enrichment.api import MarmotAPI
from bakery_enrichment.catalog import TERMS
from bakery_enrichment.constants import METADATA_MARKER


def upsert_glossary(api: MarmotAPI) -> dict[str, dict[str, Any]]:
    existing = api.paginated("/glossary/list", "terms")
    by_name = {str(term.get("name", "")).casefold(): term for term in existing}
    root_ids: dict[str, str] = {}
    term_ids: dict[str, str] = {}

    for name, spec in TERMS.items():
        parent_name = spec.get("parent")
        payload: dict[str, Any] = {
            "name": name,
            "definition": spec["definition"],
            "description": spec["description"],
            "metadata": {
                **spec.get("metadata", {}),
                "business_domain": spec["domain"],
                "metadata_language": "en",
                "enrichment_source": METADATA_MARKER,
            },
        }
        if parent_name:
            parent = by_name.get(parent_name.casefold())
            parent_id = root_ids.get(parent_name) or (parent or {}).get("id")
            if parent_id:
                payload["parent_term_id"] = parent_id

        old = by_name.get(name.casefold())
        if old:
            old_id = str(old.get("id", ""))
            old_meta = old.get("metadata") if isinstance(old.get("metadata"), dict) else {}
            # Reuse existing business terms, but update terms previously managed here.
            if old_meta.get("enrichment_source") == METADATA_MARKER:
                term = api.request("PUT", f"/glossary/{quote(old_id, safe='')}", payload=payload) or old
            else:
                term = old
        else:
            term = api.request("POST", "/glossary/", payload=payload) or {}

        term_id = str(term.get("id") or (old or {}).get("id") or "")
        if not term_id and not api.dry_run:
            raise RuntimeError(f"Could not retrieve the glossary term ID for {name!r}")
        term_ids[name] = term_id
        if name == "Bakery Operations":
            root_ids[name] = term_id
        by_name[name.casefold()] = {**(old or {}), **(term or {}), "id": term_id, "name": name}
        print(f"Glossary: {name} {'(existing)' if old else '(created)'}")

    return {name: {"id": term_ids[name], **spec} for name, spec in TERMS.items()}
