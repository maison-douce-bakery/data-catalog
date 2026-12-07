"""Names and versions shared by the definitions and the API code."""


API_PREFIX = "/api/v1"
METADATA_MARKER = "bakery_metadata_enrichment"
ENRICHMENT_PIPELINE = "bakery-metadata-enrichment"
ENRICHMENT_SOURCE = "bakery-metadata-enrichment"
ENRICHMENT_VERSION = "2.2"


# Asset.schema is a map of schema-name -> schema-content, NOT arbitrary
# metadata. Marmot renders/parses every entry as a separate schema section.
# Remove the invalid sections written by earlier enrichment versions.
LEGACY_SCHEMA_METADATA_KEYS = frozenset({
    "description", "business_rules", "declared_constraints", "definition_source",
})
