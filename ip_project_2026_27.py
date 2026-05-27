import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ==================================================
# PAGE CONFIGURATION
# ==================================================
st.set_page_config(
    page_title="Supermarket Product Accounting Software 2026-27",
    page_icon="🛒",
    layout="wide"
)

# ==================================================
# TITLE
# ==================================================
st.title("🛒 Supermarket Product Accounting Software")
st.write("Fast Moving and Slow Moving Product Analysis System")

# ==================================================
# SIDEBAR
# ==================================================
st.sidebar.title("📌 Navigation")

st.sidebar.success("Dataset Loaded Successfully")

st.sidebar.info(
    """
    FEATURES:
    
    ✅ Dashboard Metrics
    ✅ Product Search
    ✅ Category Filter
    ✅ Fast Moving Products
    ✅ Slow Moving Products
    ✅ Low Stock Alerts
    ✅ Charts & Analytics
    ✅ Download Reports
    """
)

# ==================================================
# LOAD CSV FILE
# ==================================================
try:

    # LOAD CSV FILE
    df = pd.read_csv(
        r"C:\Users\sys\AppData\Local\Programs\Python\Python313\Scripts\data.csv",
        encoding="utf-8-sig"
    )

    # ==================================================
    # CLEAN COLUMN NAMES
    # ==================================================
    df.columns = df.columns.str.strip()

    df.columns = df.columns.str.replace(
        '\ufeff',
        '',
        regex=True
    )

    # ==================================================
    # REQUIRED COLUMNS
    # ==================================================
    required_columns = [
        "Product_ID",
        "Product_Name",
        "Category",
        "Price",
        "Stock_Quantity",
        "Quantity_Sold",
        "Sales_Amount",
        "Stock_Remaining"
    ]

    # ==================================================
    # CHECK MISSING COLUMNS
    # ==================================================
    missing_columns = []

    for column in required_columns:

        if column not in df.columns:
            missing_columns.append(column)

    # ==================================================
    # SHOW ERROR IF COLUMNS MISSING
    # ==================================================
    if missing_columns:

        st.error(
            f"""
            ❌ Missing Columns Found
            
            Missing:
            {missing_columns}
            
            Please check your CSV file headers.
            """
        )

        st.stop()

    # ==================================================
    # CONVERT NUMERIC COLUMNS
    # ==================================================
    numeric_columns = [
        "Price",
        "Stock_Quantity",
        "Quantity_Sold",
        "Sales_Amount",
        "Stock_Remaining"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # ==================================================
    # REMOVE EMPTY ROWS
    # ==================================================
    df = df.dropna()

    # ==================================================
    # DASHBOARD
    # ==================================================
    st.subheader("📊 Dashboard")

    total_products = len(df)

    total_sales = df["Sales_Amount"].sum()

    total_quantity_sold = df["Quantity_Sold"].sum()

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Products",
            total_products
        )

    with col2:

        st.metric(
            "Total Revenue",
            f"₹ {total_sales:,.0f}"
        )

    with col3:

        st.metric(
            "Total Quantity Sold",
            int(total_quantity_sold)
        )

    # ==================================================
    # CATEGORY FILTER
    # ==================================================
    st.subheader("📂 Filter Products")

    category_list = sorted(
        df["Category"].unique()
    )

    selected_category = st.selectbox(
        "Select Category",
        ["All"] + list(category_list)
    )

    # ==================================================
    # FILTER LOGIC
    # ==================================================
    if selected_category == "All":

        filtered_df = df.copy()

    else:

        filtered_df = df[
            df["Category"] == selected_category
        ]

    # ==================================================
    # PRODUCT TABLE
    # ==================================================
    st.subheader("📋 Product Data")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # ==================================================
    # SEARCH PRODUCT
    # ==================================================
    st.subheader("🔍 Search Product")

    search = st.text_input(
        "Enter Product Name"
    )

    if search:

        result = filtered_df[
            filtered_df["Product_Name"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

        st.write("### Search Results")

        st.dataframe(
            result,
            use_container_width=True
        )

    # ==================================================
    # ANALYSIS METHOD
    # ==================================================
    st.subheader("⚙ Product Analysis")

    option = st.selectbox(
        "Select Analysis Method",
        [
            "Quantity Sold",
            "Sales Amount",
            "Stock Remaining"
        ]
    )

    # ==================================================
    # FAST & SLOW MOVING PRODUCTS
    # ==================================================
    if option == "Quantity Sold":

        fast = filtered_df.sort_values(
            by="Quantity_Sold",
            ascending=False
        ).head(5)

        slow = filtered_df.sort_values(
            by="Quantity_Sold",
            ascending=True
        ).head(5)

        chart_column = "Quantity_Sold"

    elif option == "Sales Amount":

        fast = filtered_df.sort_values(
            by="Sales_Amount",
            ascending=False
        ).head(5)

        slow = filtered_df.sort_values(
            by="Sales_Amount",
            ascending=True
        ).head(5)

        chart_column = "Sales_Amount"

    else:

        # LOW STOCK = FAST MOVING
        fast = filtered_df.sort_values(
            by="Stock_Remaining",
            ascending=True
        ).head(5)

        # HIGH STOCK = SLOW MOVING
        slow = filtered_df.sort_values(
            by="Stock_Remaining",
            ascending=False
        ).head(5)

        chart_column = "Stock_Remaining"

    # ==================================================
    # DISPLAY FAST & SLOW PRODUCTS
    # ==================================================
    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🚀 Fast Moving Products")

        st.dataframe(
            fast,
            use_container_width=True
        )

    with col2:

        st.subheader("🐢 Slow Moving Products")

        st.dataframe(
            slow,
            use_container_width=True
        )

    # ==================================================
    # LOW STOCK ALERT
    # ==================================================
    st.subheader("⚠ Low Stock Alert")

    low_stock = df[
        df["Stock_Remaining"] < 20
    ]

    if not low_stock.empty:

        st.warning(
            "Some products are low in stock!"
        )

        st.dataframe(
            low_stock,
            use_container_width=True
        )

    else:

        st.success(
            "All stock levels are good."
        )

    # ==================================================
    # BAR CHART
    # ==================================================
    st.subheader("📊 Fast Moving Product Chart")

    fig, ax = plt.subplots(
        figsize=(10, 5)
    )

    ax.bar(
        fast["Product_Name"],
        fast[chart_column]
    )

    plt.xticks(rotation=45)

    ax.set_xlabel("Products")

    ax.set_ylabel(chart_column)

    ax.set_title("Fast Moving Products")

    st.pyplot(fig)

    # ==================================================
    # PIE CHART
    # ==================================================
    st.subheader("🥧 Category Distribution")

    category_count = df["Category"].value_counts()

    fig2, ax2 = plt.subplots()

    ax2.pie(
        category_count,
        labels=category_count.index,
        autopct="%1.1f%%"
    )

    ax2.set_title(
        "Product Category Distribution"
    )

    st.pyplot(fig2)

    # ==================================================
    # TOP SELLING PRODUCT
    # ==================================================
    st.subheader("🏆 Top Selling Product")

    top_product = df.sort_values(
        by="Quantity_Sold",
        ascending=False
    ).head(1)

    st.success(
        f"""
        Best Selling Product:
        {top_product.iloc[0]['Product_Name']}
        """
    )

    # ==================================================
    # DOWNLOAD REPORTS
    # ==================================================
    st.subheader("⬇ Download Reports")

    # FAST MOVING REPORT
    fast_csv = fast.to_csv(
        index=False
    )

    st.download_button(
        label="Download Fast Moving Report",
        data=fast_csv,
        file_name="fast_moving_products.csv",
        mime="text/csv"
    )

    # SLOW MOVING REPORT
    slow_csv = slow.to_csv(
        index=False
    )

    st.download_button(
        label="Download Slow Moving Report",
        data=slow_csv,
        file_name="slow_moving_products.csv",
        mime="text/csv"
    )

# ==================================================
# FILE NOT FOUND ERROR
# ==================================================
except FileNotFoundError:

    st.error(
        """
        ❌ CSV File Not Found
        
        Please check:
        
        1. File location
        2. File name
        3. CSV file existence
        """
    )

# ==================================================
# GENERAL ERROR HANDLING
# ==================================================
except Exception as e:

    st.error(
        f"""
        ❌ Problem Reading File
        
        Error Details:
        {e}
        """
    )
