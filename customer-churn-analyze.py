import sqlite3
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. SQL Database banayein (2 Relational Tables ke saath)
conn = sqlite3.connect(':memory:')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT,
    city TEXT,
    plan_type TEXT,
    monthly_fee INTEGER
)
''')

cursor.execute('''
CREATE TABLE usage_logs (
    customer_id INTEGER,
    logins_per_month INTEGER,
    support_tickets INTEGER,
    churned TEXT
)
''')

customers_data = [
    (101, 'Zainab', 'Karachi', 'Premium', 5000),
    (102, 'Hamza', 'Lahore', 'Basic', 1500),
    (103, 'Amina', 'Islamabad', 'Standard', 3000),
    (104, 'Bilal', 'Karachi', 'Basic', 1500),
    (105, 'Sana', 'Lahore', 'Premium', 5000),
    (106, 'Tariq', 'Karachi', 'Standard', 3000),
    (107, 'Mahnoor', 'Islamabad', 'Basic', 1500),
    (108, 'Usman', 'Lahore', 'Standard', 3000),
    (109, 'Hira', 'Karachi', 'Premium', 5000),
    (110, 'Kamran', 'Lahore', 'Basic', 1500)
]

usage_data = [
    (101, 25, 0, 'No'),
    (102, 3, 4, 'Yes'),
    (103, 18, 1, 'No'),
    (104, 2, 5, 'Yes'),
    (105, 28, 0, 'No'),
    (106, 6, 3, 'Yes'),
    (107, 15, 1, 'No'),
    (108, 4, 4, 'Yes'),
    (109, 22, 1, 'No'),
    (110, 5, 3, 'Yes')
]

cursor.executemany('INSERT INTO customers VALUES (?, ?, ?, ?, ?)', customers_data)
cursor.executemany('INSERT INTO usage_logs VALUES (?, ?, ?, ?)', usage_data)
conn.commit()

# 2. SQL JOIN aur Aggregation Query
query = '''
SELECT 
    c.plan_type,
    u.churned,
    COUNT(c.customer_id) AS total_customers,
    ROUND(AVG(u.logins_per_month), 1) AS avg_logins,
    ROUND(AVG(u.support_tickets), 1) AS avg_tickets,
    SUM(c.monthly_fee) AS revenue_impact
FROM customers c
LEFT JOIN usage_logs u ON c.customer_id = u.customer_id
GROUP BY c.plan_type, u.churned
ORDER BY c.plan_type
'''

df = pd.read_sql_query(query, conn)
print("--- Customer Churn & Retention Analysis (SQL JOIN) ---")
print(df)

# 3. Seaborn Multi-Panel Dashboard (2 Charts ek hi image mein)
sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Chart 1: Logins vs Churn
sns.barplot(
    ax=axes[0],
    x='plan_type',
    y='avg_logins',
    hue='churned',
    data=df,
    palette='coolwarm'
)
axes[0].set_title('Average Monthly Logins by Plan & Churn')
axes[0].set_xlabel('Subscription Plan')
axes[0].set_ylabel('Avg Logins / Month')

# Chart 2: Support Tickets vs Churn
sns.barplot(
    ax=axes[1],
    x='plan_type',
    y='avg_tickets',
    hue='churned',
    data=df,
    palette='viridis'
)
axes[1].set_title('Support Tickets Raised by Plan & Churn')
axes[1].set_xlabel('Subscription Plan')
axes[1].set_ylabel('Avg Support Tickets')

plt.tight_layout()
plt.savefig('churn_dashboard.png')
plt.show()

conn.close()
