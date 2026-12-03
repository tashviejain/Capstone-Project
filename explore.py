# Milestone 13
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

# Milestone 14
