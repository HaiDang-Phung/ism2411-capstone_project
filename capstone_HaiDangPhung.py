"""
ISM2411 Capstone Shipping & Delivery Analysis
Author: Hai Dang Phung
Date: 12/5/2026

Business Questions:
1. How does the order count of Groceries compare to that of Health & Beauty?
2. At the Tampa warehouse, which product category has the highest order count?
3. How does total monthly revenue (order_value) by product category trend across all warehouses combined?

AI Disclosure: I used AI (Gemini) to look up pandas, matplotlib and seaborn syntax and find my favourite color codes to make my charts look more unique and personalized.

Observations :
+ The first issue that I observe from the head () method is all of the 10 columns’ labels were not in the right 
format. Instead of the snake_case format, these labels were written with uppercase first letter and without 
underscore. This prevent dot-notation access in pandas and increase the risk of KeyError typos during analysis. 
To resolve this, I will convert all column headers to lowercase and replace spaces with underscores 
using df.columns = df.columns.str.lower().str.replace(" ", "_") 

+ The second issue: I noticed that the output in the terminal from the df.info() and df.isnull().sum() 
shows me missing values out of 5,000 rows. Specifically, ‘Ship Date’ misses 19 rows, ‘Warehouse’ misses 126 rows, 
and ‘Actual Days’ misses 99 rows. The missing values in ‘Ship Date’ will prevent the programm from time-series 
grouping, while leaving missing values in ‘Warehouse’ and ‘Actual Days’ will make my data inaccurate, 
or lose valid revenue data if I simply delete those rows. To resolve this issue, 
I will drop rows missing ‘Ship Date’, fill missing ‘Warehouse’ values with ‘Unknown’, and impute ‘Actual Days’ 
using the median. 

+ The 3rd issue: I observed the data type from each column and noticed that there is an inaccurate format 
in the “Ship Date” column. Specifically, it is stored as a string instead of datetime64. To make time readable 
for pandas, I convert these values using pd.to_datetime (..., errors="coerce") and drop any resulting Not a Time 
(NaT) rows.

+ The 4th issue: The same problem happened with both ‘Order Value’ and ‘Freight Cost’ as these two columns 
contain ‘$’ symbols and thousands commas, causing them to be stored as strings instead of floats. 
This issue lead to the prevention of mathematical aggregations, such as sum, mean, ratio, and excludes both 
columns from .describe() method. To make data more accurate, I will loop through both columns using a for loop, 
remove ‘$’ and ‘,’ with .str.replace(), and convert them to floats with .astype(float). By doing this, I can help 
program calculate totals, averages, and cost ratios accurately.

+ The 5th issue: Looking at the .describe() output for the ‘Units’ column, there is a huge difference between 
the mean (85.93) and the median (50%, which is just 43). This happens because ‘Units’ contains impossible values: 
a minimum of 0 and a maximum of 9999 (a placeholder error). Keeping them ruins our unit totals and averages, so I 
need to filter the DataFrame using df[df["units"].between(1, 9998)] to keep only rows where ‘Units’ is greater 
than 0 and less than 9999.

+ The 6th issue: I noticed at the .describe() output for ‘Shipment ID’ column, the ids only span from 60001 to 
64960 (4,960 unique ids) across 5,000 rows. This indicates that there are identical values existing in the dataset 
(I verified this by using df.duplicated().sum()). These identical values can make the calculation inaccurate. 
To resolve this, I will use df.drop_duplicates() to remove duplicate values.

+ The 7th issue: Initially, after cleaning the dataset and converting the currency columns from text to floats, 
I noticed in the new .describe() output that the ‘freight_cost’ column has a minimum value of -217.35. 
Since shipping costs cannot be negative, keeping these negative values would make my calculations inaccurate. 
To resolve this, I later use df = df[df["freight_cost"] > 0] to keep only positive shipping costs.

+ The 8th issue: Looking at the text columns (‘warehouse’, ‘carrier’, and ‘product_category’) with .value_counts(), 
I noticed that the ‘carrier’ column has wrong capital letters, extra spaces, and two spelling mistakes: 
‘Gulf  Parcel’ (47 rows with a double space) and ‘Costal Express’ (42 rows missing the letter ‘a’). If I leave 
them like that, groupby() will split the same carrier into different groups and make my totals wrong. To fix 
this, I will use .str.strip().str.title() to clean the leading/trailing spaces and capital letters, and use 
.replace() to fix the double space and spelling mistakes in ‘carrier’.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs("charts", exist_ok=True) # I want to create charts folder automatically if it does not exist yet
sns.set_theme(style="whitegrid")
# 1. LOAD
DATA_FILE = "data/capstone_shipments.csv"
df = pd.read_csv(DATA_FILE)
print ("Raw shape:", df.shape)
print (df.head())
df.info()
print (df.isnull().sum())
print (df.describe())

# 2. CLEAN
# Change column names to snake_case
# Reason: Avoids typos and makes it easier to call column names in pandas
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove duplicate rows
# Reason: Stops the program from counting the same shipment twice
df = df.drop_duplicates()

# Change ship_date to datetime and drop missing dates
# Reason: Makes time-series grouping work and removes rows without a valid date
df["ship_date"] = pd.to_datetime(df["ship_date"], errors="coerce")
df = df.dropna(subset=["ship_date"])

# Remove '$' and ',' from money columns and change to float
# Reason: Lets the program calculate totals, averages, and ratios
for col in ["order_value", "freight_cost"]:
    df[col] = df[col].str.replace("$", "", regex=False).str.replace(",", "", regex=False).astype(float)

# Remove negative freight_cost
# Reason: Shipping cost cannot be negative, so keeping them makes the total wrong
df = df [df["freight_cost"] > 0]

# Remove impossible values in units (0 and 9999)
# Reason: 0 and 9999 are fake placeholder numbers that mess up the average
df = df[df["units"].between(1, 9998)]

# Fill missing warehouse with 'Unknown' and actual_days with median
# Reason: Keeps valid sales rows instead of deleting them, and uses median so outliers do not affect actual_days
df ["warehouse"] = df ["warehouse"].fillna ("Unknown")
df ["actual_days"] = df ["actual_days"].fillna (df["actual_days"].median())

# Clean spaces, capital letters, and spelling mistakes in text columns
# Reason: Keeps groupby() from splitting the same category into separate groups
for col in ["warehouse", "carrier", "product_category"]:
    df[col] = df[col].str.strip().str.title()

# Replace the two misspellings found in carrier value_counts()
df["carrier"] = df["carrier"].replace({
    "Gulf  Parcel": "Gulf Parcel",
    "Costal Express": "Coastal Express"
})

print ("\nClean shape:", df.shape)

# 3. DERIVED COLUMNS
# Extract month number (1-12) from ship_date for monthly trend analysis in Q3
df ['month'] = df ['ship_date'].dt.month

# 4. DESCRIPTIVE SUMMARY
print ("\n Descriptive stats (clean):")
print (df.describe())
print ("\n Carrier value counts (clean):\n", df["carrier"].value_counts())
print ("\n Remaining missing values:\n", df.isnull().sum())
print ("\n Remaining duplicates:", df.duplicated().sum())

# 5. BUSINESS QUESTION 1
# Business Question 1: How does the order count of Groceries compare to that of Health & Beauty?
bq1_data = df[df["product_category"].isin(["Groceries", "Health & Beauty"])]
bq1_counts = bq1_data["product_category"].value_counts().reset_index()
bq1_counts.columns = ["product_category", "order_count"]
print ("\n Business Question 1: Order Count (Groceries vs Health & Beauty) ")
print (bq1_counts)
plt.figure (figsize = (8,7))
sns.barplot(
    data = bq1_counts,
    x = "product_category",
    y = "order_count",
    hue = "product_category",
    palette = ["#ffd166", "#98f5e1"],
    edgecolor = "black",
    legend = False
)
plt.title("Order Count Comparison: Groceries vs. Health & Beauty")
plt.xlabel("Product Category")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig("charts/Business_Question_1_groceries_vs_health.png", dpi = 150, bbox_inches="tight")
# plt.show()
# Finding: Groceries has over 200 more orders than Health & Beauty, with 920 orders compared to 684 orders 
# (a difference of 236 orders).

# 6. BUSINESS QUESTION 2
# Business Question 2: At the Tampa warehouse, which product category has the highest order count?
tampa_df = df[df["warehouse"] == "Tampa"]
bq2_counts = tampa_df["product_category"].value_counts().reset_index()
bq2_counts.columns = ["product_category", "order_count"]
print("\n Business Question 2: Order Count by Category at Tampa Warehouse ")
print(bq2_counts)

plt.figure(figsize = (8,7))
sns.barplot(
    data = bq2_counts,
    x = "product_category",
    y = "order_count",
    hue = "product_category",
    palette = ["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#2B5B84", "#1D3557"],
    edgecolor = "black",
    legend = False
)
plt.title ("Order Count by Product Category at Tampa Warehouse")
plt.xlabel ("Product Category")
plt.ylabel ("Number of Orders")
plt.xticks ( rotation = 30, ha = "right")
plt.tight_layout()
plt.savefig("charts/Business_Question_2_Tampa_categories.png", dpi = 150, bbox_inches = "tight")
# plt.show()
# Finding: Electronics and Auto Parts have the same number of orders (219 orders).

# 7. BUSINESS QUESTION 3
# Business Question 3: How does monthly revenue trend over the year by product category and overall?
bq3_monthly_cat = df.groupby(["month", "product_category"], as_index=False)["order_value"].sum()
print("\n Business Question 3_Chart A: Monthly Revenue by Product Category ($) ")
print(bq3_monthly_cat.pivot(index = "month", columns = "product_category", values = "order_value").round(2))

# Chart 3A: Monthly revenue trend by product category (multi-line chart)
plt.figure(figsize = (11, 6))
sns.lineplot(
    data = bq3_monthly_cat,
    x = "month",
    y = "order_value",
    hue = "product_category",
    marker = "o",
    linewidth = 2
)
plt.title("Monthly Revenue Trend by Product Category (All Warehouses)")
plt.xlabel("Month (2025)")
plt.ylabel("Total Revenue ($)")
plt.xticks(range(1, 13))
plt.legend(title = "Product Category", bbox_to_anchor = (1.02, 1), loc = "upper left")
plt.tight_layout()
plt.savefig("charts/Business_Question_3_First_Chart_monthly_revenue_by_category.png", dpi = 150, bbox_inches = "tight")
# plt.show()
# Finding (Chart 3A): Although Electronics underwent fluctuations, it still increased by nearly 110,000 dollars 
# in revenue by the end of the period compared to the first month.

# Note: I split Question 3 into two separate charts (Chart 3A and Chart 3B) to show two different views.
# In Chart 3A, I want to demonstrate the monthly revenue trend for each product category to compare them 
# against each other.
# In Chart 3B, I combine all categories together to show the overall monthly revenue trend.

# Chart 3B: Overall monthly revenue across all categories combined (bar chart)
bq3_monthly_total = df.groupby("month", as_index = False)["order_value"].sum()
print("\n Business Question 3_Chart B: Total Monthly Revenue Across All Categories ($) ")
print(bq3_monthly_total.round(2))

plt.figure(figsize = (10, 5))
sns.barplot(data = bq3_monthly_total, x = "month", y = "order_value", color = "#80b918")
plt.title("Total Monthly Revenue Across All Warehouses and Categories (2025)")
plt.xlabel("Month (2025)")
plt.ylabel("Total Revenue ($)")
import matplotlib.ticker as ticker
plt.gca().yaxis.set_major_formatter(ticker.StrMethodFormatter("${x:,.0f}"))
plt.tight_layout()
plt.savefig("charts/Business_Question_3_Second_Chart_total_monthly_revenue.png", dpi = 150, bbox_inches = "tight")
plt.show()
# Finding: From October to November, total monthly revenue witnessed the highest increase, 
# rising by over $261,000 and reaching its peak in December.

# 8. SAVE CLEAN DATA
df.to_csv("data/clean_data.csv", index = False)
print("\n Capstone complete. Clean data saved to data/clean_data.csv")