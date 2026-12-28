from db import get_connection


def get_product(name: str):
    """Find products by name."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT name, price, stock FROM products WHERE name ILIKE %s",
            (f"%{name}%",),
        ).fetchall()


def get_order(order_number: str, email: str):
    """Get an order only if the email matches its owner."""
    with get_connection() as conn:
        order = conn.execute(
            """
            SELECT o.order_number, o.status, o.delivered_at
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            WHERE o.order_number = %s AND lower(c.email) = lower(%s)
            """,
            (order_number.strip().upper(), email.strip()),
        ).fetchone()
    return order or {"error": "No order found for these details."}


def _find_item(conn, order_number: str, email: str, product_name: str):
    return conn.execute(
        """
        SELECT oi.id, p.name, o.status, rr.status AS return_status,
               CURRENT_DATE - o.delivered_at AS days
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        JOIN order_items oi ON oi.order_id = o.id
        JOIN products p ON p.id = oi.product_id
        LEFT JOIN return_requests rr ON rr.order_item_id = oi.id
        WHERE o.order_number = %s AND lower(c.email) = lower(%s)
          AND p.name ILIKE %s
        """,
        (order_number.strip().upper(), email.strip(), f"%{product_name.strip()}%"),
    ).fetchone()


def _policy(item):
    if not item:
        return {"eligible": False, "reason": "No matching item found."}
    if item["return_status"]:
        return {"eligible": False, "reason": f"Return already {item['return_status']}."}
    if item["status"] != "delivered":
        return {"eligible": False, "reason": "Order is not delivered yet."}
    if item["days"] > 14:
        return {"eligible": False, "reason": "14-day return window has passed."}
    return {"eligible": True, "reason": "Item can be returned."}


def check_return_policy(order_number: str, email: str, product_name: str):
    """Use this for ANY question about the status of an existing return,
    and to check if an item can be returned."""
    with get_connection() as conn:
        return _policy(_find_item(conn, order_number, email, product_name))


def create_return_request(order_number: str, email: str, product_name: str, reason: str):
    """Create a pending return request. Staff must approve it."""
    with get_connection() as conn:
        item = _find_item(conn, order_number, email, product_name)
        result = _policy(item)
        if not result["eligible"]:
            return result
        conn.execute(
            "INSERT INTO return_requests (order_item_id, reason) VALUES (%s, %s)",
            (item["id"], reason),
        )
    return {"created": True, "status": "pending staff approval"}