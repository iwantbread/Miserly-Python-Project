
from datetime import date, timedelta
from decimal import Decimal
import DatabaseModule as db


class Purchase:
    def __init__(self, item, store, price: Decimal,
                 quantity: int, date: date, purchase_id=None):
        self.item = item
        self.store = store
        self.price = price
        self.quantity = quantity
        self.date = date
        self.purchase_id = purchase_id

    def calculate_total(self):
        return self.price * self.quantity


def add_purchase(connection, user_id, item, store,
                 price, quantity, purchase_date):

    price = Decimal(str(price))

    if not item.strip():
        raise ValueError("Item cannot be empty")

    if not store.strip():
        raise ValueError("Store cannot be empty")

    if not price.is_finite() or price <= 0:
        raise ValueError("Price must be greater than zero")

    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Quantity must be a positive integer")

    purchase = Purchase(
        item, store, price, quantity, purchase_date
    )

    purchase.purchase_id = db.add_purchase(
        connection,
        user_id,
        item=purchase.item,
        amount=str(purchase.price),
        quantity=purchase.quantity,
        purchased_on=purchase.date.isoformat(),
        purchase_location=purchase.store
    )

    return purchase


def get_purchases(connection, user_id):
    rows = db.fetch_purchases(connection, user_id)

    shopping_basket = []

    for row in rows:
        purchase = Purchase(
            item=row["item"],
            store=row["purchase_location"],
            price=Decimal(row["amount_cents"]) / Decimal("100"),
            quantity=row["quantity"],
            date=date.fromisoformat(row["purchased_on"]),
            purchase_id=row["id"]
        )

        shopping_basket.append(purchase)

    return shopping_basket


def basket_total(basket):
    amount = Decimal("0.00")

    for purchase in basket:
        amount += purchase.calculate_total()

    return amount


# Calculate spending between two dates
def weekly_total(shopping_basket, start_date, end_date):
    weekly_purchases = []

    for purchase in shopping_basket:
        if start_date <= purchase.date <= end_date:
            weekly_purchases.append(purchase)

    return basket_total(weekly_purchases)


# Calculate spending for Monday to Sunday
def current_week_total(connection, user_id):
    today = date.today()

    start_date = today - timedelta(days=today.weekday())
    end_date = start_date + timedelta(days=6)

    shopping_basket = get_purchases(connection, user_id)

    return weekly_total(
        shopping_basket, start_date, end_date
    )


def edit_purchase(connection, user_id, purchase_id, **changes):
    return db.update_purchase(
        connection, user_id, purchase_id, **changes
    )


def delete_purchase(connection, user_id, purchase_id):
    return db.delete_purchase(
        connection, user_id, purchase_id
    )