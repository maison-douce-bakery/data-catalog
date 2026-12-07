"""Find the bakery assets, write their metadata and pages, and remove legacy generator entries."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from bakery_enrichment.api import MarmotAPI
from bakery_enrichment.catalog import ASSETS
from bakery_enrichment.render import (
    business_asset_metadata,
    english_schema,
    render_ui_page_content,
)


def find_bakery_assets(api: MarmotAPI) -> dict[str, dict[str, Any]]:
    # Marmot's search filters are case-sensitive. Synced assets use type
    # "Table" and provider "PostgreSQL", so filter locally instead of sending
    # values that can silently produce an empty result.
    # Search once with a large page because Marmot's search ordering can be
    # unstable between pages while ingestion/dbt assets are being indexed.
    # The paginated 20-item traversal can otherwise miss the physical asset
    # for a table that also has a same-named dbt asset.
    search_page = api.request("GET", "/assets/search", params={"limit": 1000, "offset": 0}) or {}
    assets = search_page.get("assets", []) if isinstance(search_page, dict) else []
    found: dict[str, dict[str, Any]] = {}
    expected = set(ASSETS)
    for asset in assets:
        if str(asset.get("type", "")).casefold() != "table":
            continue
        providers = asset.get("providers") or []
        provider_names = {str(provider).casefold() for provider in providers}
        # There can be two same-named assets: the physical PostgreSQL asset
        # and a dbt source/model asset whose provider is ``DBT``.
        # Operational enrichment must target the connector asset so it can
        # preserve and document the complete physical column schema.
        if "postgresql" not in provider_names:
            continue
        name = str(asset.get("name", ""))
        meta = asset.get("metadata") if isinstance(asset.get("metadata"), dict) else {}
        raw_schema = meta.get("schema")
        source_schema = raw_schema.casefold() if isinstance(raw_schema, str) else ""
        if name not in expected:
            continue
        # Require the PostgreSQL plugin's schema metadata. Name-only matching
        # could enrich a same-named table from a different schema.
        if source_schema != "bakery":
            continue
        found[name] = asset

    missing = sorted(expected - found.keys())
    if missing:
        raise RuntimeError(
            f"Not all {len(ASSETS)} operational tables in the bakery schema were found in Marmot. Check that the "
            "PostgreSQL pipeline has synchronized metadata with schema='bakery'; missing tables: "
            + ", ".join(missing)
        )
    return found


def flatten_pages(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    flattened: list[dict[str, Any]] = []
    for page in pages:
        flattened.append(page)
        children = page.get("children")
        if isinstance(children, list):
            flattened.extend(flatten_pages([child for child in children if isinstance(child, dict)]))
    return flattened


def remove_generator_metadata(api: MarmotAPI) -> None:
    """Remove the legacy generator log asset, its pages and its glossary term."""
    action = "would remove" if api.dry_run else "removed"
    for asset in api.paginated("/assets/search", "assets"):
        metadata = asset.get("metadata") or {}
        providers = {str(provider).casefold() for provider in asset.get("providers", [])}
        if (
            asset.get("name") != "simulation_runs"
            or str(asset.get("type", "")).casefold() != "table"
            or metadata.get("schema") != "bakery"
            or not any("postgres" in provider for provider in providers)
        ):
            continue
        asset_id = str(asset["id"])
        mrn = str(asset["mrn"])
        page_tree = api.request("GET", f"/docs/entity/asset/{quote(mrn, safe='')}/pages") or {}
        # Delete children before parents, then delete the asset. Marmot also
        # removes its membership links; the source PostgreSQL table is untouched.
        for page in reversed(flatten_pages(page_tree.get("pages", []))):
            api.request("DELETE", f"/docs/pages/{quote(str(page['id']), safe='')}")
        api.request("DELETE", f"/assets/{quote(asset_id, safe='')}")
        print(f"Generator metadata: {action} bakery.simulation_runs from Marmot")

    for term in api.paginated("/glossary/list", "terms"):
        if term.get("name") == "Bakery: Simulation Run":
            api.request("DELETE", f"/glossary/{quote(str(term['id']), safe='')}")
            print(f"Generator metadata: {action} the Simulation Run glossary term")


def upsert_ui_documentation_page(
    api: MarmotAPI,
    mrn: str,
    table_name: str,
    spec: dict[str, Any],
    columns: list[dict[str, Any]],
) -> None:
    """Create/update a root Page shown in the asset's UI Documentation tab."""
    page_title = f"Bakery — {table_name}"
    entity_path = f"/docs/entity/asset/{quote(mrn, safe='')}/pages"
    page_tree = api.request("GET", entity_path) or {}
    root_pages = page_tree.get("pages", []) if isinstance(page_tree, dict) else []
    all_pages = flatten_pages([page for page in root_pages if isinstance(page, dict)])
    page = next((item for item in all_pages if item.get("title") == page_title), None)
    content = render_ui_page_content(table_name, spec, columns)
    if page and page.get("id"):
        api.request(
            "PUT",
            f"/docs/pages/{quote(str(page['id']), safe='')}",
            payload={"title": page_title, "content": content},
        )
        print(f"UI Page: {table_name} (updated)")
    else:
        api.request("POST", entity_path, payload={"title": page_title, "content": content})
        print(f"UI Page: {table_name} (created)")


def enrich_assets(
    api: MarmotAPI,
    assets: dict[str, dict[str, Any]],
    glossary: dict[str, dict[str, Any]],
) -> None:
    for name, spec in ASSETS.items():
        asset = assets[name]
        asset_id = str(asset.get("id", ""))
        mrn = str(asset.get("mrn", ""))
        if not asset_id or not mrn:
            raise RuntimeError(f"Asset {name!r} is missing its ID or MRN in the Marmot API.")

        # Search results can omit column schema; fetch the complete asset before
        # writing so Schema Content and connector metadata are preserved.
        full_asset = api.request("GET", f"/assets/{quote(asset_id, safe='')}") or asset
        metadata = full_asset.get("metadata") if isinstance(full_asset.get("metadata"), dict) else {}
        merged_metadata = dict(metadata)
        merged_metadata.update(
            business_asset_metadata(name, spec)
        )
        current_tags = full_asset.get("tags") if isinstance(full_asset.get("tags"), list) else []
        tags = sorted({str(tag) for tag in current_tags} | {"bakery", *spec["tags"]})
        schema, columns = english_schema(name, full_asset)
        payload: dict[str, Any] = {"metadata": merged_metadata, "tags": tags}
        if schema:
            payload["schema"] = schema

        # These bakery definitions are maintained by this script. Update both
        # fields even when the catalog still contains earlier Vietnamese text.
        payload["description"] = spec["description"]
        payload["user_description"] = spec["description"]

        api.request("PUT", f"/assets/{quote(asset_id, safe='')}", payload=payload)

        upsert_ui_documentation_page(api, mrn, name, spec, columns)

        term_ids = [glossary[term]["id"] for term in spec["terms"] if glossary.get(term, {}).get("id")]
        if term_ids:
            existing_terms = api.request("GET", f"/assets/terms/{quote(asset_id, safe='')}") or []
            existing_ids = {
                str(term.get("term_id"))
                for term in existing_terms
                if isinstance(term, dict) and term.get("term_id")
            }
            additions = [term_id for term_id in term_ids if term_id not in existing_ids]
            if additions:
                api.request(
                    "POST",
                    f"/assets/terms/{quote(asset_id, safe='')}",
                    payload={"term_ids": additions},
                )
        print(f"Asset: {name}")
