@web_bp.post("/checkout")
def finish_checkout():
    with session_scope() as db:
        products = list_products(db)
        items = _cart_items(products)
        payload = [
            {"product_id": item["product"].id, "quantity": item["quantity"]} for item in items
        ]
        order = create_order(db, payload, request.form.get("customer_name"))
        order_id = order.id

    session["cart"] = {}
    return redirect(url_for("success.index", order_id=order_id))
