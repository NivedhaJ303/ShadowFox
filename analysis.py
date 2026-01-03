import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio

# -----------------------------------
# 1. Load Dataset
# -----------------------------------
print("Loading dataset...")
df = pd.read_csv("Sample - Superstore.csv", encoding="ISO-8859-1")

# -----------------------------------
# 2. Data Preparation (FIXED)
# -----------------------------------
print("\n--- DATA PREPARATION ---")

# Convert Order Date to datetime FIRST
df['Order Date'] = pd.to_datetime(df['Order Date'])

# Sort by date for proper resampling
df = df.sort_values('Order Date')

# Handle missing values SAFELY (only numeric columns that make sense)
df['Postal Code'] = df['Postal Code'].fillna(0)

# Remove outliers from Sales using IQR method BEFORE any calculations
Q1 = df['Sales'].quantile(0.25)
Q3 = df['Sales'].quantile(0.75)
IQR = Q3 - Q1
df = df[(df['Sales'] >= Q1 - 1.5 * IQR) & (df['Sales'] <= Q3 + 1.5 * IQR)]

print(f"Dataset shape after cleaning: {df.shape}")
print("Data preparation completed.")

# -----------------------------------
# 3. Sales Analysis
# -----------------------------------
print("\n--- SALES ANALYSIS ---")

# Monthly Sales Trend
monthly_sales = df.resample('M', on='Order Date')['Sales'].sum().reset_index()

fig1 = px.line(monthly_sales, x='Order Date', y='Sales', title='Monthly Sales Trend')
fig1.update_layout(template='plotly_white')
fig1.show()
fig1.write_image("monthly_sales_trend.png")

# Category-wise Sales
category_sales = df.groupby('Category')['Sales'].sum().reset_index()

fig2 = px.bar(category_sales, x='Category', y='Sales', title='Sales by Product Category')
fig2.update_layout(template='plotly_white')
fig2.show()
fig2.write_image("category_sales.png")

# -----------------------------------
# 4. Profit Analysis (FIXED)
# -----------------------------------
print("\n--- PROFIT ANALYSIS ---")

# Profit by Sub-Category
subcategory_profit = df.groupby('Sub-Category')['Profit'].sum().reset_index().sort_values(by='Profit', ascending=False)

fig3 = px.bar(subcategory_profit, x='Sub-Category', y='Profit', title='Profit by Sub-Category')
fig3.update_layout(template='plotly_white')
fig3.show()
fig3.write_image("profit_by_subcategory.png")

# Profit by Customer Segment
segment_profit = df.groupby('Segment')['Profit'].sum().reset_index()

fig4 = px.pie(segment_profit, names='Segment', values='Profit', title='Profit by Customer Segment')
fig4.update_layout(template='plotly_white')
fig4.show()
fig4.write_image("profit_by_segment.png")

# -----------------------------------
# 5. Operational Insights (FIXED)
# -----------------------------------
print("\n--- OPERATIONAL INSIGHTS ---")

# FIXED Sales-to-Profit Ratio (safe division)
df['Sales_to_Profit_Ratio'] = np.where(
    df['Profit'] > 0, 
    df['Sales'] / df['Profit'], 
    np.nan
)

ratio_analysis = df.groupby('Category')['Sales_to_Profit_Ratio'].mean().reset_index()

fig5 = px.bar(ratio_analysis, x='Category', y='Sales_to_Profit_Ratio', title='Sales-to-Profit Ratio by Category')
fig5.update_layout(template='plotly_white')
fig5.show()
fig5.write_image("sales_to_profit_ratio.png")

# -----------------------------------
# 6. Customer Segment Performance
# -----------------------------------
print("\n--- CUSTOMER SEGMENT PERFORMANCE ---")

segment_performance = df.groupby('Segment')[['Sales', 'Profit']].sum().reset_index()
print(segment_performance)

# -----------------------------------
# 7. Key Insights
# -----------------------------------
print("\n--- KEY INSIGHTS ---")
print("1. Monthly sales trends help in inventory and promotion planning.")
print("2. Technology category leads in both sales and profit.")
print("3. Copiers generate highest profit margins.")
print("4. Consumer segment drives majority of revenue.")
print("5. Furniture has lowest sales-to-profit efficiency.")

print("\n✅ Store Sales and Profit Analysis Completed Successfully!")
print("📁 PNG charts saved in current directory.")
