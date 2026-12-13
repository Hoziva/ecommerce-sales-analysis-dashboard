# E-commerce Sales Analysis and Interactive Dashboard

## 1. Project Overview

The E-commerce Sales Analysis Dashboard is an interactive data analytics application developed using Python and Streamlit. The project analyzes e-commerce product sales, revenue performance, product categories, and customer reviews.

The dashboard provides interactive visualizations and filters to help users explore sales patterns and identify product performance.

## 2. Project Objectives

- Analyze monthly e-commerce sales performance.
- Calculate estimated revenue from product sales.
- Compare revenue across product categories.
- Identify the top-performing products.
- Analyze customer review ratings.
- Present insights through interactive visualizations.

## 3. Technologies Used

- Python
- Streamlit
- Pandas
- Plotly
- Visual Studio Code

## 4. Dashboard Features

**Overview:** Displays monthly sales performance and revenue by category.

**Sales:** Presents monthly revenue trends and category performance.

**Products:** Displays the top 10 products, product counts by category, and revenue versus review rating.

**Reviews:** Analyzes review score distribution and average ratings by category.

**Data:** Displays product sales details and provides filtered CSV downloads.

Additional features include category filters, month filters, product search, and KPI cards.

## 5. Methodology

The dataset is loaded and processed using Pandas. Monthly sales columns are transformed into a structured format using the melt operation.

Revenue is calculated using:

Estimated Revenue = Units Sold × Product Price

Plotly is used to create interactive charts, while Streamlit provides the dashboard interface and filtering functionality.

## 6. Conclusion

The project demonstrates the application of Python-based data analytics and interactive visualization techniques in e-commerce sales analysis. It provides a convenient way to explore sales performance, product information, and customer review trends through an interactive dashboard.

## 7. How to Run the Project

Install the required libraries:

`pip install -r requirements.txt`

Run the application:

`python -m streamlit run app.py`

Open the local Streamlit URL displayed in the terminal.