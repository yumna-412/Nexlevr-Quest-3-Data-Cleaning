
import pandas as pd
import os

# Step 1: Load the dataset

df = pd.read_csv("messy_ecommerce_sales_data.csv")

print("Original Dataset")
print(df.head())

# Create output folder
os.makedirs("output", exist_ok=True)

# Step 2: Remove extra spaces from column names

df.columns = df.columns.str.strip()

# Step 3: Check the dataset

print("\nDataset Information")
print(df.info())

print("\nMissing Values")
print(df.isnull().sum())

# Step 4: Remove exact duplicate rows

before = len(df)

df = df.drop_duplicates()

after = len(df)

print("\nDuplicate rows removed:", before - after)

# Step 5: Clean text columns

text_columns = [
    "Customer_Name", "Product", "Category",
    "Payment_Method", "Status"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

# Step 6: Correct category names

df["Category"] = df["Category"].str.lower()

df["Category"] = df["Category"].replace({
    "sports": "Sports",
    "books": "Books",
    "home": "Home",
    "clothing": "Clothing",
    "electronic": "Electronics",
    "electronics": "Electronics"
})

# Step 7: Fix date formats

df["Order_Date"] = pd.to_datetime(
    df["Order_Date"],
    errors="coerce",
    format="mixed"
)

df["Order_Date"] = df["Order_Date"].dt.strftime(
    "%Y-%m-%d"
)

# Step 8: Clean quantity

df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df.loc[df["Quantity"] <= 0, "Quantity"] = pd.NA

# Step 9: Clean price

df["Price"] = (
    df["Price"]
    .astype("string")
    .str.replace("$", "", regex=False)
    .str.strip()
)

df["Price"] = df["Price"].replace({
    "four hundred": "400"
})

df["Price"] = pd.to_numeric(
    df["Price"], errors="coerce"
)

df.loc[df["Price"] <= 0, "Price"] = pd.NA

# Step 10: Fill missing categories
# Use the most common category for each product

for product in df["Product"].dropna().unique():

    category = df.loc[
        (df["Product"] == product) &
        (df["Category"].notna()),
        "Category"
    ].mode()

    if len(category) > 0:

        df.loc[
            (df["Product"] == product) &
            (df["Category"].isna()),
            "Category"
        ] = category[0]

# Step 11: Remove repeated order IDs
# First, calculate the expected total

df["Total"] = pd.to_numeric(
    df["Total"], errors="coerce"
)

df["Expected_Total"] = df["Quantity"] * df["Price"]

df["Difference"] = (
    df["Total"] - df["Expected_Total"]
).abs()

df = df.sort_values(
    "Difference",
    na_position="last"
)

before = len(df)

df = df.drop_duplicates(
    subset="Order_ID",
    keep="first"
)

print("\nRepeated orders removed:", before - len(df))

# Step 12: Recalculate total

df["Total"] = df["Quantity"] * df["Price"]

# Round price and total to 2 decimal places

df["Price"] = df["Price"].round(2)
df["Total"] = df["Total"].round(2)

# Remove temporary columns

df = df.drop(columns=[
    "Expected_Total",
    "Difference"
])

# Step 13: Final validation

df["Quantity"] = df["Quantity"].astype("Int64")

print("\nFinal Dataset Information")
print(df.info())

print("\nRemaining Missing Values")
print(df.isnull().sum())

print("\nRemaining Duplicate Rows:", df.duplicated().sum())

print("\nFinal Dataset Shape:", df.shape)

# Step 14: Export cleaned dataset

df.to_excel(
    "output/cleaned_customer_data.xlsx",
    index=False
)

# Step 15: Create data quality report

report = pd.DataFrame({
    "Column": df.columns,
    "Missing Values": df.isnull().sum().values
})

report.to_excel(
    "output/data_quality_report.xlsx",
    index=False
)

# Step 16: Create cleaning log

log = [
    "QUEST 3 - DATA CLEANING LOG",
    "1. Loaded the original dataset containing 103 records and 11 columns.",
    "2. Removed extra spaces from column names.",
    "3. Checked missing values and identified data quality issues.",
    "4. Removed 1 exact duplicate row.",
    "5. Cleaned text columns by removing unnecessary spaces.",
    "6. Standardized category names and corrected capitalization.",
    "7. Standardized date formats to YYYY-MM-DD.",
    "8. Converted Quantity and Price columns into numeric formats.",
    "9. Converted invalid numeric entries into missing values where they could not be corrected reliably.",
    "10. Filled 8 missing Category values using product-based patterns.",
    "11. Removed 2 repeated order records.",
    "12. Recalculated Total values using Quantity multiplied by Price where possible.",
    "13. Performed final validation and confirmed that no duplicate rows remained.",
    "14. Exported the cleaned dataset and data quality report.",
    "",
    "FINAL DATA QUALITY SUMMARY",
    "Original records: 103",
    "Final records: 100",
    "Exact duplicate rows removed: 1",
    "Repeated order records removed: 2",
    "Remaining missing dates: 1",
    "Remaining missing quantities: 8",
    "Remaining missing prices: 8",
    "Remaining missing totals: 15",
    "Remaining duplicate rows: 0",
    "",
    "Note: Some missing and invalid values could not be reliably corrected and were retained for further review."
]

with open("output/cleaning_log.txt", "w") as file:
    for step in log:
        file.write(step + "\n")

print("\n================================")
print("DATA CLEANING COMPLETED!")
print("================================")
print("Cleaned dataset saved successfully.")
print("Quality report generated.")
print("Cleaning log generated.")
