"""Business rules per table and the record lifecycle policy."""


ROW_AUDIT_POLICY = {
    "scope": "All 33 bakery operational tables; simulation_runs is excluded",
    "trigger": "bakery.set_row_audit() via BEFORE INSERT OR UPDATE row trigger bakery_row_audit",
    "clock": "Actual PostgreSQL clock_timestamp(), even for historical business backfills",
    "insert": "Trigger sets _created_at and _last_updated_at to the insertion instant; caller-supplied audit timestamps are ignored",
    "update": "Trigger preserves _created_at and refreshes _last_updated_at on every UPDATE, including no-op updates, soft deletion and restoration",
    "soft_delete": "UPDATE _is_deleted=true sets _deleted_at once; later updates while deleted preserve that instant",
    "restore": "UPDATE _is_deleted=false clears _deleted_at; the flag records only current deletion state, not a complete change history",
    "migration": "Pre-existing records receive audit adoption time; original insertion/update times cannot be reconstructed reliably",
    "reporting": "Use business event dates for reporting. Normal operational reads and analytics exclude _is_deleted=true; raw staging retains tombstones",
    "integrity": "No automatic cascade, refund, stock reversal or point reversal. Foreign keys and unique keys remain reserved. DELETE still physically deletes subject to existing constraints",
    "incremental_extraction": "Use _last_updated_at including deleted rows, with overlap/deduplication or CDC; this timestamp is not a commit-order sequence and a strict high-water mark alone can miss long transactions",
}


ROW_AUDIT_RULES = [
    "Record lifecycle: _created_at and _last_updated_at are actual database write times, not business event times; historical backfills must retain their original event timestamps separately.",
    "Soft deletion: normal operational/reporting reads exclude _is_deleted=true. _deleted_at is set on deletion, retained while deleted and cleared on restoration; is_active and transaction status have independent meanings.",
    "Deletion does not cascade to related rows or reverse inventory, cash, payments or loyalty. Maintain the entire business operation consistently; use cancellation, refund, waste or adjustment workflows for real business reversals.",
    "Raw staging retains deleted records for reconciliation. For incremental extraction, include tombstones and handle transaction overlap; _last_updated_at is row modification time, not commit-order CDC.",
]


TABLE_RULES = {
    "branches": [
        "opening_date is the branch's customer-trading start date; procurement and opening preparation can occur earlier.",
        "Use the branch timezone to form local business dates from timestamp columns; opening_date is already a DATE.",
        "is_active is a current activation flag, not evidence of daily trading or a closure calendar. Branch names and first observed sales dates do not replace opening_date.",
    ],
    "product_categories": [
        "Categories describe the menu hierarchy; product_type and inventory item_type are separate classifications.",
        "Join products.category_id to category_id. parent_category_id is a self-reference; SQL does not validate an acyclic hierarchy.",
        "A category name can change; group by the identifier when stable identity is required.",
    ],
    "units_of_measure": [
        "Quantities must be compared within compatible measurement dimensions and converted to a common unit before aggregation.",
        "The schema stores unit identity and a base-unit flag, not conversion factors or the number of pieces in each package.",
        "G/KG and ML/L are seeded mass/volume references; EA/BOX/PACK/BOTTLE are counts of distinct selling/packaging units, not interchangeable piece counts.",
    ],
    "suppliers": [
        "The supplier master identifies supply partners; supplier_products identifies which stock items each partner offers.",
        "supplier_type is a controlled classification; country, brand and reference costs do not establish verified origin/current quotes.",
        "Disabling a supplier retains historical purchase and receipt relationships.",
    ],
    "customers": [
        "One profile can have many sales and points transactions. Sales with NULL customer_id are valid anonymous receipts.",
        "Customer profiles, customers who purchased in a period, and receipt coverage are different measures; derive buyers from the chosen sales scope.",
        "Phone and customer code uniqueness apply only to non-NULL values; full_name and email are not unique identifiers.",
        "Contact information and date_of_birth are personal data. marketing_consent describes marketing permission independently of purchase eligibility.",
    ],
    "employees": [
        "Staff identifiers trace responsibility for shifts, sales, receiving, production, waste and returns; role_name is free text rather than an authorization enum.",
        "Employment dates and is_active are independent fields; SQL does not enforce hired_on <= terminated_on or update activation automatically.",
        "Employees are a personnel master; use shifts for recorded work periods rather than inferring attendance from an employee record.",
    ],
    "allergens": [
        "This table defines allergen concepts. Product associations and verification are in product_allergens.",
        "Neither absence of an association nor is_confirmed=false proves a product is allergen-free; verify recipes, supplier evidence and cross-contact conditions.",
    ],
    "stock_items": [
        "Inventory identity is stock_item_id; menu identity is products.product_id. Inputs, packaging and saleable finished/retail goods share the inventory master.",
        "Balances and replenishment thresholds use the item's base_uom_id. The current ledger writers use base quantities; other unit records require explicit conversion.",
        "Balances are derived from stock_movements; there is no balance snapshot column on stock_items.",
        "Tracking flags express requested lot/expiry handling but do not add NOT NULL constraints to referencing lot/date fields.",
    ],
    "products": [
        "Historical revenue uses sale_items.unit_price and product_name_snapshot, not current menu prices or names.",
        "Current selling eligibility requires is_active=true, unit_price>0 and an inclusive available_from/available_to window when those dates are present.",
        "A stock_item_id mapping is optional and unique when present; prepared drinks may consume recipe ingredients instead of inventory-held drink stock.",
        "RETAIL includes packaged takeaway sets; product_type is not a substitute for product_categories. Quantities of boxes/sets are not counts of individual pastries.",
    ],
    "supplier_products": [
        "The supplier/item pair is unique. Prices are reference observations, not binding current quotes or purchase-order snapshots.",
        "Check currency_code and purchasing/packaging units before comparing reference costs. No general packaging conversion is enforced by this schema.",
        "The current receiving workflow updates last_known_unit_cost from actual goods receipt costs; the table has no quote-history timestamp/version.",
    ],
    "product_allergens": [
        "The product/allergen pair is the composite primary key; neither product_id nor allergen_id is individually unique here.",
        "is_confirmed distinguishes verified from unverified associations; record evidence in notes and do not interpret false as absence of an allergen.",
    ],
    "recipes": [
        "A recipe version is unique within its product. Its ingredient quantities describe one whole batch yielding yield_quantity in yield_uom_id.",
        "The current preparation workflow selects active versions effective on the local business date, ordering latest effective_from then recipe_id.",
        "Validity end dates are inclusive; NULL effective_to is unbounded. SQL allows overlapping active versions and does not enforce a single active recipe per product.",
    ],
    "recipe_items": [
        "Ingredient requirement for scaled output = recipe_items.quantity * requested output / recipes.yield_quantity, after unit compatibility is checked.",
        "The recipe/item pair is unique. Optional inputs may be omitted; actual usage must be read from production_consumptions or inventory movements.",
        "There is no unit-conversion table; current preparation logic assumes recipe input quantities are compatible with stock base units.",
    ],
    "purchase_orders": [
        "Status describes supplier-order fulfilment. Draft/cancelled orders are not received inventory; receiving is represented by goods_receipts and positive receipt movements.",
        "An order can have multiple lines and multiple receiving events. Compare compatible received line quantities with ordered quantities rather than multiplying header counts through joins.",
        "currency_code applies to expected costs on its order lines. A CHECK on allowed status values does not enforce state transitions or automatically reconcile received quantities.",
    ],
    "purchase_order_items": [
        "Each purchase-order/stock-item pair is unique. Order lines snapshot ordered quantity and expected price; later supplier reference-price changes do not rewrite that snapshot.",
        "Extended expected cost = ordered_quantity * expected_unit_cost when known; currency comes from the order header and unit from the line.",
        "Goods receipt lines can reference one order line more than once; use compatible quantities to detect partial/over receipts. SQL does not cap received quantity at ordered quantity.",
    ],
    "goods_receipts": [
        "The receipt header records one arrival event; actual quantities, costs and lots are in goods_receipt_items.",
        "purchase_order_id is optional, so not every receipt originates from a recorded PO. Receipt number and supplier_invoice_number serve different purposes.",
        "A receiving header can have many lines/lots. Header event counts must be aggregated separately from receipt-line quantities.",
    ],
    "inventory_lots": [
        "The stock-item/lot-code pair is unique. Lots are item-specific and do not themselves store branch stock balances.",
        "Use movement sums by branch/item/lot for stock on hand; an inventory_lots record does not prove positive available stock.",
        "The current workflow allocates first-expiring lots first (FEFO), with unspecified expiry last. A lot is treated as expired when expires_at < local business date.",
        "Manufacturing, receiving and expiry fields are DATEs. Only expires_at >= manufactured_at when both exist is enforced; NULL dates remain possible.",
        "Locally produced lot cost derives from input costs/output quantity. Cost completeness must be checked; the opening-data SQL aggregate and current runtime do not handle missing input costs identically.",
    ],
    "goods_receipt_items": [
        "This is a receipt-line/allocation grain, not a supplier-order header grain. Multiple lines may reference the same order line or stock item.",
        "Extended actual receipt cost = received_quantity * actual_unit_cost when cost, units and currency are known.",
        "Foreign keys validate referenced existence only; item/lot/order-line consistency and receipt quantity limits require application/data-quality checks.",
    ],
    "stock_movements": [
        "Inventory as of an instant = SUM(quantity_delta) for the required branch/item/lot and occurred_at <= cutoff, after unit compatibility is established.",
        "Movement type describes the expected direction, but SQL only checks quantity_delta <> 0; it does not enforce a type/sign match or nonnegative resulting stock.",
        "The ledger is intended to record events without rewriting history; SQL does not enforce immutability.",
        "source_type/source_id form a polymorphic application link, not an SQL foreign key. Ingredient consumption and finished-product sales can create multiple movements for one document.",
        "Current writers produce goods receipt, production consumption/output, sale, return and waste events. Transfer/adjustment categories are permitted but no complete transfer-pair workflow is defined.",
    ],
    "production_batches": [
        "Use actual produced_quantity for output and planned_quantity for the target; both are expressed in uom_id and should not be counted interchangeably.",
        "For completed-output analysis, establish a COMPLETED status and completed_at period scope; the schema also permits PLANNED, IN_PROGRESS and CANCELLED.",
        "Allowed statuses are not an enforced transition graph. SQL does not enforce recipe/product consistency, actual <= planned, timestamp ordering, or completion timestamps for completed status.",
        "Actual input quantities/costs are in production_consumptions; inventory consumption/output effects are recorded separately in stock_movements. Avoid counting both representations twice.",
    ],
    "production_consumptions": [
        "An allocation belongs to a batch, stock item and optionally a lot. Use quantity_used in its unit to compare with recipe requirements at the same output scale.",
        "Known input cost = SUM(quantity_used * unit_cost) over compatible units/currency; unknown unit_cost makes complete batch costing uncertain.",
        "The unique batch/item/lot tuple allows repeated tuples containing NULL lot under PostgreSQL's default NULL-distinct uniqueness semantics.",
        "Consumption quantities are positive; the corresponding inventory ledger deltas are negative. These are two representations of the same operational consumption.",
    ],
    "promotions": [
        "Offer selection uses is_active and inclusive validity timestamps. Current usage limits count sale_promotions records for the offer across receipts.",
        "PERCENT discount is rounded per eligible line; FIXED_AMOUNT is capped at eligible merchandise value and applied to the first eligible line by the current writer.",
        "The current sales writer supports PERCENT and FIXED_AMOUNT calculations and requires explicit promotion_products eligibility rows. An empty eligibility list does not imply all products eligible in that writer.",
        "BUNDLE and LOYALTY_REDEMPTION are allowed schema values; their standalone offer calculations are not implemented here. SQL does not enforce percent <=100 or live max_uses compliance.",
    ],
    "promotion_products": [
        "The offer/product pair is a composite primary key and represents explicit eligibility.",
        "There is no benefit amount on this mapping; configured benefit is in promotions and actual application is in sale_promotions/sale_items.",
    ],
    "sales": [
        "One receipt can have many lines, payments, offers, returns and points movements. Aggregate receipt totals before joining detail tables to avoid fan-out duplication.",
        "Intended receipt reconciliation: total_amount = subtotal - discount_total + tax_total. Current monetary writer rounds to two decimals using ROUND_HALF_UP and records tax_total=0; SQL does not enforce this identity.",
        "Discount totals include promotions plus loyalty redemption; SUM(sale_promotions.discount_amount) alone can be less than sales.discount_total.",
        "Return processing changes status to PARTIALLY_REFUNDED or REFUNDED without changing original receipt totals. State the status scope and subtract completed returns separately when reporting refunds-adjusted amounts.",
        "completed_at defines completion-based reporting; opened_at defines arrival/opening-based reporting. Neither the earliest receipt nor the absence of receipt rows defines a branch's opening date; use branches.opening_date.",
    ],
    "sale_items": [
        "Current line reconciliation: line_total = quantity * unit_price - discount_amount. Prices/names/units are sale-time values, not the current menu.",
        "The schema allows repeated product lines on one receipt; sale_id/product_id is not a unique pair. Line count and quantity sold are different measures.",
        "Line discounts include a proportional share of loyalty reductions with a rounding remainder allocated to the final line; no separate per-line tax is stored.",
        "Current zero-tax writer reconciles SUM(line_total) to sales.total_amount. SQL does not enforce that equality or that discount_amount <= gross line value.",
        "Original line quantities/totals remain after a return; join/aggregate completed return_items separately for returns-adjusted product measures. Summing pieces, boxes and packages together is not a count of individual pastries.",
    ],
    "sale_promotions": [
        "The receipt/offer pair is unique and records an actual application amount rather than the offer's configured discount_value.",
        "Current loyalty redemption does not create a sale_promotions row; use the receipt/line discounts and loyalty_transactions to understand the full discount.",
        "This table supports offer usage counts, but SQL does not enforce max_uses or original offer eligibility/window after the fact.",
    ],
    "payments": [
        "One receipt may have multiple tender records, including failed/pending attempts. Specify payment status and currency when aggregating collections.",
        "The current writer creates a CAPTURED payment for the receipt total. A full return marks captured payments REFUNDED, while a partial return can leave original amount/status unchanged.",
        "Actual refund amounts are in completed returns and return_items; payments.amount is not a refund ledger or automatically a net-cash amount.",
        "Only CASH payments create SALE_CASH_IN drawer movements; noncash tender is not drawer cash. SQL does not reconcile payment sums to receipt totals automatically.",
    ],
    "loyalty_transactions": [
        "Customer points balance as of an instant = SUM(points_delta) through occurred_at, including EARN, REDEEM, ADJUST and EXPIRE.",
        "Current application policy earns floor(total_amount / 10000 VND) points; redemption uses 100 points per 10000 VND and caps the discount at eligible 50% of the post-promotion amount, subject to available points.",
        "Expected signs are positive EARN and negative REDEEM/EXPIRE, with either sign for ADJUST. SQL only enforces a nonzero change and does not prevent a negative accumulated balance.",
        "The current return workflow does not reverse prior earned/redeemed points; account for this limitation when analyzing loyalty after returns.",
    ],
    "returns": [
        "One return case belongs to one original receipt and can have multiple lines; one receipt can have multiple return cases.",
        "For processed refunds, use COMPLETED cases and returned_at. Their refund_total is separate from the preserved original sales.total_amount.",
        "Intended header/line reconciliation is refund_total = SUM(return_items.refund_amount); SQL does not enforce the equality.",
        "Current workflow returns an entire selected sale line once; the schema can represent partial/multiple returns. Validate accumulated returned quantities against the original line and distinguish restocking from refunding.",
    ],
    "return_items": [
        "Returned quantity uses the original sale line's unit; refund_amount is an extended line amount. This table has no explicit unit or product column.",
        "SQL validates references and positive quantity/nonnegative refund only; it does not ensure the line belongs to the return header's receipt or cap accumulated returns/refunds.",
        "Eligible restocking must also have a RETURN_IN inventory event; the restockable flag itself does not modify stock. Only applicable completed return cases should affect processed-return reporting.",
    ],
    "waste_records": [
        "Waste quantity is positive; the associated WASTE ledger movement is negative. Counting records measures events rather than quantity or currency loss.",
        "Reasons are controlled values; notes hold additional explanation. The current automatic workflow records EXPIRED events, while the other reasons remain permitted categories.",
        "Waste has no stored amount/unit_cost field; loss valuation requires an appropriate historical lot/movement cost and compatible quantity units. NULL cost is not zero loss.",
    ],
    "shifts": [
        "A shift records an employee/till period at a branch. SQL permits overlapping shifts and does not require closed_at/counted_cash when status=CLOSED.",
        "Expected drawer cash = opening_cash + SUM(FLOAT_IN, SALE_CASH_IN, OTHER_IN amounts) - SUM(CASH_OUT, REFUND_OUT, OTHER_OUT amounts). Include opening float only once.",
        "counted_cash normally denotes closing cash, but the current application writes the expected formula value, so its difference from expected cash does not independently measure physical cash accuracy.",
    ],
    "cash_movements": [
        "Amounts are always positive magnitudes; assign inflow/outflow signs from movement_type when deriving drawer balance.",
        "Keep opening_cash on the shift header separate from additional FLOAT_IN movements to avoid counting the starting float twice.",
        "Cash receipts and refunds may link to a sale; noncash payments do not belong in this drawer ledger. The table does not enforce sale/payment consistency.",
    ],
}


for _rules in TABLE_RULES.values():
    _rules.extend(ROW_AUDIT_RULES)
