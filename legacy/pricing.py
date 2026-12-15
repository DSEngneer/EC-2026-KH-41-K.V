"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

MEDIUM_ORDER_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000

# (Щоб не розписувати різні типи клієнтів, а так правила ті ж самі).
CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.1),
    "vip": (0.1, 0.15),
    "staff": (0.15, 0.2),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_COST = 60
INTERNATIONAL_DELIVERY_COST = 150
INTERNATIONAL_DELIVERY_COST_ABOVE_THRESHOLD = 100


def _items_subtotal(items):
    total = 0
    for item in items:
        if item["quantity"] <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_QUANTITY:
            line = line - line * BULK_DISCOUNT
        total = total + line
    return total


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    medium_rate, large_rate = rates
    if total > LARGE_ORDER_THRESHOLD:
        return total - total * large_rate
    if total > MEDIUM_ORDER_THRESHOLD:
        return total - total * medium_rate
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    is_free = total > FREE_DELIVERY_THRESHOLD
    if region == "national":
        return 0 if is_free else NATIONAL_DELIVERY_COST
    if is_free:
        return INTERNATIONAL_DELIVERY_COST_ABOVE_THRESHOLD
    return INTERNATIONAL_DELIVERY_COST


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
