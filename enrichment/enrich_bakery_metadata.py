#!/usr/bin/env python3
"""Enrich the synced bakery catalog in Marmot with business metadata.

The script is safe to rerun: it merges asset tags/metadata, upserts glossary
terms and data products by name, and adds only missing product memberships.
It also removes legacy generator-run metadata from the operational catalog.
All project-authored catalog content is maintained in English. Rerunning the
script replaces earlier descriptions in another language, including column
descriptions and UI documentation pages. PostgreSQL records are not modified.
Env: MARMOT_URL, MARMOT_ADMIN_PASSWORD (logs in as MARMOT_ADMIN_USER, default admin) or a
ready MARMOT_API_KEY, and BAKERY_DDL_DIR (directory with the bakery DDL .sql files).
"""

import os
import sys

# The definitions read the DDL when they are imported, so check this first.
if not os.environ.get("BAKERY_DDL_DIR", "").strip():
    sys.exit("error: BAKERY_DDL_DIR must point to the directory with the bakery DDL .sql files.")

from bakery_enrichment.cli import main

if __name__ == "__main__":
    raise SystemExit(main(__doc__))
