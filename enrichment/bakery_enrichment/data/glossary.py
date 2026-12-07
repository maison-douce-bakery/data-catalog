"""Glossary terms, metrics and synonyms."""

from typing import Any

TERMS: dict[str, dict[str, Any]] = {
    "Bakery Operations": {
        "definition": "Shared business vocabulary for a French bakery data system covering pastries, beverages, and takeaway goods.",
        "description": "Root glossary group for the Bakery catalog.",
        "domain": "cross_domain",
    },
    "Bakery: Branch": {
        "definition": "A store location with a code, address, time zone, and active status; transactions and inventory or production activities may be assigned to a branch.",
        "description": "A retail branch or operational location of the bakery.",
        "domain": "store_operations",
    },
    "Bakery: Product Category": {
        "definition": "A menu or POS product classification that may be organized into a parent-child hierarchy.",
        "description": "A selling category, such as pastries, beverages, or retail goods.",
        "domain": "product_catalog",
    },
    "Bakery: Unit of Measure": {
        "definition": "A quantity unit with a MASS, VOLUME, COUNT, or LENGTH dimension, used consistently to record production and inventory quantities.",
        "description": "A base unit or transaction unit for an item.",
        "domain": "inventory",
    },
    "Bakery: Supplier": {
        "definition": "An organization supplying one or more items for bakery operations; costs and purchase packaging may vary by item and supplier.",
        "description": "A source of ingredients, packaging, beverages, or retail goods.",
        "domain": "procurement",
    },
    "Bakery: Customer": {
        "definition": "A customer profile that may be linked to sales receipts and loyalty points. Contact information is personal data and should be used according to consent preferences.",
        "description": "A customer or member of the loyalty program.",
        "domain": "sales_customer",
    },
    "Bakery: Employee": {
        "definition": "A store staff member with a role and employment status, used to trace responsibility for operational activities.",
        "description": "An employee assigned to a branch or operational activity.",
        "domain": "store_operations",
    },
    "Bakery: Allergen": {
        "definition": "A substance or ingredient group tracked because it may cause an allergic reaction. Product relationships must be verified against recipes and supplier information before being used as safety assurances.",
        "description": "A reference list of allergens associated with products.",
        "domain": "food_safety",
    },
    "Bakery: Stock Item": {
        "definition": "An item whose quantity is tracked in inventory, such as an ingredient, packaging material, finished product, or retail good.",
        "description": "An inventory item with a base unit and lot/expiration tracking settings.",
        "domain": "inventory",
    },
    "Bakery: Product": {
        "definition": "A SKU sold or produced, with a menu name, category, selling unit, price, and ingredient summary.",
        "description": "A pastry, beverage, packaged takeaway item, or merchandise product.",
        "domain": "product_catalog",
    },
    "Bakery: Recipe": {
        "definition": "A recipe version effective during a specified period that defines yield, ingredients, and quantities for producing a product.",
        "description": "A recipe or bill of materials (BOM) used in production.",
        "domain": "production",
    },
    "Bakery: Purchase Order": {
        "definition": "An order placed with a supplier, consisting of a header and item lines specifying quantities, units, and expected costs.",
        "description": "A purchase order for ingredients, packaging, or goods.",
        "domain": "procurement",
    },
    "Bakery: Goods Receipt": {
        "definition": "An operational record of goods received from a supplier; receipt lines may reference purchase order lines and inventory lots.",
        "description": "An actual delivery received by a branch or inventory location.",
        "domain": "procurement",
    },
    "Bakery: Inventory Lot": {
        "definition": "Goods grouped under a lot code to trace their receipt or production origin and expiration date.",
        "description": "An inventory unit used for traceability and expiration control.",
        "domain": "inventory",
    },
    "Bakery: Stock Movement": {
        "definition": "An event that increases or decreases inventory. quantity_delta is signed; current inventory may be calculated by aggregating the applicable movements.",
        "description": "An inventory ledger event caused by purchasing, production, sales, returns, waste, or adjustments.",
        "domain": "inventory",
    },
    "Bakery: Production Batch": {
        "definition": "One planned or executed production run for a product and recipe, with planned and actual quantities, status, and responsible employee.",
        "description": "A batch of pastries or another product.",
        "domain": "production",
    },
    "Bakery: Promotion": {
        "definition": "An offer with a discount mechanism, validity period, and eligibility rules that may restrict products or usage counts.",
        "description": "A sales promotion or loyalty points redemption offer.",
        "domain": "sales_customer",
    },
    "Bakery: Sale": {
        "definition": "A sales receipt or transaction with a branch, channel, status, and total amount; individual product lines are stored in sale_items.",
        "description": "A sales transaction header for in-store, takeaway, delivery, or online sales.",
        "domain": "sales_customer",
    },
    "Bakery: Payment": {
        "definition": "A payment linked to a sales receipt, including method, amount, status, and processing time.",
        "description": "A record of money collected through a payment method.",
        "domain": "finance",
    },
    "Bakery: Loyalty Points": {
        "definition": "A signed change in customer points due to earning, redemption, adjustment, or expiration; points_delta records the change.",
        "description": "A loyalty points ledger, rather than a balance snapshot.",
        "domain": "sales_customer",
    },
    "Bakery: Return": {
        "definition": "A return linked to the original sales receipt, including returned items, reason, restocking eligibility, and refund amount.",
        "description": "Handling of returned goods and refunds.",
        "domain": "sales_customer",
    },
    "Bakery: Waste": {
        "definition": "Ingredients or goods removed from inventory due to expiration, spoilage, quality issues, unsold stock, or production loss.",
        "description": "A record of waste and disposal.",
        "domain": "inventory",
    },
    "Bakery: Shift": {
        "definition": "An employee work and cash-handling period at a branch, from shift opening to shift closure.",
        "description": "A unit for staffing and cash reconciliation.",
        "domain": "store_operations",
    },
    "Bakery: Cash Movement": {
        "definition": "A cash inflow or outflow in the shift drawer, such as opening cash, cash sales, cash expenses, or refunds.",
        "description": "A ledger of cash changes by shift.",
        "domain": "finance",
    },
}


# Canonical and common English business wording for glossary search.
GLOSSARY_SYNONYMS: dict[str, tuple[str, ...]] = {
    "Bakery Operations": ("Bakery", "Pastry Shop", "Bakery Operations"),
    "Bakery: Branch": ("Store Branch", "Store", "Retail Location"),
    "Bakery: Product Category": ("Menu Category", "Product Group", "Product Classification"),
    "Bakery: Unit of Measure": ("UOM", "Measurement Unit", "Quantity Unit"),
    "Bakery: Supplier": ("Vendor", "Supply Partner", "Goods Supplier"),
    "Bakery: Customer": ("Customer", "Member", "Loyalty Member"),
    "Bakery: Employee": ("Staff", "Personnel", "Store Employee"),
    "Bakery: Allergen": ("Allergenic Substance", "Allergen", "Allergenic Ingredient"),
    "Bakery: Stock Item": ("Inventory Item", "Stock Item", "Inventory SKU"),
    "Bakery: Product": ("Menu Item", "Saleable SKU", "Saleable Product"),
    "Bakery: Recipe": ("BOM", "Recipe", "Formula"),
    "Bakery: Purchase Order": ("PO", "Purchase Order", "Supplier Order"),
    "Bakery: Goods Receipt": ("Goods Receipt", "Receiving Document", "Goods Received Note"),
    "Bakery: Inventory Lot": ("Lot", "Inventory Batch", "Stock Lot"),
    "Bakery: Stock Movement": ("Inventory Transaction", "Stock Ledger", "Inventory Movement"),
    "Bakery: Production Batch": ("Production Run", "Production Batch", "Baking Batch"),
    "Bakery: Promotion": ("Discount", "Offer", "Sales Promotion"),
    "Bakery: Sale": ("Order", "POS Transaction", "Sales Receipt", "Sales Transaction"),
    "Bakery: Payment": ("Tender", "Payment", "Payment Collection"),
    "Bakery: Loyalty Points": ("Reward Points", "Member Points", "Loyalty Points"),
    "Bakery: Return": ("Refund", "Returned Goods", "Return Document"),
    "Bakery: Waste": ("Spoilage", "Inventory Loss", "Disposal", "Damaged Goods"),
    "Bakery: Shift": ("Work Shift", "Employee Shift", "Staff Shift"),
    "Bakery: Cash Movement": ("Cash Drawer Transaction", "Cash Movement", "Cash Inflow or Outflow"),
}


def _metric(definition: str, formula: str, unit: str, tables: tuple[str, ...], domain: str, synonyms: tuple[str, ...], notes: str) -> dict[str, Any]:
    return {"definition": definition, "description": notes, "domain": domain, "tables": tables, "synonyms": synonyms,
            "metadata": {"formula": formula, "unit": unit, "source_tables": list(tables), "aggregation_scope": "Declare status, period, timezone, branch and unit/currency scope; these definitions do not impose a universal reporting filter."}}


METRIC_TERMS = {
    "Bakery: Receipt Revenue": _metric(
        "Sum of original receipt amounts payable for an explicitly selected sales scope; operational receipt revenue is not automatically recognized accounting revenue or refund-adjusted revenue.",
        "SUM(sales.total_amount) at receipt grain", "VND in the current bakery dataset", ("sales", "returns"), "sales_customer",
        ("Revenue", "Receipt Revenue", "Receipt Amount", "Total Sales Amount"),
        "total_amount includes the recorded tax component if nonzero and preserves the original sale amount after refunds. Establish lifecycle scope; subtract applicable completed returns separately for a refund-adjusted measure. Avoid multiplying receipt totals by detail joins."),
    "Bakery: Gross Sales": _metric(
        "Merchandise amount before discounts and receipt taxes for the selected sales scope.", "SUM(sales.subtotal)", "VND", ("sales", "sale_items"), "sales_customer", ("Gross Sales", "Gross Merchandise Amount", "Receipt Subtotal"),
        "Current writer reconciles receipt subtotal to SUM(sale_items.quantity * sale_items.unit_price). Refund adjustments require separate return data and a declared date basis."),
    "Bakery: Sales Discount": _metric(
        "Currency reductions applied to original sales receipts, including product offers and loyalty redemption in the current application.", "SUM(sales.discount_total) at receipt grain", "VND", ("sales", "sale_items", "sale_promotions", "loyalty_transactions"), "sales_customer", ("Sales Discount", "Discount Total", "Receipt Discount"),
        "Receipt and line discount amounts are currency values; promotions.discount_value can instead be a percentage. Promotion-application amounts alone exclude current loyalty discounts."),
    "Bakery: Tax Amount": _metric(
        "Recorded receipt tax currency amount, distinct from a tax rate or a taxable base.", "SUM(sales.tax_total)", "VND", ("sales",), "finance", ("Tax Amount", "Receipt Tax", "Tax Total"),
        "The current sales writer records zero tax. This does not document a general legal VAT policy or permit inference of a percentage tax rate."),
    "Bakery: Net Line Sales": _metric(
        "Original sale-line merchandise value after allocated line discounts, before any separate refund adjustment.", "SUM(sale_items.line_total); current line identity is quantity * unit_price - discount_amount", "VND", ("sale_items", "sales", "return_items", "returns"), "sales_customer", ("Net Line Sales", "Net Product Sales", "Line Total"),
        "There is no per-line tax column. Current zero-tax records reconcile line totals to original receipt amounts; a future nonzero receipt tax creates a distinct component. Lines remain unchanged after returns."),
    "Bakery: Average Ticket": _metric(
        "Mean original amount payable per receipt for an explicitly selected sales scope.", "SUM(sales.total_amount) / COUNT(sales.sale_id)", "VND per receipt", ("sales",), "sales_customer", ("Average Ticket", "Average Receipt Amount", "Average Order Value"),
        "Use the same eligible receipts in numerator and denominator; an empty denominator has no defined average. Combine grouped averages using sums and counts rather than an unweighted mean."),
    "Bakery: Units Sold": _metric(
        "Quantity of selling units on original sale lines for a defined receipt/product scope.", "SUM(sale_items.quantity), grouped by compatible uom_id", "sale_items.uom_id", ("sale_items", "sales", "products", "units_of_measure", "return_items"), "sales_customer", ("Units Sold", "Selling Quantity", "Product Quantity Sold"),
        "A box or package is one selling unit of that type, not automatically one pastry or a fixed number of pieces. Original quantities persist after returns; establish refund/return scope separately."),
    "Bakery: Stock On Hand": _metric(
        "Inventory ledger balance of an item at a branch and optionally a lot as of a defined cutoff.", "SUM(stock_movements.quantity_delta) WHERE occurred_at <= cutoff, at branch/item/lot grain", "compatible stock item base_uom_id", ("stock_movements", "stock_items", "inventory_lots", "units_of_measure"), "inventory", ("Stock On Hand", "Inventory Balance", "On-hand Quantity"),
        "Normalize units before summing. Ledger on-hand and usable stock differ when lots expire; an inventory_lots record alone does not establish a positive balance. Movement-record count is not a stock quantity."),
    "Bakery: Production Output": _metric(
        "Actual output from production batches within a defined lifecycle and completion-time scope.", "SUM(production_batches.produced_quantity), grouped by compatible product/uom_id", "production_batches.uom_id", ("production_batches", "products", "units_of_measure"), "production", ("Production Output", "Produced Quantity", "Completed Output"),
        "Planned quantities are targets and must not be substituted for actual output. Distinguish NULL actual output from recorded zero, and verify the chosen completion/status scope."),
    "Bakery: Production Attainment": _metric(
        "Actual production output relative to the planned output for comparable batches, products and units.", "SUM(produced_quantity) / SUM(planned_quantity) * 100 over eligible comparable batches", "percent", ("production_batches",), "production", ("Production Attainment", "Plan Attainment", "Production Plan Achievement"),
        "Exclude or separately account for missing planned/actual quantities; the ratio has no defined value for a zero denominator. An aggregate ratio is not the unweighted average of individual batch ratios."),
    "Bakery: Production Cost": _metric(
        "Ingredient/material cost attributable to a batch from its actual consumption allocations; complete costing requires known compatible unit costs.", "SUM(production_consumptions.quantity_used * unit_cost), with cost-completeness validation", "VND in the current bakery dataset", ("production_consumptions", "production_batches", "inventory_lots"), "production", ("Production Cost", "Ingredient Cost", "Batch Input Cost"),
        "SQL SUM ignores NULL products, so a sum of known costs can be incomplete. The schema has no labor, overhead or energy cost fields; this measure is not full absorption cost or net profit."),
    "Bakery: Refund Amount": _metric(
        "Amount returned to customers on processed return cases, with an explicitly stated return-date or original-sale-date attribution.", "SUM(returns.refund_total) for applicable processed cases, or equivalent pre-aggregated return_items amounts", "VND", ("returns", "return_items", "sales", "payments"), "finance", ("Refund Amount", "Return Amount", "Refund Total"),
        "Return headers and lines must reconcile at their own grains. Do not sum both or treat all payments with REFUNDED status as an independent refund ledger; original receipt and payment amounts are preserved."),
    "Bakery: Cash Balance": _metric(
        "Expected cash in a shift drawer from its starting float and signed cash movements.", "shifts.opening_cash + inflow amounts - outflow amounts", "VND", ("shifts", "cash_movements", "payments"), "finance", ("Cash Balance", "Expected Drawer Cash", "Till Balance"),
        "Inflow types are FLOAT_IN, SALE_CASH_IN and OTHER_IN; outflows are CASH_OUT, REFUND_OUT and OTHER_OUT. Noncash tender is excluded. Current counted_cash is generated from the expected balance and is not an independent physical-count measurement."),
    "Bakery: Loyalty Balance": _metric(
        "Accumulated customer loyalty points after all signed point movements through a defined cutoff.", "SUM(loyalty_transactions.points_delta) by customer through occurred_at cutoff", "loyalty points", ("loyalty_transactions", "customers"), "sales_customer", ("Loyalty Balance", "Points Balance", "Available Loyalty Points"),
        "Include earnings, redemptions, adjustments and expiry. Points are not currency; current earning/redemption policy is separate from the stored integer quantity. SQL does not prevent a negative accumulated balance."),
    "Bakery: Customer Coverage": _metric(
        "Share of eligible receipts linked to an identified customer profile, rather than share of distinct customers.", "COUNT(eligible receipts with customer_id IS NOT NULL) / COUNT(all eligible receipts) * 100", "percent", ("sales", "customers"), "sales_customer", ("Customer Coverage", "Customer-linked Receipt Coverage", "Identified Receipt Share"),
        "Use the same receipt scope in numerator and denominator; anonymous receipts remain in the denominator. An empty denominator has no defined percentage. This is not customer retention or repeat-purchase rate."),
    "Bakery: Daily Sales Growth": _metric(
        "Relative change in a consistently defined revenue measure between two explicitly comparable daily periods.", "(current_day_amount - prior_day_amount) / prior_day_amount * 100", "percent", ("sales", "branches"), "sales_customer", ("Daily Sales Growth", "Day-over-day Revenue Growth", "Revenue Growth"),
        "Keep revenue basis, status scope, branch, currency and timezone consistent. Define the comparison day explicitly; a zero baseline has no defined percentage growth. Branch opening_date establishes customer-trading coverage. Absolute change is a separate currency measure."),
}


TERM_TABLES = {
    "Bakery: Branch": ("branches",), "Bakery: Product Category": ("product_categories",),
    "Bakery: Unit of Measure": ("units_of_measure",), "Bakery: Supplier": ("suppliers", "supplier_products"),
    "Bakery: Customer": ("customers", "sales", "loyalty_transactions"), "Bakery: Employee": ("employees", "shifts"),
    "Bakery: Allergen": ("allergens", "product_allergens"), "Bakery: Stock Item": ("stock_items",),
    "Bakery: Product": ("products", "sale_items"), "Bakery: Recipe": ("recipes", "recipe_items"),
    "Bakery: Purchase Order": ("purchase_orders", "purchase_order_items"), "Bakery: Goods Receipt": ("goods_receipts", "goods_receipt_items"),
    "Bakery: Inventory Lot": ("inventory_lots",), "Bakery: Stock Movement": ("stock_movements",),
    "Bakery: Production Batch": ("production_batches", "production_consumptions"),
    "Bakery: Promotion": ("promotions", "promotion_products", "sale_promotions"), "Bakery: Sale": ("sales", "sale_items"),
    "Bakery: Payment": ("payments",), "Bakery: Loyalty Points": ("loyalty_transactions",),
    "Bakery: Return": ("returns", "return_items"), "Bakery: Waste": ("waste_records",),
    "Bakery: Shift": ("shifts", "cash_movements"), "Bakery: Cash Movement": ("cash_movements",),
}
