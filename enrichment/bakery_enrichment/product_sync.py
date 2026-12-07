"""Create and update data products and their memberships."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from bakery_enrichment.api import MarmotAPI
from bakery_enrichment.catalog import PRODUCTS


def upsert_data_products(api: MarmotAPI, assets: dict[str, dict[str, Any]]) -> None:
    existing = api.paginated("/products/list", "data_products")
    by_name = {str(product.get("name", "")).casefold(): product for product in existing}

    for name, spec in PRODUCTS.items():
        missing_asset_names = sorted(set(spec["tables"]) - assets.keys())
        if missing_asset_names:
            raise RuntimeError(f"Data product {name} references missing tables: {missing_asset_names}")

        payload = {
            "name": name,
            "description": spec["description"],
            "metadata": {**spec["metadata"], "metadata_language": "en"},
            "tags": sorted(set(spec["tags"]) | {"bakery"}),
        }
        old = by_name.get(name.casefold())
        if old:
            product_id = str(old.get("id", ""))
            if not product_id:
                raise RuntimeError(f"Data product {name!r} already exists but has no ID.")
            old_meta = old.get("metadata") if isinstance(old.get("metadata"), dict) else {}
            merged_meta = dict(old_meta)
            merged_meta.update(payload["metadata"])
            old_tags = old.get("tags") if isinstance(old.get("tags"), list) else []
            payload["metadata"] = merged_meta
            payload["tags"] = sorted({str(tag) for tag in old_tags} | set(payload["tags"]))
            api.request("PUT", f"/products/{quote(product_id, safe='')}", payload=payload)
            print(f"Data product: {name} (updated)")
        else:
            created = api.request("POST", "/products/", payload=payload) or {}
            product_id = str(created.get("id", ""))
            if not product_id and not api.dry_run:
                raise RuntimeError(f"Could not retrieve the ID after creating data product {name!r}.")
            print(f"Data product: {name} (created)")

        if api.dry_run or not product_id:
            continue
        current_ids: set[str] = set()
        offset = 0
        limit = 20
        while True:
            current = api.request(
                "GET",
                f"/products/assets/{quote(product_id, safe='')}",
                params={"limit": limit, "offset": offset},
            ) or {}
            page_ids = [str(asset_id) for asset_id in current.get("asset_ids", [])]
            current_ids.update(page_ids)
            if len(page_ids) < limit:
                break
            offset += len(page_ids)
        desired_ids = {str(assets[table_name]["id"]) for table_name in spec["tables"]}
        additions = sorted(desired_ids - current_ids)
        if additions:
            api.request(
                "POST",
                f"/products/assets/{quote(product_id, safe='')}",
                payload={"asset_ids": additions},
            )
        print(f"  Assets: {len(desired_ids)} tables, {len(additions)} new memberships")
