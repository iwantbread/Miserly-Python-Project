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

    result = connection.execute(
        query,
        (
            user_id,
            start_of_week.isoformat(),
            end_of_week.isoformat()
        )
    ).fetchone()

    total_cents = result["total_spent"] or 0
    number_of_purchases = result["number_of_purchases"]

    average_daily = total_cents / 100 / 7

    return {
        "total_spent": total_cents / 100,
        "number_of_purchases": number_of_purchases,
        "average_daily": average_daily
    }


def compare_weekly_spending(connection, user_id):
    """
    Compare spending this week with last week.
    """

    today = date.today()

    # Start and end of this week (Monday to Sunday)
    start_this_week = today - timedelta(days=today.weekday())
    end_this_week = start_this_week + timedelta(days=6)

    # Start and end of last week
    start_last_week = start_this_week - timedelta(days=7)
    end_last_week = start_this_week - timedelta(days=1)

    query = """
        SELECT
            SUM(CASE
                WHEN purchased_on >= ? AND purchased_on <= ?
                THEN amount_cents ELSE 0
            END) AS this_week,

            SUM(CASE
                WHEN purchased_on >= ? AND purchased_on <= ?
                THEN amount_cents ELSE 0
            END) AS last_week

        FROM purchases
        WHERE user_id = ?
    """

    result = connection.execute(
        query,
        (
            start_this_week.isoformat(),
            end_this_week.isoformat(),
            start_last_week.isoformat(),
            end_last_week.isoformat(),
            user_id
        )
    ).fetchone()

    this_week = result["this_week"] or 0
    last_week = result["last_week"] or 0

    difference = this_week - last_week

    return {
        "this_week": this_week / 100,
        "last_week": last_week / 100,
        "difference": difference / 100
    }
