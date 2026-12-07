"""Data products and their calculation guidance."""

from typing import Any

from bakery_enrichment.constants import METADATA_MARKER

PRODUCTS: dict[str, dict[str, Any]] = {
    "French Bakery — Sales & Loyalty": {
        "description": "Data product for analyzing the menu, sales receipts, payments, promotions, customers, and loyalty program of the French bakery. Supports transaction analysis by product, channel, and branch and evaluation of promotional offers; customer data may contain personal information.",
        "tables": (
            "branches",
            "customers",
            "product_categories",
            "products",
            "promotions",
            "promotion_products",
            "sales",
            "sale_items",
            "sale_promotions",
            "payments",
            "loyalty_transactions",
            "returns",
            "return_items",
        ),
        "tags": ("bakery", "sales", "customer-loyalty", "pos"),
        "metadata": {
            "business_domain": "sales_customer",
            "intended_audience": ["store managers", "marketing", "menu managers"],
            "grain": "A collection of reference and transaction tables; the grain of each table is described on its asset.",
            "refresh_expectation": "Metadata is synchronized on the Marmot schedule; transaction data changes as sales and loyalty activity are recorded.",
            "sensitivity": "The customers table contains personal data; restrict access as appropriate.",
            "enrichment_source": METADATA_MARKER,
        },
    },
    "French Bakery — Procurement & Inventory": {
        "description": "Data product covering suppliers, purchase orders, goods receipts, lots, expiration dates, inventory, and waste. Supports traceability from suppliers to lots and inventory movements; demonstration costs are illustrative.",
        "tables": (
            "branches",
            "suppliers",
            "supplier_products",
            "units_of_measure",
            "stock_items",
            "purchase_orders",
            "purchase_order_items",
            "goods_receipts",
            "goods_receipt_items",
            "inventory_lots",
            "stock_movements",
            "waste_records",
        ),
        "tags": ("bakery", "procurement", "inventory", "traceability"),
        "metadata": {
            "business_domain": "procurement_inventory",
            "intended_audience": ["inventory managers", "purchasing staff", "store managers"],
            "grain": "A collection of reference tables and purchase, receipt, and inventory movement events; see each asset for its grain.",
            "refresh_expectation": "Metadata follows the Marmot schedule; inventory balances are derived from the stock_movements ledger.",
            "caveat": "Costs and supplier details in the demonstration data are not current quotations.",
            "enrichment_source": METADATA_MARKER,
        },
    },
    "French Bakery — Production & Food Safety": {
        "description": "Data product for recipe management, batch production, ingredient consumption, and allergen information. Supports comparison of standard recipe requirements with production; allergen declarations must be verified against recipes and suppliers before advising customers.",
        "tables": (
            "products",
            "product_categories",
            "allergens",
            "product_allergens",
            "stock_items",
            "units_of_measure",
            "recipes",
            "recipe_items",
            "production_batches",
            "production_consumptions",
            "inventory_lots",
            "stock_movements",
            "waste_records",
        ),
        "tags": ("bakery", "production", "food-safety", "recipes"),
        "metadata": {
            "business_domain": "production_food_safety",
            "intended_audience": ["head pastry chef", "production staff", "food safety coordinator"],
            "grain": "A collection of catalog records, recipe versions, production batches, and consumption lines.",
            "refresh_expectation": "Metadata follows the Marmot schedule; production data changes as batches and ingredient consumption are recorded.",
            "caveat": "is_confirmed=false does not mean that a product is free of the allergen.",
            "enrichment_source": METADATA_MARKER,
        },
    },
    "French Bakery — Store Operations & Cash Control": {
        "description": "Data product covering branches, employees, shifts, sales, and cash drawer movements for operational checks by shift. Does not replace accounting reconciliation or payment provider records.",
        "tables": (
            "branches",
            "employees",
            "shifts",
            "sales",
            "payments",
            "cash_movements",
        ),
        "tags": ("bakery", "store-operations", "workforce", "finance"),
        "metadata": {
            "business_domain": "store_operations_finance",
            "intended_audience": ["branch managers", "cashiers", "operations finance staff"],
            "grain": "A collection of operational events; see each asset for its grain.",
            "refresh_expectation": "Metadata follows the Marmot schedule; operational data changes as shifts, payments, and cash movements are recorded.",
            "sensitivity": "The employees table contains personnel information; grant only necessary access.",
            "caveat": "Cash drawer balances require reconciliation with shift counts and payment records.",
            "enrichment_source": METADATA_MARKER,
        },
    },
}


# Surface calculation scope in the human-readable product description too;
# some Marmot MCP tools do not include arbitrary product metadata.
PRODUCT_GUIDANCE = {
    "French Bakery — Sales & Loyalty": "Keep receipt measures separate from sale-line, payment, offer and return grains. Original receipt/line amounts are retained after returns; define lifecycle and refund scope explicitly. Selling quantities are in each line's unit, not automatically individual pastries. Anonymous receipts are valid; customer coverage is not customer retention. Current amounts use VND and current tax is zero, without a general VAT policy.",
    "French Bakery — Procurement & Inventory": "Stock on hand is the signed movement balance at a cutoff, not movement count or lot count. Separate quantity on hand from usable, unexpired stock. Compare ordered, received and consumed quantities/costs only in compatible units and currencies. Purchase order, receipt, receipt-line and lot records have different grains; unknown cost is not zero. Current default procurement currency is VND.",
    "French Bakery — Production & Food Safety": "Compare actual and planned quantities only for compatible product/output units and explicit batch lifecycle scope. Consumption rows and negative inventory entries represent the same consumption. Ingredient costing excludes labor and overhead, and missing input costs make complete costing uncertain. Neither an absent allergen association nor unconfirmed status proves allergen-free food.",
    "French Bakery — Store Operations & Cash Control": "Trading begins at branches.opening_date, not the first observed receipt; use branch timezone for business dates. Derive cash direction from movement_type because stored amounts are positive. Include opening float once and exclude noncash tender. Current counted_cash is computed from the expected drawer ledger and is not an independent physical count. Amounts in this product use VND.",
}
