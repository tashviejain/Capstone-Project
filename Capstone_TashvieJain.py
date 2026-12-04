# ISM2411 Capstone - Finance Dataset Analysis
# Author: Tashvie Jain
# Date: 12/4/2026

# Business Questions:
 #1: Which industries contribute the largest share of the company’s total loan defaults?
 #2: How does average loan profitability vary across Florida’s four regions?
 #3: Which industries receive the largest average loan amounts, and how do they compare to the overall average?

# AI Disclosure: I used AI to check what else I needed to clean up after I finished attempting to clean up the data by myself first. AI helped me helped me figure out how to download pandas for coding in GitHub codespaces and matplotlib for creating the charts in the online codespace. AI helped me figure out what exactly I needed to code for some my business questions when I was stuck or missing an essential piece of analysis code that would have been needed to answer my business question.  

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

import matplotlib.pyplot as plt
import os
from matplotlib.ticker import FuncFormatter

# Business Question 1: Which industries contribute the largest share of the company's total loan defaults?
# ---------------------------------------------------------------------------------
# Filter for defaulted loans
defaults = df_clean[df_clean["Loan Status"] == "Default"]

# Count defaults by industry
default_by_industry = (
    defaults.groupby("Industry")
    .size()
    .reset_index(name="Default Count")
)

# Calculate percentage of total defaults
default_by_industry["Default Share (%)"] = (
    default_by_industry["Default Count"] / len(defaults) * 100
)

# Sort from largest to smallest
default_by_industry = default_by_industry.sort_values(
    "Default Share (%)", ascending=False
)

print("Default Share by Industry:")
print(default_by_industry)

# CREATE CHART
plt.figure(figsize=(10, 6))

plt.bar(
    default_by_industry["Industry"],
    default_by_industry["Default Share (%)"]
)

plt.title("Share of Total Loan Defaults by Industry")
plt.xlabel("Industry")
plt.ylabel("Share of Total Defaults (%)")
plt.xticks(rotation=35, ha="right")

plt.tight_layout()
plt.savefig("charts/q1_defaults_by_industry.png")
plt.show()

# Finding: Restaurants accounted for the largest share of total loan defaults. 

# Business Question 2: How does average loan profitability vary across Florida's four regions?
# ----------------------------------------------------------------------------------------------
# Exclude Unknown regions
regional_data = df_clean[df_clean["Region"] != "Unknown"]

# Calculate average profit by region
profit_by_region = (
    regional_data.groupby("Region")["Profit"]
    .mean()
    .reset_index(name="Average Profit")
)

# Sort from highest to lowest average profit
profit_by_region = profit_by_region.sort_values(
    "Average Profit", ascending=False
)

print("Average Profit by Region:")
print(profit_by_region)

# CREATE CHART
plt.figure(figsize=(9, 6))

plt.bar(
    profit_by_region["Region"],
    profit_by_region["Average Profit"]
)

plt.title("Average Loan Profitability Across Florida Regions")
plt.xlabel("Florida Region")
plt.ylabel("Average Profit ($)")

plt.gca().yaxis.set_major_formatter(
    FuncFormatter(lambda x, _: f'${x:,.0f}')
)

plt.xticks(rotation=20, ha="right")

plt.tight_layout()
plt.savefig("charts/q2_profit_by_region.png")
plt.show()

#Finding: Across the four regions in Florida, Tampa Bay and North Florida have positive average profits. South Florida and Central Florida have negative average profits.

# Business Question 3: Which industries recieve the largest average loan amounts, and how do they compare to the overall average?
# ----------------------------------------------------------------------------------
# Calculate average loan amount by industry
loan_by_industry = (
    df_clean.groupby("Industry")["Loan Amount"]
    .mean()
    .reset_index(name="Average Loan Amount")
)

# Calculate overall average loan amount
overall_average = df_clean["Loan Amount"].mean()

# Sort industries from highest to lowest
loan_by_industry = loan_by_industry.sort_values(
    "Average Loan Amount", ascending=False
)

print("Average Loan Amount by Industry:")
print(loan_by_industry)

print(f"\nOverall Average Loan Amount: ${overall_average:,.2f}")

# CREATE CHART
plt.figure(figsize=(10, 6))

plt.bar(
    loan_by_industry["Industry"],
    loan_by_industry["Average Loan Amount"],
    label="Industry Average"
)

# Add overall average comparison line
plt.axhline(
    y=overall_average,
    linestyle="--",
    label=f"Overall Average: ${overall_average:,.0f}"
)

plt.title("Average Loan Amount by Industry vs. Overall Average")
plt.xlabel("Industry")
plt.ylabel("Average Loan Amount ($)")

plt.gca().yaxis.set_major_formatter(
    FuncFormatter(lambda x, _: f'${x:,.0f}')
)

plt.xticks(rotation=35, ha="right")
plt.legend()

plt.tight_layout()
plt.savefig("charts/q3_loan_amount_by_industry.png")
plt.show()

#Finding: Healthcare received the largest average loan amount at about $105,367. 

#Save Clean Data
df_clean.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")