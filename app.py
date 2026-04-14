from flask import Flask, render_template, Response, send_file, request
import pyodbc
import pandas as pd
import io
from io import BytesIO

# ---------------------------------------------------------
# Initialize Flask application
# ---------------------------------------------------------
app = Flask(__name__)

# ---------------------------------------------------------
# SQL Server connection
# ---------------------------------------------------------
# Make sure your server name and database name are correct
connection = pyodbc.connect(
    'Driver={SQL Server};'
    'Server=DESKTOMINATOR;'
    'Database=DataWarehouseAnalytics;'
    'Trusted_Connection=yes;'
)

cursor = connection.cursor()

def get_df(query):
    cursor = connection.cursor()
    cursor.execute(query)
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    return pd.DataFrame.from_records(rows, columns=columns)

df = get_df("SELECT * FROM gold.dim_customers")
df = get_df("SELECT * FROM gold.dim_products")
df = get_df("SELECT Top 50 * FROM gold.fact_sales")


# ---------------------------------------------------------
# welcome page route
# ---------------------------------------------------------
@app.route("/")
def welcome():
    return render_template("welcome.html")
# ---------------------------------------------------------
# Homepage route
# ---------------------------------------------------------
@app.route("/home")
def home():
    return render_template("index.html")

# ---------------------------------------------------------
# Tools route
# ---------------------------------------------------------
@app.route("/tools")
def tools():
    return render_template("tools.html")

# ---------------------------------------------------------
# Reports route
# ---------------------------------------------------------
@app.route('/reports')
def reports():
    return render_template('reports.html')

# ---------------------------------------------------------
# Customers route
# ---------------------------------------------------------
@app.route("/customers")
def customers():
    # Execute SQL query
    cursor.execute("SELECT * FROM gold.dim_customers")
    rows = cursor.fetchall()

    # Extract column names
    columns = [col[0] for col in cursor.description]

    # Convert SQL rows to Pandas DataFrame
    df = pd.DataFrame.from_records(rows, columns=columns)

    # Convert DataFrame to HTML table
    html_table = df.to_html(classes="table table-striped table-bordered")

    # Return HTML page
    return render_template("customers.html", table=html_table)

# ---------------------------------------------------------
# Products route
# ---------------------------------------------------------
@app.route("/products")
def products():
    # Execute SQL query
    cursor.execute("SELECT * FROM gold.dim_products")
    rows = cursor.fetchall()

    # Extract column names
    columns = [col[0] for col in cursor.description]

    # Convert SQL rows to Pandas DataFrame
    df = pd.DataFrame.from_records(rows, columns=columns)

    # Convert DataFrame to HTML table
    html_table = df.to_html(classes="table table-striped table-bordered")

    # Return HTML page
    return render_template("products.html", table=html_table)

# ---------------------------------------------------------
# Sales route
# ---------------------------------------------------------
@app.route("/sales")
def sales():
    # Execute SQL query (last 50 sales)
    cursor.execute("""
        SELECT TOP 50 *
        FROM gold.fact_sales
        ORDER BY order_date DESC
    """)
    rows = cursor.fetchall()

    # Extract column names
    columns = [col[0] for col in cursor.description]

    # Convert SQL rows to Pandas DataFrame
    df = pd.DataFrame.from_records(rows, columns=columns)

    # Convert DataFrame to HTML table
    html_table = df.to_html(classes="table table-striped table-bordered")

    # Return HTML page
    return render_template("reports/sales.html", table=html_table)

# ---------------------------------------------------------
# Sales by date route
# ---------------------------------------------------------
@app.route("/reports/sales_by_date", methods=["GET", "POST"])
def report_sales_by_date():
    data = None
    columns = None

    if request.method == "POST":
        date_from = request.form["from"]
        date_to = request.form["to"]

        cursor = connection.cursor()
        cursor.execute("EXEC SalesByDate @from=?, @to=?", (date_from, date_to))
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        data = rows

    return render_template("reports/sales_by_date.html", data=data, columns=columns)


# ---------------------------------------------------------
# Sales by customer route
# ---------------------------------------------------------
@app.route("/reports/sales_by_customer", methods=["GET", "POST"])
def report_sales_by_customer():
    data = None
    columns = None

    if request.method == "POST":
        customer_id = request.form["customer_id"]

        cursor = connection.cursor()
        cursor.execute("EXEC SalesByCustomer @customer_id=?", (customer_id,))
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        data = rows

    return render_template("reports/sales_by_customer.html", data=data, columns=columns)

# ---------------------------------------------------------
# Sales by product route
# ---------------------------------------------------------
@app.route("/reports/sales_by_product", methods=["GET", "POST"])
def report_sales_by_product():
    data = None
    columns = None

    if request.method == "POST":
        product_id = request.form["product_id"]

        cursor = connection.cursor()
        cursor.execute("EXEC SalesByProduct @product_id=?", (product_id,))
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        data = rows

    return render_template("reports/sales_by_product.html", data=data, columns=columns)

# ---------------------------------------------------------
# Top products route
# ---------------------------------------------------------
@app.route("/reports/top_products")
def report_top_products():
    cursor = connection.cursor()
    cursor.execute("EXEC TopProducts")
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    return render_template("reports/top_products.html", data=rows, columns=columns)

# ---------------------------------------------------------
# Top customers route
# ---------------------------------------------------------
@app.route("/reports/top_customers")
def report_top_customers():
    cursor = connection.cursor()
    cursor.execute("EXEC TopCustomers")
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    return render_template("reports/top_customers.html", data=rows, columns=columns)

# ---------------------------------------------------------
# Sales by country route
# ---------------------------------------------------------
@app.route("/reports/sales_by_country")
def report_sales_by_country():
    cursor = connection.cursor()
    cursor.execute("EXEC SalesByCountry")
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    return render_template("reports/sales_by_country.html", data=rows, columns=columns)

# ---------------------------------------------------------
# Category performance route
# ---------------------------------------------------------
@app.route("/reports/category_performance")
def report_category_performance():
    cursor = connection.cursor()
    cursor.execute("EXEC CategoryPerformance")
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    return render_template("reports/category_performance.html", data=rows, columns=columns)

# ---------------------------------------------------------
# Monthly growth route
# ---------------------------------------------------------
@app.route("/reports/monthly_growth")
def report_monthly_growth():
    cursor = connection.cursor()
    cursor.execute("EXEC MonthlyGrowth")
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    return render_template("reports/monthly_growth.html", data=rows, columns=columns)

# ---------------------------------------------------------
# Customer activity route
# ---------------------------------------------------------
@app.route("/reports/customer_activity", methods=["GET", "POST"])
def report_customer_activity():
    data = None
    columns = None

    if request.method == "POST":
        customer_id = request.form["customer_id"]

        cursor = connection.cursor()
        cursor.execute("EXEC CustomerActivity @customer_id=?", (customer_id,))
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        data = rows

    return render_template("reports/customer_activity.html", data=data, columns=columns)

# ---------------------------------------------------------
# Product performance route
# ---------------------------------------------------------
@app.route("/reports/product_performance", methods=["GET", "POST"])
def report_product_performance():
    data = None
    columns = None

    if request.method == "POST":
        product_id = request.form["product_id"]

        cursor = connection.cursor()
        cursor.execute("EXEC ProductPerformanceOverTime @product_id=?", (product_id,))
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        data = rows

    return render_template("reports/product_performance.html", data=data, columns=columns)

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    cursor = connection.cursor()

    # 1. Ani reali
    cursor.execute("EXEC GetYears")
    years = [row.Year for row in cursor.fetchall()]

    selected_year = request.form.get("year")

    # ------------------------------
    # VARIANTA FILTRATĂ PE AN
    # ------------------------------
    if selected_year and selected_year != "ALL":

        # KPI filtrat
        cursor.execute("EXEC KPIOverview_ByYear @year = ?", selected_year)
        kpi = cursor.fetchone()
        total_sales, total_customers, total_products = kpi

        # Profit filtrat
        cursor.execute("EXEC sp_DashboardDataByYear @year = ?", selected_year)
        data = cursor.fetchone()
        total_revenue = data.TotalRevenue
        total_cost = data.TotalCost
        profit = data.Profit
        profit_margin = data.ProfitMargin

        # Trenduri filtrate
        cursor.execute("EXEC sales_TrendsOverMonths_ByYear @year = ?", selected_year)
        rows = cursor.fetchall()
        months = [f"{row[1]} {row[0]}" for row in rows]
        sales = [row[2] for row in rows]

        # Top customers filtrat
        cursor.execute("EXEC TopCustomers_ByYear @year = ?", selected_year)
        top_customers = cursor.fetchall()

        # Top products filtrat
        cursor.execute("EXEC TopProducts_ByYear @year = ?", selected_year)
        top_products = cursor.fetchall()

    # ------------------------------
    # VARIANTA ALL (DEFAULT)
    # ------------------------------
    else:

        # KPI default
        cursor.execute("EXEC KPIOverview")
        kpi = cursor.fetchone()
        total_sales, total_customers, total_products = kpi

        # Trenduri default
        cursor.execute("EXEC sales_TrendsOverMonths")
        rows = cursor.fetchall()
        months = [f"{row[1]} {row[0]}" for row in rows]
        sales = [row[2] for row in rows]

        # Top customers default
        cursor.execute("EXEC TopCustomers")
        top_customers = cursor.fetchall()

        # Top products default
        cursor.execute("EXEC TopProducts")
        top_products = cursor.fetchall()

        # Profit default
        cursor.execute("EXEC sp_DashboardProfit")
        row = cursor.fetchone()
        total_revenue = row.TotalRevenue
        total_cost = row.TotalCost
        profit = row.Profit
        profit_margin = row.ProfitMargin

    return render_template(
        "dashboard.html",
        years=years,
        selected_year=selected_year,

        total_sales=total_sales,
        total_customers=total_customers,
        total_products=total_products,

        total_revenue=total_revenue,
        total_cost=total_cost,
        profit=profit,
        profit_margin=profit_margin,

        months=months,
        sales=sales,
        top_customers=top_customers,
        top_products=top_products
    )

@app.route('/dashboard/customers')
def dashboard_customers():
    return render_template('dashboard_customers.html')

@app.route('/dashboard/products')
def dashboard_products():
    return render_template('dashboard_products.html')

# ---------------------------------------------------------
# Export customers to CSV route
# ---------------------------------------------------------
@app.route("/export/customers/csv")
def export_customers_csv():
    df = get_customers_df()
    csv_data = df.to_csv(index=False)

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=customers.csv"}
    )


@app.route("/export/customers/excel")
def export_customers_excel():
    df = get_customers_df()

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Customers")

    output.seek(0)

    return Response(
        output,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment;filename=customers.xlsx"}
    )
# ---------------------------------------------------------
# Run Flask application
# ---------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)