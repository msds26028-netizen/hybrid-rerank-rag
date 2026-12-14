# Pandas for Data Analysis
Pandas is an open-source Python library for working with tabular data. Its two core data structures are the Series, a one-dimensional labelled array, and the DataFrame, a two-dimensional table of rows and columns where each column can hold a different data type.
Data is usually loaded with functions such as read_csv, read_excel and read_sql. After loading, head(), info() and describe() give a quick overview of the shape, column types, missing values and summary statistics.
Selection is done with loc for label-based indexing and iloc for position-based indexing. Boolean masks filter rows, for example df[df["age"] > 30].
Missing values are represented as NaN. They can be detected with isna(), removed with dropna() or replaced with fillna(), for example by the column mean or median.
The groupby operation follows the split-apply-combine pattern: the data is split into groups, a function such as sum or mean is applied to each group, and the results are combined into a new table.
Tables are combined with merge, which works like a SQL join (inner, left, right, outer), and with concat, which stacks tables vertically or horizontally.
Pandas is built on top of NumPy, so vectorised operations on whole columns are much faster than Python loops.
