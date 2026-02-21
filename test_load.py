from src.io import load_monthly_branch_sales, load_category_summary_by_branch

sales = load_monthly_branch_sales("second_file_modified.csv").df
cat = load_category_summary_by_branch("fourth_file_modified.csv").df

print(sales.head())
print(cat.head())
print(cat.columns)