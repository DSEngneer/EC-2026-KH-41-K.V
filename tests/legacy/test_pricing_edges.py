"""Граничні випадки `calculate_order_total`.

Один тест на одну поведінку. Клієнт "guest" не має знижок, регіон "local"
не має доставки, тому в таких тестах перевіряється лише одне правило.
"""

from legacy.pricing import calculate_order_total


def test_empty_order_costs_nothing():
    assert calculate_order_total([], "guest", None, "local") == 0


def test_line_with_zero_quantity_is_ignored():
    items = [{"price": 100, "quantity": 0}, {"price": 50, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 50.0


def test_line_with_negative_price_is_ignored():
    items = [{"price": -100, "quantity": 2}, {"price": 50, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 50.0


def test_nine_items_in_a_line_get_no_bulk_discount():
    items = [{"price": 10, "quantity": 9}]

    assert calculate_order_total(items, "guest", None, "local") == 90.0


def test_ten_items_in_a_line_get_five_percent_bulk_discount():
    items = [{"price": 10, "quantity": 10}]

    assert calculate_order_total(items, "guest", None, "local") == 95.0


def test_regular_order_of_exactly_500_gets_no_discount():
    items = [{"price": 500, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_order_above_500_gets_five_percent():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 570.0


def test_regular_order_of_exactly_1000_gets_medium_discount():
    items = [{"price": 1000, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_order_above_1000_gets_ten_percent():
    items = [{"price": 2000, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 1800.0


def test_vip_order_above_500_gets_ten_percent():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_staff_order_above_500_gets_fifteen_percent():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_order_above_1000_gets_twenty_percent():
    items = [{"price": 2000, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 1600.0


def test_unknown_customer_type_gets_no_discount():
    items = [{"price": 2000, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 2000.0


def test_welcome_promo_gives_five_percent():
    items = [{"price": 200, "quantity": 1}]

    assert calculate_order_total(items, "guest", "WELCOME", "local") == 190.0


def test_spring_promo_subtracts_50_above_300():
    items = [{"price": 400, "quantity": 1}]

    assert calculate_order_total(items, "guest", "SPRING", "local") == 350.0


def test_spring_promo_does_not_apply_at_exactly_300():
    items = [{"price": 300, "quantity": 1}]

    assert calculate_order_total(items, "guest", "SPRING", "local") == 300.0


def test_unknown_promo_code_is_ignored():
    items = [{"price": 200, "quantity": 1}]

    assert calculate_order_total(items, "guest", "SUMMER", "local") == 200.0


def test_national_delivery_is_paid_at_exactly_800():
    items = [{"price": 800, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_national_delivery_is_free_above_800():
    items = [{"price": 900, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 900.0


def test_international_delivery_costs_100_above_800():
    items = [{"price": 900, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "international") == 1000.0


def test_total_is_rounded_to_cents():
    items = [{"price": 0.1, "quantity": 3}]

    assert calculate_order_total(items, "guest", None, "local") == 0.3
