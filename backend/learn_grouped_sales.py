
import pandas as pd

# Read September sales dataset
september_sales = pd.read_csv(
    "../samples/september_sales.csv",
    dtype={"SaleID": "string"}
)

# Convert sales amounts to numeric values
september_sales["SalesAmount"] = pd.to_numeric(
    september_sales["SalesAmount"],
    errors="raise"
)

# Check missing numeric values
if september_sales["SalesAmount"].isna().any():
    raise ValueError("SalesAmount contains missing values")

# Group sales by product and calculate totals
product_totals = september_sales.groupby(
    "Product"
)["SalesAmount"].sum()

# Display product-wise totals
print("SEPTEMBER PRODUCT SALES")

for product, amount in product_totals.items():
    print(product, ":", amount)

print("Grand Total:", product_totals.sum())

# Read October sales dataset
october_sales = pd.read_csv(
    "../samples/october_sales.csv",
    dtype={"SaleID": "string"}
)

# Ensure October sales amounts are numeric
october_sales["SalesAmount"] = pd.to_numeric(
    october_sales["SalesAmount"],
    errors="raise"
)

# Reject missing sales amounts
if october_sales["SalesAmount"].isna().any():
    raise ValueError("October SalesAmount contains missing values")

# Calculate October product totals
october_totals = october_sales.groupby(
    "Product"
)["SalesAmount"].sum()

# Display product-wise totals
print("\nOCTOBER PRODUCT SALES")

for product, amount in october_totals.items():
    print(product, ":", amount)

print("Grand Total:", october_totals.sum())

# Combine September and October totals
sales_comparison = pd.DataFrame({
    "September": product_totals,
    "October": october_totals
})

# Calculate the difference
sales_comparison["Difference"] = (
    sales_comparison["October"] - sales_comparison["September"]
)

print("\nSEPTEMBER VS OCTOBER")
print(sales_comparison.to_string())

# Calculate overall monthly totals
september_total = product_totals.sum()
october_total = october_totals.sum()

print("\nSeptember Total:", september_total)
print("October Total:", october_total)
print("Overall Difference:", october_total - september_total)

# Verify expected sales totals
assert product_totals["Rice"] == 420
assert october_totals["Rice"] == 300

assert september_total == 1170
assert october_total == 1000

assert october_total - september_total == -170

print("\nPASS: All grouped sales calculations")

