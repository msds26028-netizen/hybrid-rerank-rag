# Data Cleaning and SQL
Data cleaning means finding and fixing problems such as missing values, duplicates, inconsistent formats, wrong data types and outliers before analysis.
In SQL, DISTINCT removes duplicate rows, and ROW_NUMBER() OVER (PARTITION BY ...) helps to keep one row per key.
COALESCE replaces NULL with a default value, TRIM removes extra spaces, and UPPER or LOWER standardise text case.
CAST converts a column to another data type, for example a text date into a DATE.
GROUP BY with HAVING finds groups that break a rule, for example customer IDs that appear more than once.
Outliers can be found with the interquartile range rule: values below Q1 - 1.5*IQR or above Q3 + 1.5*IQR.
