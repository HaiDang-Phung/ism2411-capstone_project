'''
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
'''
import pandas as pd
df = pd.read_csv("data/capstone_shipments.csv")  
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())