"""Command line: validate the definitions, then enrich the catalog."""

from __future__ import annotations

import argparse
import os
import sys
from urllib.parse import quote

from bakery_enrichment.api import MarmotAPI, login
from bakery_enrichment.asset_sync import (
    enrich_assets,
    find_bakery_assets,
    remove_generator_metadata,
)
from bakery_enrichment.catalog import ASSETS, TERMS
from bakery_enrichment.glossary_sync import upsert_glossary
from bakery_enrichment.product_sync import upsert_data_products
from bakery_enrichment.render import describe_column, english_schema
from bakery_enrichment.run_sync import enrich_glossary_synonyms_and_tags
from bakery_enrichment.sql_contracts import schema_contracts, validate_details


def main(description: str | None = None) -> int:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check connectivity and the update plan without writing changes to Marmot.",
    )
    args = parser.parse_args()

    try:
        validate_details(set(ASSETS))
        for name, contract in schema_contracts().items():
            for column_name in contract["columns"]:
                describe_column(name, {"column_name": column_name})
            unknown_terms = set(ASSETS[name]["terms"]) - TERMS.keys()
            if unknown_terms:
                raise RuntimeError(f"Unknown glossary links on {name}: {sorted(unknown_terms)}")
        host = os.environ.get("MARMOT_URL", "").strip()
        if not host:
            raise RuntimeError("MARMOT_URL is not set.")
        # The admin login wins: a MARMOT_API_KEY in the environment may be a narrow one, such as the lineage writer's.
        ready_key = os.environ.get("MARMOT_API_KEY", "").strip()
        api_key = login(host) if os.environ.get("MARMOT_ADMIN_PASSWORD") or not ready_key else ready_key

        api = MarmotAPI(host, api_key, dry_run=args.dry_run)
        try:
            print(f"Reading the catalog from {host.rstrip('/')}")
            assets = find_bakery_assets(api)
            print(f"Found all {len(assets)} bakery tables.")
            # Validate all source/cached shapes before the first mutation so
            # stale or incomplete connector schemas cannot yield a half-audit.
            column_count = 0
            for name, asset in assets.items():
                full = api.request("GET", f"/assets/{quote(str(asset['id']), safe='')}") or asset
                _, columns = english_schema(name, full)
                column_count += len(columns)
                assets[name] = full
            print(f"Validated business definitions and SQL contracts for {column_count} columns before writing.")
            remove_generator_metadata(api)
            glossary = upsert_glossary(api)
            enrich_assets(api, assets, glossary)
            enrich_glossary_synonyms_and_tags(api, assets)
            upsert_data_products(api, assets)
            if args.dry_run:
                print(f"Dry-run complete; {api.writes} write requests planned, no changes submitted.")
            else:
                print("Completed metadata enrichment for assets, glossary, and data products.")
        finally:
            api.close()
        return 0
    except (RuntimeError, OSError) as exc:
        print(f"Metadata enrichment failed: {exc}", file=sys.stderr)
        return 1
