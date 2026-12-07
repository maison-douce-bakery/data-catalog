"""Complete the definitions with table rules, metrics and SQL sources. Importing this module applies it once."""

from bakery_enrichment.constants import ENRICHMENT_VERSION
from bakery_enrichment.data.assets import ASSETS
from bakery_enrichment.data.glossary import (
    GLOSSARY_SYNONYMS,
    METRIC_TERMS,
    TERM_TABLES,
    TERMS,
)
from bakery_enrichment.data.products import PRODUCT_GUIDANCE, PRODUCTS
from bakery_enrichment.data.rules import TABLE_RULES
from bakery_enrichment.sql_contracts import schema_contracts

__all__ = ["ASSETS", "GLOSSARY_SYNONYMS", "PRODUCTS", "TERMS"]


# Table summaries support discovery; detailed rules live on schema, metadata
# and UI pages. Reference values remain unchanged in PostgreSQL.
for _table_name, _table_spec in ASSETS.items():
    _table_spec["description"] += " " + TABLE_RULES[_table_name][0]


for _term_name, _tables in TERM_TABLES.items():
    TERMS[_term_name]["metadata"] = {
        "source_tables": list(_tables),
        "business_rules": {name: TABLE_RULES[name] for name in _tables},
    }
    TERMS[_term_name]["description"] += " Source tables: " + ", ".join(f"bakery.{name}" for name in _tables) + ". " + " ".join(TABLE_RULES[_tables[0]])


for _term_name, _term_spec in METRIC_TERMS.items():
    TERMS[_term_name] = {key: value for key, value in _term_spec.items() if key not in ("tables", "synonyms")}
    GLOSSARY_SYNONYMS[_term_name] = _term_spec["synonyms"]
    for _table_name in _term_spec["tables"]:
        ASSETS[_table_name]["terms"] += (_term_name,)


# Keep the bakery vocabulary together in the catalog. Marmot supports nested
# glossary terms; the root is created first because TERMS preserves insertion order.
for _term_name, _term_spec in TERMS.items():
    if _term_name != "Bakery Operations":
        _term_spec.setdefault("parent", "Bakery Operations")


for _product_name, _product_spec in PRODUCTS.items():
    _product_spec["description"] += " " + PRODUCT_GUIDANCE[_product_name]
    _product_spec["metadata"].update({
        "source_tables": list(_product_spec["tables"]),
        "business_rules": PRODUCT_GUIDANCE[_product_name],
        "metrics": {name: term["metadata"] for name, term in METRIC_TERMS.items() if set(term["tables"]).issubset(_product_spec["tables"])},
        "definition_sources": [schema_contracts()[name]["source"] for name in _product_spec["tables"]],
        "enrichment_version": ENRICHMENT_VERSION,
    })
