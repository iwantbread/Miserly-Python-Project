from datetime import date, timedelta

def weekly_spending_summary(connection, user_id):
    """
    Calculate the user's spending summary for the current week.
    """

    today = date.today()

    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    query = """
        SELECT
            SUM(amount_cents) AS total_spent,
            COUNT(*) AS number_of_purchases
        FROM purchases
        WHERE user_id = ?
        AND purchased_on >= ?
        AND purchased_on <= ?
    """

    # Execute the query
    result = connection.execute(
        query,
        (
            user_id,
            start_of_week.isoformat(),
            end_of_week.isoformat()
        )
    ).fetchone()

    # Get the results
    total_cents = result["total_spent"] or 0
    number_of_purchases = result["number_of_purchases"]

    # Calculate average daily spending
    average_daily = total_cents / 100 / 7

    # Return the summary
    return {
        "total_spent": total_cents / 100,
        "number_of_purchases": number_of_purchases,
        "average_daily": average_daily
    }
