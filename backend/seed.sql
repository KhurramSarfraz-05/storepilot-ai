INSERT INTO products (name, price, stock) VALUES
  ('Wireless Mouse', 15.00, 25),
  ('USB-C Charger', 20.00, 0),
  ('Laptop Stand', 35.00, 8);
INSERT INTO customers (name, email) VALUES
  ('Alice Brown', 'alice@example.com'),
  ('John Smith', 'john@example.com');
INSERT INTO orders (order_number, customer_id, status, delivered_at) VALUES
  ('SP1001', 1, 'delivered', CURRENT_DATE - 3),
  ('SP1002', 1, 'shipped', NULL),
  ('SP1003', 2, 'delivered', CURRENT_DATE - 30);
INSERT INTO order_items (order_id, product_id, quantity) VALUES
  (1, 1, 1), (2, 3, 1), (3, 2, 2);
