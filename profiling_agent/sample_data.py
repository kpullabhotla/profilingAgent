"""
Creates sample Unity Catalog tables with intentional data quality issues
so the profiling agent has something meaningful to investigate.

Run this once before executing the notebook.
"""

from profiling_agent.db import execute_query


def setup_sample_data(catalog: str, schema: str) -> None:
    print(f"Creating schema {catalog}.{schema} ...")
    execute_query(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")

    _create_orders_table(catalog, schema)
    _create_customers_table(catalog, schema)

    print("Sample data ready.\n")
    print(f"  Tables created:")
    print(f"    {catalog}.{schema}.orders    — invoice/order records (7 quality issues)")
    print(f"    {catalog}.{schema}.customers — customer master data (3 quality issues)")


def _create_orders_table(catalog: str, schema: str) -> None:
    fqn = f"{catalog}.{schema}.orders"
    execute_query(f"DROP TABLE IF EXISTS {fqn}")
    execute_query(f"""
        CREATE TABLE {fqn} (
            order_id    INT     COMMENT 'Primary key — should be unique and not null',
            customer_id STRING  COMMENT 'Foreign key to customers table',
            amount      DOUBLE  COMMENT 'Order value in USD — must be positive',
            order_date  DATE    COMMENT 'Date the order was placed',
            status      STRING  COMMENT 'One of: pending, shipped, completed, cancelled',
            region      STRING  COMMENT 'Geographic region'
        )
        COMMENT 'Orders transactional table — seeded with intentional quality issues'
    """)
    execute_query(f"""
        INSERT INTO {fqn} VALUES
        -- valid rows
        (1,  'C001', 250.00, '2026-05-01', 'completed', 'US'),
        (7,  'C008', 410.00, '2026-05-08', 'completed', 'US'),
        (8,  'C009', 275.00, '2026-05-09', 'completed', 'UK'),
        (9,  'C010', 320.00, '2026-05-10', 'completed', 'EU'),
        (10, 'C001', 150.00, '2026-05-11', 'completed', 'US'),
        -- null amount
        (2,  'C002', NULL,   '2026-05-02', 'completed', 'UK'),
        -- null customer_id
        (3,  NULL,   180.00, '2026-05-03', 'pending',   'US'),
        -- negative amount
        (4,  'C004', -50.00, '2026-05-04', 'completed', NULL),
        -- null order_date
        (5,  'C005', 320.00, NULL,         'shipped',   'EU'),
        -- invalid status value
        (11, 'C006',  95.00, '2026-05-06', 'unknown',   'US'),
        -- duplicate order_id (6 appears twice)
        (6,  'C006',  95.00, '2026-05-06', 'completed', 'US'),
        (6,  'C007', 150.00, '2026-05-07', 'completed', 'AU'),
        -- null region
        (12, 'C011', 200.00, '2026-05-12', 'pending',   NULL)
    """)
    print(f"  ✓ {fqn}")


def _create_customers_table(catalog: str, schema: str) -> None:
    fqn = f"{catalog}.{schema}.customers"
    execute_query(f"DROP TABLE IF EXISTS {fqn}")
    execute_query(f"""
        CREATE TABLE {fqn} (
            customer_id STRING  COMMENT 'Primary key',
            name        STRING  COMMENT 'Full name — must not be null',
            email       STRING  COMMENT 'Contact email',
            tier        STRING  COMMENT 'One of: bronze, silver, gold, platinum',
            signup_date DATE    COMMENT 'Account creation date'
        )
        COMMENT 'Customer master data — seeded with intentional quality issues'
    """)
    execute_query(f"""
        INSERT INTO {fqn} VALUES
        -- valid rows
        ('C001', 'Alice Johnson',  'alice@example.com',  'gold',     '2023-01-15'),
        ('C004', 'David Lee',      'david@example.com',  'silver',   '2023-03-10'),
        ('C005', 'Eva Martinez',   'eva@example.com',    'bronze',   '2024-07-22'),
        ('C007', 'Grace Kim',      'grace@example.com',  'platinum', '2022-11-05'),
        ('C008', 'Henry Brown',    'henry@example.com',  'gold',     '2023-09-18'),
        ('C009', 'Irene Clark',    'irene@example.com',  'silver',   '2024-02-14'),
        ('C010', 'Jack Wilson',    'jack@example.com',   'bronze',   '2025-01-30'),
        ('C011', 'Karen White',    'karen@example.com',  'gold',     '2024-06-01'),
        -- null name
        ('C002', NULL,             'bob@example.com',    'bronze',   '2023-05-20'),
        -- invalid tier
        ('C006', 'Frank Davis',    'frank@example.com',  'vip',      '2022-08-11'),
        -- duplicate customer_id
        ('C001', 'Alice Johnson2', 'alice2@example.com', 'silver',   '2024-01-01'),
        -- null email
        ('C003', 'Carol Taylor',   NULL,                 'gold',     '2023-07-04')
    """)
    print(f"  ✓ {fqn}")
