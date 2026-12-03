import pandas as pd

df = pd.read_csv("data/capstone_finance.csv")   # your dataset's file name
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# Profit numbers have dollar signs, which might be why they are being treated as strings instead of numbers by pandas.
# Missing values for application date are 30 (5000-4970)
# Missing values for region are 128 (5000-4872)
# Missing values for credit score are 91 (5000-4909)
# There are some incorrect data types such as:
    # Application Date is a string instead of a datetime
    # Loan Amount a string instead of number
    # Profit is a string instead of number
# There are some negative amounts that should be investigated to ensure that they are supposed to be present.

# Create a copy for cleaning
df_clean = df.copy()

# Fill missing Regions with "Unknown"
df_clean["Region"] = df_clean["Region"].fillna("Unknown")

# Fill missing Credit Scores with the median
df_clean["Credit Score"] = df_clean["Credit Score"].fillna(
    df_clean["Credit Score"].median()
)

# Convert Application Date to datetime format
df_clean["Application Date"] = pd.to_datetime(
    df_clean["Application Date"],
    errors="coerce"
)

# Remove dollar signs and commas
for column in ["Loan Amount", "Profit"]:
    df_clean[column] = df_clean[column].str.replace(
        "$", "", regex=False
    ).str.replace(",", "", regex=False)

# Convert columns into numeric values
for column in ["Loan Amount", "Profit"]:
    df_clean[column] = pd.to_numeric(
        df_clean[column], errors="coerce"
    )

# CHECK NEGATIVE AMOUNTS

print("Negative loan amounts:",
      (df_clean["Loan Amount"] < 0).sum())

print("Negative profits:",
      (df_clean["Profit"] < 0).sum())

# CLEAN CATEGORY FORMATTING

for column in ["Industry", "Region", "Loan Status"]:
    df_clean[column] = df_clean[column].str.strip()

# Check category values
print("INDUSTRY:")
print(df_clean["Industry"].value_counts(dropna=False))

print("REGION:")
print(df_clean["Region"].value_counts(dropna=False))

print("LOAN STATUS:")
print(df_clean["Loan Status"].value_counts(dropna=False))

# Standardize Industry names to consistent spelling and capitalization

df_clean["Industry"] = df_clean["Industry"].str.lower().str.strip()

df_clean["Industry"] = df_clean["Industry"].replace({
    "resturants": "restaurants",
    "constrction": "construction"
})

df_clean["Industry"] = df_clean["Industry"].str.title()

# Check the corrected Industry categories
print("CLEANED INDUSTRY:")
print(df_clean["Industry"].value_counts())

# INVESTIGATE EMPLOYEE OUTLIERS

print("Employee statistics:")
print(df_clean["Employees"].describe())

print("Largest employee counts:")
print(df_clean.nlargest(10, "Employees")[
    ["Loan ID", "Industry", "Employees", "Loan Status"]
])

# CHECK DUPLICATES

print("Duplicate rows:", df_clean.duplicated().sum())
print("Duplicate Loan IDs:", df_clean["Loan ID"].duplicated().sum())

# View duplicate Loan IDs
duplicates = df_clean[df_clean["Loan ID"].duplicated(keep=False)]

print(duplicates.sort_values("Loan ID"))

# REMOVE EXACT DUPLICATE ROWS

df_clean = df_clean.drop_duplicates()

print("Rows after removing duplicates:", len(df_clean))
print("Remaining duplicate rows:", df_clean.duplicated().sum())
print("Remaining duplicate Loan IDs:",
      df_clean["Loan ID"].duplicated().sum())

# CHECK MISSING APPLICATION DATES

print("Missing application dates:",
      df_clean["Application Date"].isnull().sum())

# Flag missing dates
df_clean["Missing Application Date"] = (
    df_clean["Application Date"].isnull()
)

print("Records with missing dates:",
      df_clean["Missing Application Date"].sum())

# Check original application date values
print("Original missing dates:",
      df["Application Date"].isnull().sum())

# View dates that cannot be converted
invalid_dates = pd.to_datetime(
    df["Application Date"],
    errors="coerce"
).isnull() & df["Application Date"].notnull()

print("Invalid date values:")
print(df.loc[invalid_dates, "Application Date"].value_counts())

