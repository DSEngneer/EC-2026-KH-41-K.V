"""Власні тести на межі `calculate_order_total`.

Перевіряємо лише публічну функцію: допоміжні функції модуля тут не імпортуються,
тому тести переживають будь-який рефакторинг. Очікувані значення пораховані
вручну, а не взяті з того, що функція повертає зараз. Один тест перевіряє одну
поведінку.
"""

import pytest

from legacy.pricing import calculate_order_total


def line(price, quantity=1):
    return {"price": price, "quantity": quantity}


# --- Позиції замовлення ---


def test_empty_order_costs_nothing():
    assert calculate_order_total([], "regular", None, "local") == 0


def test_item_with_zero_quantity_is_ignored():
    assert calculate_order_total([line(100, 0)], "regular", None, "local") == 0


def test_item_with_negative_quantity_is_ignored():
    items = [line(100, -2), line(30, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 30


def test_item_with_negative_price_is_ignored():
    items = [line(-50, 2), line(100, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 100


def test_item_with_zero_price_adds_nothing():
    items = [line(0, 5), line(40, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 40


def test_single_item_with_quantity_one_costs_its_price():
    assert calculate_order_total([line(100)], "regular", None, "local") == 100


def test_lines_are_summed():
    items = [line(10, 2), line(5, 4)]

    assert calculate_order_total(items, "regular", None, "local") == 40


# --- Знижка за кількістю ---


def test_nine_items_in_a_line_get_no_bulk_discount():
    assert calculate_order_total([line(10, 9)], "regular", None, "local") == 90


def test_ten_items_in_a_line_get_five_percent_off():
    assert calculate_order_total([line(10, 10)], "regular", None, "local") == 95


def test_bulk_discount_counts_quantity_of_one_line_not_of_the_order():
    items = [line(10, 5), line(10, 5)]

    assert calculate_order_total(items, "regular", None, "local") == 100


# --- Знижка за типом клієнта ---


@pytest.mark.parametrize(
    ("customer", "expected"),
    [("regular", 500), ("vip", 500), ("staff", 500)],
)
def test_order_of_exactly_500_gets_no_customer_discount(customer, expected):
    assert calculate_order_total([line(500)], customer, None, "local") == expected


@pytest.mark.parametrize(
    ("customer", "expected"),
    [("regular", 570), ("vip", 540), ("staff", 510)],
)
def test_order_of_600_gets_medium_customer_discount(customer, expected):
    assert calculate_order_total([line(600)], customer, None, "local") == expected


@pytest.mark.parametrize(
    ("customer", "expected"),
    [("regular", 950), ("vip", 900), ("staff", 850)],
)
def test_order_of_exactly_1000_still_gets_only_medium_discount(customer, expected):
    assert calculate_order_total([line(1000)], customer, None, "local") == expected


@pytest.mark.parametrize(
    ("customer", "expected"),
    [("regular", 1800), ("vip", 1700), ("staff", 1600)],
)
def test_order_of_2000_gets_large_customer_discount(customer, expected):
    assert calculate_order_total([line(2000)], customer, None, "local") == expected


def test_unknown_customer_type_gets_no_discount():
    assert calculate_order_total([line(2000)], "guest", None, "local") == 2000


def test_missing_customer_type_gets_no_discount():
    assert calculate_order_total([line(2000)], None, None, "local") == 2000


# --- Промокоди ---


def test_welcome_code_gives_five_percent_off():
    assert calculate_order_total([line(200)], None, "WELCOME", "local") == 190


def test_welcome_code_applies_to_a_small_order_too():
    assert calculate_order_total([line(40)], None, "WELCOME", "local") == 38


def test_spring_code_takes_fifty_off_above_300():
    assert calculate_order_total([line(400)], None, "SPRING", "local") == 350


def test_spring_code_does_nothing_at_exactly_300():
    assert calculate_order_total([line(300)], None, "SPRING", "local") == 300


def test_spring_code_works_just_above_300():
    assert calculate_order_total([line(301)], None, "SPRING", "local") == 251


def test_unknown_promo_code_changes_nothing():
    assert calculate_order_total([line(400)], None, "BOGUS", "local") == 400


def test_promo_is_applied_after_customer_discount():
    # 600 -> 540 (vip) -> 490 (SPRING)
    assert calculate_order_total([line(600)], "vip", "SPRING", "local") == 490


def test_welcome_is_applied_after_customer_discount():
    # 600 -> 540 (vip) -> 513 (WELCOME)
    assert calculate_order_total([line(600)], "vip", "WELCOME", "local") == 513


# --- Доставка ---


def test_local_delivery_is_free():
    assert calculate_order_total([line(100)], None, None, "local") == 100


def test_national_delivery_costs_60_for_small_order():
    assert calculate_order_total([line(100)], None, None, "national") == 160


def test_international_delivery_costs_150_for_small_order():
    assert calculate_order_total([line(100)], None, None, "international") == 250


def test_national_delivery_is_not_free_at_exactly_800():
    assert calculate_order_total([line(800)], None, None, "national") == 860


def test_national_delivery_is_free_above_800():
    assert calculate_order_total([line(801)], None, None, "national") == 801


def test_international_delivery_is_150_at_exactly_800():
    assert calculate_order_total([line(800)], None, None, "international") == 950


def test_international_delivery_costs_100_above_800():
    assert calculate_order_total([line(1000)], None, None, "international") == 1100


def test_delivery_threshold_uses_total_after_discounts():
    # 850 -> 765 (vip, 10%): вже не більше 800, тож доставка платна
    assert calculate_order_total([line(850)], "vip", None, "national") == 825


# --- Округлення ---


def test_total_is_rounded_to_two_decimals():
    assert calculate_order_total([line(0.126)], None, None, "local") == 0.13
