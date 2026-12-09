from contextlib import closing
from datetime import date
from decimal import Decimal

import DatabaseModule as db
import spending_tracker as st


with closing(db.get_connection(":memory:")) as conn:
    db.create_tables(conn)

    user_id = db.register_user(
        conn, "Test", "User", 25, "test@example.com", "password123"
    )

    purchase = st.add_purchase(
        conn,
        user_id,
        "Bread",
        "Lidl",
        Decimal("2.10"),
        3,
        date.today()
    )

    print("Purchase added:", purchase.purchase_id)

    purchases = st.get_purchases(conn, user_id)

    for purchase in purchases:
        print(
            purchase.item,
            purchase.store,
            purchase.quantity,
            purchase.calculate_total()
        )

    print("Weekly spending:", st.current_week_total(conn, user_id))

        # Test editing the quantity
    st.edit_purchase(
        conn, user_id, purchase.purchase_id, quantity=5
    )

    print("After editing:", st.current_week_total(conn, user_id))

    # Test deleting the purchase
    st.delete_purchase(conn, user_id, purchase.purchase_id)

    print("After deleting:", st.current_week_total(conn, user_id))