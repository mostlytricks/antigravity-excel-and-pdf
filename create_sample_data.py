import pandas as pd
import os

# Create sample data
data = {
    'OrderID': [1, 2, 3, 4, 5],
    'Product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'USB-C Cable'],
    'Category': ['Electronics', 'Accessories', 'Accessories', 'Electronics', 'Accessories'],
    'Quantity': [1, 5, 2, 1, 10],
    'Price': [1200, 25, 45, 300, 15],
    'Date': ['2026-01-20', '2026-01-21', '2026-01-22', '2026-01-23', '2026-01-24']
}

df = pd.DataFrame(data)

# Ensure directory exists
os.makedirs("data", exist_ok=True)

# Save to Excel
df.to_excel("data/sales_sample.xlsx", index=False)
print("Created data/sales_sample.xlsx")
