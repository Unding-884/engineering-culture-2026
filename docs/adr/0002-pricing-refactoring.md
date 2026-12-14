# ADR 0002: Refactoring `legacy/pricing.py` Without Behavior Changes

- **Status:** Accepted
- **Date:** `<2026-12-14>`
- **Author(s):** `<Your Name>`
- **Issue:** `https://github.com/Unding-884/engineering-culture-2026/issues/14`
- **PR:** `https://github.com/Unding-884/engineering-culture-2026/pull/15`

## Context

`legacy/pricing.py` contained `calculate_order_total()`, which had three maintainability issues:
1. **Duplication:** Three nearly identical discount branches for `regular`, `vip`, and `staff` customer types.
2. **Magic numbers:** Hardcoded thresholds, rates, and delivery fees (`0.05`, `500`, `1000`, `800`, `150`, etc.) scattered inline.
3. **Deep nesting:** Up to 3 levels of nested `if` statements inside loops and branches.

We needed to clean up the module without changing any existing pricing, discount, or delivery behavior.

## Decision

Refactor `legacy/pricing.py` using:
- **Lookup tables:** `CUSTOMER_DISCOUNT_RATES` and `REGION_DELIVERY_FEES` to replace duplicated conditional branches.
- **Module-level `UPPERCASE` constants:** Named constants for all thresholds, discount rates, and delivery fees.
- **Small single-purpose helpers with early returns:** `_calculate_line_total`, `_apply_customer_discount`, `_apply_promo_discount`, and `_calculate_delivery`, keeping conditional nesting to at most 1 level.

## Consequences

### Positive
- Adding or adjusting a customer tier, promo rule, or delivery region only requires updating a constant or mapping.
- Shallow nesting makes each calculation step easy to read and unit test independently.
- Exact floating-point operations and boundary conditions (`>`, `>=`, clamping to `0`, `round(..., 2)`) are preserved.

### Negative / Trade-offs
- Slightly more functions in the module compared to a single monolithic function, though each helper is short and self-contained.