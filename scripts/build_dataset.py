import json
import random
from pathlib import Path
from collections import Counter

random.seed(42)

items = []

def add(sql, category, difficulty):
    # Never add an identical SQL query twice
    if any(item["sql"] == sql for item in items):
        raise ValueError(f"Duplicate SQL generated: {sql}")

    items.append({
        "id": "",
        "sql": sql,
        "category": category,
        "difficulty": difficulty
    })


# --------------------------------------------------
# 1. BASIC SELECT — 20
# --------------------------------------------------

select_cases = [
    ("employees", "name"),
    ("employees", "name, salary"),
    ("employees", "id, name, age"),
    ("employees", "department_id, salary"),
    ("employees", "name, age, salary"),

    ("products", "name"),
    ("products", "name, price"),
    ("products", "id, name, stock"),
    ("products", "category, price"),
    ("products", "name, category, stock"),

    ("orders", "id"),
    ("orders", "id, total"),
    ("orders", "customer_id, status"),
    ("orders", "id, order_date, total"),
    ("orders", "customer_id, total, status"),

    ("students", "name"),
    ("students", "name, grade"),
    ("students", "id, name, age"),
    ("students", "name, department"),
    ("students", "name, grade, department"),
]

for table, columns in select_cases:
    add(
        f"SELECT {columns} FROM {table};",
        "select",
        "easy"
    )


# --------------------------------------------------
# 2. WHERE — 30
# --------------------------------------------------

where_cases = [
    ("employees", "name", "salary > 3000"),
    ("employees", "name, salary", "salary >= 5000"),
    ("employees", "name, age", "age < 30"),
    ("employees", "id, name", "age >= 40"),
    ("employees", "name", "salary BETWEEN 2000 AND 4000"),
    ("employees", "name, department_id", "department_id = 2"),
    ("employees", "name", "age != 25"),
    ("employees", "name, salary", "salary < 2500"),

    ("products", "name", "price > 100"),
    ("products", "name, price", "price <= 50"),
    ("products", "name, stock", "stock = 0"),
    ("products", "name", "stock > 20"),
    ("products", "name, category", "category = 'Electronics'"),
    ("products", "name, price", "price BETWEEN 50 AND 200"),
    ("products", "name", "category = 'Books'"),
    ("products", "name, stock", "stock <= 5"),

    ("orders", "id", "total > 500"),
    ("orders", "id, total", "total >= 1000"),
    ("orders", "id, status", "status = 'pending'"),
    ("orders", "id, total", "status = 'completed'"),
    ("orders", "id", "total BETWEEN 100 AND 300"),
    ("orders", "id, order_date", "status = 'cancelled'"),
    ("orders", "customer_id, total", "total < 50"),

    ("students", "name", "grade >= 10"),
    ("students", "name, grade", "grade >= 15"),
    ("students", "name, age", "age < 20"),
    ("students", "name", "age BETWEEN 18 AND 25"),
    ("students", "name, department", "department = 'Computer Science'"),
    ("students", "name, grade", "grade < 10"),
    ("students", "name", "department = 'Engineering'"),
]

for table, columns, condition in where_cases:
    add(
        f"SELECT {columns} FROM {table} WHERE {condition};",
        "where",
        "easy" if len(items) < 35 else "medium"
    )


# --------------------------------------------------
# 3. ORDER BY — 20
# --------------------------------------------------

order_cases = [
    ("employees", "name, salary", "salary", "ASC"),
    ("employees", "name, salary", "salary", "DESC"),
    ("employees", "name, age", "age", "ASC"),
    ("employees", "name, age", "age", "DESC"),
    ("employees", "id, name", "name", "ASC"),

    ("products", "name, price", "price", "ASC"),
    ("products", "name, price", "price", "DESC"),
    ("products", "name, stock", "stock", "ASC"),
    ("products", "name, stock", "stock", "DESC"),
    ("products", "name, category", "category", "ASC"),

    ("orders", "id, total", "total", "ASC"),
    ("orders", "id, total", "total", "DESC"),
    ("orders", "id, order_date", "order_date", "ASC"),
    ("orders", "id, order_date", "order_date", "DESC"),
    ("orders", "id, status", "status", "ASC"),

    ("students", "name, grade", "grade", "ASC"),
    ("students", "name, grade", "grade", "DESC"),
    ("students", "name, age", "age", "ASC"),
    ("students", "name, age", "age", "DESC"),
    ("students", "name, department", "department", "ASC"),
]

for table, columns, column, direction in order_cases:
    add(
        f"SELECT {columns} FROM {table} ORDER BY {column} {direction};",
        "order_by",
        "easy"
    )


# --------------------------------------------------
# 4. AGGREGATES — 25
# --------------------------------------------------

aggregate_cases = [
    ("COUNT(*)", "employees", ""),
    ("AVG(salary)", "employees", ""),
    ("MAX(salary)", "employees", ""),
    ("MIN(salary)", "employees", ""),
    ("SUM(salary)", "employees", ""),
    ("COUNT(*)", "employees", " WHERE age > 30"),

    ("COUNT(*)", "products", ""),
    ("AVG(price)", "products", ""),
    ("MAX(price)", "products", ""),
    ("MIN(price)", "products", ""),
    ("SUM(stock)", "products", ""),
    ("COUNT(*)", "products", " WHERE stock = 0"),
    ("AVG(price)", "products", " WHERE stock > 0"),

    ("COUNT(*)", "orders", ""),
    ("SUM(total)", "orders", ""),
    ("AVG(total)", "orders", ""),
    ("MAX(total)", "orders", ""),
    ("MIN(total)", "orders", ""),
    ("COUNT(*)", "orders", " WHERE status = 'pending'"),
    ("SUM(total)", "orders", " WHERE status = 'completed'"),

    ("COUNT(*)", "students", ""),
    ("AVG(grade)", "students", ""),
    ("MAX(grade)", "students", ""),
    ("MIN(grade)", "students", ""),
    ("COUNT(*)", "students", " WHERE grade >= 10"),
]

for expression, table, condition in aggregate_cases:
    add(
        f"SELECT {expression} FROM {table}{condition};",
        "aggregate",
        "medium"
    )


# --------------------------------------------------
# 5. GROUP BY — 15
# --------------------------------------------------

group_cases = [
    ("employees", "department_id", "COUNT(*)"),
    ("employees", "department_id", "AVG(salary)"),
    ("employees", "department_id", "MAX(salary)"),
    ("employees", "department_id", "MIN(salary)"),

    ("products", "category", "COUNT(*)"),
    ("products", "category", "AVG(price)"),
    ("products", "category", "MAX(price)"),
    ("products", "category", "SUM(stock)"),

    ("orders", "status", "COUNT(*)"),
    ("orders", "status", "SUM(total)"),
    ("orders", "status", "AVG(total)"),
    ("orders", "customer_id", "SUM(total)"),

    ("students", "department", "COUNT(*)"),
    ("students", "department", "AVG(grade)"),
    ("students", "department", "MAX(grade)"),
]

for table, group_column, aggregate in group_cases:
    add(
        f"SELECT {group_column}, {aggregate} FROM {table} "
        f"GROUP BY {group_column};",
        "group_by",
        "medium"
    )


# --------------------------------------------------
# 6. HAVING — 10
# --------------------------------------------------

having_cases = [
    ("employees", "department_id", "COUNT(*)", "COUNT(*) > 5"),
    ("employees", "department_id", "AVG(salary)", "AVG(salary) > 3000"),

    ("products", "category", "COUNT(*)", "COUNT(*) > 10"),
    ("products", "category", "AVG(price)", "AVG(price) > 100"),
    ("products", "category", "SUM(stock)", "SUM(stock) > 50"),

    ("orders", "status", "COUNT(*)", "COUNT(*) > 20"),
    ("orders", "customer_id", "SUM(total)", "SUM(total) > 1000"),
    ("orders", "customer_id", "COUNT(*)", "COUNT(*) >= 3"),

    ("students", "department", "COUNT(*)", "COUNT(*) > 10"),
    ("students", "department", "AVG(grade)", "AVG(grade) >= 12"),
]

for table, group_column, aggregate, having in having_cases:
    add(
        f"SELECT {group_column}, {aggregate} FROM {table} "
        f"GROUP BY {group_column} HAVING {having};",
        "having",
        "medium"
    )


# --------------------------------------------------
# 7. JOINS — 20
# --------------------------------------------------

join_cases = [
    "SELECT employees.name, departments.name FROM employees JOIN departments ON employees.department_id = departments.id;",
    "SELECT employees.name, departments.name, employees.salary FROM employees JOIN departments ON employees.department_id = departments.id;",
    "SELECT employees.id, departments.name FROM employees JOIN departments ON employees.department_id = departments.id;",
    "SELECT departments.name, employees.salary FROM employees JOIN departments ON employees.department_id = departments.id WHERE employees.salary > 3000;",
    "SELECT employees.name, departments.name FROM employees LEFT JOIN departments ON employees.department_id = departments.id;",

    "SELECT orders.id, customers.name FROM orders JOIN customers ON orders.customer_id = customers.id;",
    "SELECT orders.id, customers.name, orders.total FROM orders JOIN customers ON orders.customer_id = customers.id;",
    "SELECT customers.name, orders.total FROM orders JOIN customers ON orders.customer_id = customers.id WHERE orders.total > 500;",
    "SELECT customers.name, orders.status FROM orders JOIN customers ON orders.customer_id = customers.id;",
    "SELECT orders.id, customers.name FROM orders LEFT JOIN customers ON orders.customer_id = customers.id;",

    "SELECT students.name, departments.name FROM students JOIN departments ON students.department = departments.id;",
    "SELECT students.name, students.grade, departments.name FROM students JOIN departments ON students.department = departments.id;",
    "SELECT departments.name, students.grade FROM students JOIN departments ON students.department = departments.id WHERE students.grade >= 10;",
    "SELECT students.id, departments.name FROM students LEFT JOIN departments ON students.department = departments.id;",

    "SELECT products.name, suppliers.name FROM products JOIN suppliers ON products.supplier_id = suppliers.id;",
    "SELECT products.name, products.price, suppliers.name FROM products JOIN suppliers ON products.supplier_id = suppliers.id;",
    "SELECT suppliers.name, products.stock FROM products JOIN suppliers ON products.supplier_id = suppliers.id;",
    "SELECT products.name, suppliers.name FROM products LEFT JOIN suppliers ON products.supplier_id = suppliers.id;",
    "SELECT products.name, suppliers.name FROM products JOIN suppliers ON products.supplier_id = suppliers.id WHERE products.stock > 0;",
    "SELECT products.name, products.price, suppliers.name FROM products JOIN suppliers ON products.supplier_id = suppliers.id WHERE products.price > 100;",
]

for sql in join_cases:
    add(sql, "join", "medium")


# --------------------------------------------------
# 8. SUBQUERIES — 10
# --------------------------------------------------

subqueries = [
    "SELECT name FROM employees WHERE salary > (SELECT AVG(salary) FROM employees);",
    "SELECT name FROM employees WHERE salary = (SELECT MAX(salary) FROM employees);",
    "SELECT name FROM employees WHERE salary = (SELECT MIN(salary) FROM employees);",
    "SELECT name FROM employees WHERE age > (SELECT AVG(age) FROM employees);",

    "SELECT name FROM products WHERE price > (SELECT AVG(price) FROM products);",
    "SELECT name FROM products WHERE price = (SELECT MAX(price) FROM products);",
    "SELECT name FROM products WHERE price = (SELECT MIN(price) FROM products);",

    "SELECT name FROM students WHERE grade > (SELECT AVG(grade) FROM students);",
    "SELECT name FROM students WHERE grade = (SELECT MAX(grade) FROM students);",

    "SELECT id FROM orders WHERE total > (SELECT AVG(total) FROM orders);",
]

for sql in subqueries:
    add(sql, "subquery", "hard")


# --------------------------------------------------
# 9. COMBINED / LIMIT — 10
# --------------------------------------------------

combined = [
    "SELECT name, salary FROM employees WHERE salary > 3000 ORDER BY salary DESC LIMIT 5;",
    "SELECT name, salary FROM employees WHERE age < 30 ORDER BY salary DESC LIMIT 10;",
    "SELECT name, age FROM employees WHERE salary >= 2500 ORDER BY age ASC LIMIT 3;",

    "SELECT name, price FROM products WHERE stock > 0 ORDER BY price ASC LIMIT 10;",
    "SELECT name, price FROM products WHERE category = 'Electronics' ORDER BY price DESC LIMIT 5;",
    "SELECT name, stock FROM products WHERE stock > 5 ORDER BY stock DESC LIMIT 10;",

    "SELECT id, total FROM orders WHERE status = 'completed' ORDER BY total DESC LIMIT 5;",
    "SELECT id, order_date FROM orders WHERE total > 100 ORDER BY order_date DESC LIMIT 10;",

    "SELECT name, grade FROM students WHERE grade >= 10 ORDER BY grade DESC LIMIT 5;",
    "SELECT name, age FROM students WHERE department = 'Computer Science' ORDER BY age ASC LIMIT 10;",
]

for sql in combined:
    add(sql, "combined", "hard")


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

assert len(items) == 160, f"Expected 160 items, got {len(items)}"

sql_queries = [item["sql"] for item in items]
assert len(sql_queries) == len(set(sql_queries)), "Duplicate SQL queries detected"


# --------------------------------------------------
# SHUFFLE AND SPLIT
# --------------------------------------------------

random.shuffle(items)

for index, item in enumerate(items):
    item["split"] = "dev" if index < 40 else "test"
    item["id"] = f"sql_{index + 1:03d}"


# --------------------------------------------------
# SAVE
# --------------------------------------------------

output = Path("data/golden.jsonl")

with output.open("w", encoding="utf-8") as f:
    for item in items:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print(f"Created: {len(items)} items")
print(f"Unique SQL: {len(set(x['sql'] for x in items))}")

splits = Counter(x["split"] for x in items)
categories = Counter(x["category"] for x in items)
difficulty = Counter(x["difficulty"] for x in items)

print("Splits:", dict(splits))
print("Categories:", dict(categories))
print("Difficulty:", dict(difficulty))