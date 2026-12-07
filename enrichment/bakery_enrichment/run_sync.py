"""Glossary synonyms and tags, written through an ingestion run."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote
from uuid import uuid4

from bakery_enrichment.api import MarmotAPI
from bakery_enrichment.catalog import ASSETS, GLOSSARY_SYNONYMS, TERMS
from bakery_enrichment.constants import (
    ENRICHMENT_PIPELINE,
    ENRICHMENT_SOURCE,
    METADATA_MARKER,
)
from bakery_enrichment.render import business_asset_metadata, english_schema


def enrich_glossary_synonyms_and_tags(
    api: MarmotAPI,
    assets: dict[str, dict[str, Any]],
) -> None:
    """Use Marmot's ingestion batch endpoint for glossary synonyms and tags.

    The glossary CRUD endpoints do not expose synonyms/tags. The batch endpoint
    does, and it requires a non-empty asset list, so this records a real,
    separately named metadata-enrichment run containing the already-enriched
    bakery assets plus their current fields.
    """
    if api.dry_run:
        run_id = str(uuid4())
    else:
        started = api.request(
            "POST",
            "/runs/start",
            payload={
                "pipeline_name": ENRICHMENT_PIPELINE,
                "source_name": ENRICHMENT_SOURCE,
                "config": {"purpose": "Glossary synonyms and tags for the Bakery catalog"},
            },
        ) or {}
        run_id = str(started.get("run_id", ""))
        if not run_id:
            raise RuntimeError("Marmot did not return a run_id when starting the metadata enrichment run.")

    batch_assets: list[dict[str, Any]] = []
    for table_name, asset_ref in assets.items():
        asset_id = str(asset_ref.get("id", ""))
        current = api.request("GET", f"/assets/{quote(asset_id, safe='')}") or asset_ref
        metadata = current.get("metadata") if isinstance(current.get("metadata"), dict) else {}
        spec = ASSETS[table_name]
        merged_metadata = dict(metadata)
        merged_metadata.update(
            business_asset_metadata(table_name, spec)
        )
        current_terms = current.get("terms") if isinstance(current.get("terms"), list) else []
        term_names = {str(term) for term in current_terms}
        term_names.update(spec["terms"])
        current_tags = current.get("tags") if isinstance(current.get("tags"), list) else []
        schema, _ = english_schema(table_name, current)
        batch_asset = {
            "name": current.get("name", table_name),
            # Marmot 0.14 qualifies PostgreSQL MRNs as <database>.<schema>.<table>; without this
            # the batch derives mrn://asset/table/postgresql/<name> and creates a duplicate asset.
            "mrn": current["mrn"],
            "type": current.get("type", "Table"),
            "providers": current.get("providers", ["postgresql"]),
            "description": spec["description"],
            "external_links": current.get("external_links", []),
            "metadata": merged_metadata,
            "schema": schema,
            "sources": current.get("sources", []),
            "tags": sorted({str(tag) for tag in current_tags} | {"bakery", *spec["tags"]}),
            "terms": sorted(term_names),
        }
        batch_assets.append(batch_asset)

    glossary_terms = []
    for name, spec in TERMS.items():
        glossary_terms.append(
            {
                "name": name,
                "definition": spec["definition"],
                "description": spec["description"],
                "parent": spec.get("parent", ""),
                "synonyms": list(GLOSSARY_SYNONYMS.get(name, ())),
                "tags": sorted({"bakery", "business-glossary", spec["domain"]}),
                "metadata": {
                    **spec.get("metadata", {}),
                    "business_domain": spec["domain"],
                    "metadata_language": "en",
                    "enrichment_source": METADATA_MARKER,
                },
            }
        )

    try:
        api.request(
            "POST",
            "/runs/assets/batch",
            payload={
                "pipeline_name": ENRICHMENT_PIPELINE,
                "source_name": ENRICHMENT_SOURCE,
                "run_id": run_id,
                "assets": batch_assets,
                "glossary_terms": glossary_terms,
            },
        )
        api.request(
            "POST",
            "/runs/complete",
            payload={
                "run_id": run_id,
                "status": "completed",
                "summary": {
                    "assets_created": 0,
                    "assets_updated": len(batch_assets),
                    "assets_deleted": 0,
                    "assets_terms_linked": 0,
                    "documentation_added": 0,
                    "glossary_terms_created": 0,
                    "glossary_terms_updated": len(glossary_terms),
                    "lineage_created": 0,
                    "lineage_updated": 0,
                    "total_entities": len(batch_assets) + len(glossary_terms),
                    "errors_count": 0,
                    "duration_seconds": 0,
                },
            },
        )
    except Exception:
        if not api.dry_run:
            try:
                api.request(
                    "POST",
                    "/runs/complete",
                    payload={"run_id": run_id, "status": "failed", "error": "Metadata enrichment batch failed."},
                )
            except Exception:  # noqa: BLE001, S110 - the original error is re-raised below
                pass
        raise

    # The batch request model does not expose these asset fields. Restore them
    # through the regular asset update API after the batch upsert.
    for table_name, asset_ref in assets.items():
        asset_id = str(asset_ref.get("id", ""))
        restore: dict[str, Any] = {
            "user_description": ASSETS[table_name]["description"],
        }
        if "environments" in asset_ref:
            restore["environments"] = asset_ref["environments"]
        api.request("PUT", f"/assets/{quote(asset_id, safe='')}", payload=restore)
    print(f"Glossary synonyms/tags: updated {len(glossary_terms)} terms through run {ENRICHMENT_PIPELINE}.")
