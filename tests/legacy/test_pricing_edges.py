from legacy.pricing import calculate_order_total


def test_empty_items_returns_zero():
    assert calculate_order_total([], "regular", None, "local") == 0


def test_zero_quantity_item_is_ignored():
    items = [{"price": 100, "quantity": 0}]
    assert calculate_order_total(items, "regular", None, "local") == 0


def test_negative_price_item_is_ignored():
    items = [{"price": -50, "quantity": 2}]
    assert calculate_order_total(items, "regular", None, "local") == 0


def test_single_item_with_quantity_one():
    items = [{"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100


def test_nine_items_have_no_bulk_discount():
    items = [{"price": 10, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 90


def test_ten_items_receive_five_percent_bulk_discount():
    items = [{"price": 10, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 95


def test_regular_discount_does_not_apply_at_500_threshold():
    items = [{"price": 500, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 500


def test_regular_discount_applies_above_500_and_above_1000():
    assert calculate_order_total([{"price": 600, "quantity": 1}], "regular", None, "local") == 570
    assert calculate_order_total([{"price": 1000, "quantity": 1}], "regular", None, "local") == 950
    assert calculate_order_total([{"price": 2000, "quantity": 1}], "regular", None, "local") == 1800


def test_vip_staff_and_unknown_customer_types():
    assert calculate_order_total([{"price": 600, "quantity": 1}], "vip", None, "local") == 540
    assert calculate_order_total([{"price": 2000, "quantity": 1}], "staff", None, "local") == 1600
    assert calculate_order_total([{"price": 2000, "quantity": 1}], "guest", None, "local") == 2000


def test_promo_codes_welcome_spring_and_non_applicable():
    assert (
        calculate_order_total([{"price": 100, "quantity": 1}], "regular", "WELCOME", "local") == 95
    )
    assert (
        calculate_order_total([{"price": 400, "quantity": 1}], "regular", "SPRING", "local") == 350
    )
    assert (
        calculate_order_total([{"price": 300, "quantity": 1}], "regular", "SPRING", "local") == 300
    )


def test_shipping_thresholds_for_national_and_international():
    assert calculate_order_total([{"price": 800, "quantity": 1}], "guest", None, "national") == 860
    assert calculate_order_total([{"price": 801, "quantity": 1}], "guest", None, "national") == 801
    assert (
        calculate_order_total([{"price": 800, "quantity": 1}], "guest", None, "international")
        == 950
    )
    assert (
        calculate_order_total([{"price": 801, "quantity": 1}], "guest", None, "international")
        == 901
    )
