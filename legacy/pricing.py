"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_ORDER_THRESHOLD = 1000
MEDIUM_ORDER_THRESHOLD = 500
CUSTOMER_DISCOUNT_RATES = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_THRESHOLD = 300
SPRING_PROMO_DISCOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
LOCAL_DELIVERY_FEE = 0
NATIONAL_FREE_DELIVERY_FEE = 0
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DISCOUNTED_DELIVERY_FEE = 100
INTERNATIONAL_DELIVERY_FEE = 150

REGION_DELIVERY_FEES = {
    "local": (LOCAL_DELIVERY_FEE, LOCAL_DELIVERY_FEE),
    "national": (NATIONAL_FREE_DELIVERY_FEE, NATIONAL_DELIVERY_FEE),
}
DEFAULT_DELIVERY_FEES = (
    INTERNATIONAL_DISCOUNTED_DELIVERY_FEE,
    INTERNATIONAL_DELIVERY_FEE,
)


def _calculate_line_total(item):
    quantity = item["quantity"]
    price = item["price"]
    if quantity <= 0 or price <= 0:
        return 0
    line = price * quantity
    if quantity >= BULK_QUANTITY_THRESHOLD:
        line -= line * BULK_DISCOUNT_RATE
    return line


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNT_RATES.get(customer_type)
    if not rates:
        return total
    high_rate, medium_rate = rates
    if total > HIGH_ORDER_THRESHOLD:
        return total - total * high_rate
    if total > MEDIUM_ORDER_THRESHOLD:
        return total - total * medium_rate
    return total


def _apply_promo_discount(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING" and total > SPRING_PROMO_THRESHOLD:
        return total - SPRING_PROMO_DISCOUNT
    return total


def _calculate_delivery(total, region):
    above_threshold_fee, standard_fee = REGION_DELIVERY_FEES.get(region, DEFAULT_DELIVERY_FEES)
    if total > FREE_DELIVERY_THRESHOLD:
        return above_threshold_fee
    return standard_fee


def calculate_order_total(items, customer_type, promo_code, region):
    total = sum(_calculate_line_total(item) for item in items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_discount(total, promo_code)
    delivery = _calculate_delivery(total, region)
    return round(max(0, total + delivery), 2)
