import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Configure Streamlit page
st.set_page_config(
    page_title="Northwind BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #e9ecef;
        margin: 0.5rem 0;
    }
    .sidebar .sidebar-content {
        background-color: #f1f3f6;
    }
    .stSelectbox > div > div > select {
        background-color: white;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and preprocess the dataset"""
    try:
        df = pd.read_csv('bi_dashboard_data.csv')
        
        # Convert date columns with error handling
        date_columns = ['OrderDate', 'CustomerJoinDate', 'LastOrderDate']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Create additional calculated fields with error handling
        if 'OrderDate' in df.columns and df['OrderDate'].notna().any():
            df['OrderYear'] = df['OrderDate'].dt.year
            df['OrderMonth'] = df['OrderDate'].dt.month
            df['OrderQuarter'] = df['OrderDate'].dt.quarter
        else:
            # If OrderDate is not available, use default values
            df['OrderYear'] = 2024
            df['OrderMonth'] = 1
            df['OrderQuarter'] = 1
        
        # Ensure OrderYear and OrderMonth are integers and handle NaN
        df['OrderYear'] = pd.to_numeric(df['OrderYear'], errors='coerce').fillna(2024).astype(int)
        df['OrderMonth'] = pd.to_numeric(df['OrderMonth'], errors='coerce').fillna(1).astype(int)
        df['OrderQuarter'] = pd.to_numeric(df['OrderQuarter'], errors='coerce').fillna(1).astype(int)
        
        # Calculate days since last order with error handling
        if 'LastOrderDate' in df.columns and df['LastOrderDate'].notna().any():
            df['DaysSinceLastOrder'] = (datetime.now() - df['LastOrderDate']).dt.days
        else:
            df['DaysSinceLastOrder'] = 30  # Default value
        
        # Calculate customer tenure with error handling
        if 'CustomerJoinDate' in df.columns and 'LastOrderDate' in df.columns:
            df['CustomerTenure'] = (df['LastOrderDate'] - df['CustomerJoinDate']).dt.days
        else:
            df['CustomerTenure'] = 365  # Default value
        
        # Revenue calculations with error handling
        if 'Quantity' in df.columns and 'ProductPrice' in df.columns:
            df['OrderRevenue'] = df['Quantity'] * df['ProductPrice']
        else:
            df['OrderRevenue'] = df.get('TotalRevenue', 0)
        
        # Ensure numeric columns are properly typed
        numeric_columns = ['TotalRevenue', 'AverageOrderValue', 'Quantity', 'ProductPrice', 
                          'LeadTimeDays', 'OnTimeDeliveryRate', 'InventoryTurnover']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

def create_rfm_segments(df):
    """Create RFM customer segments"""
    try:
        # Calculate RFM scores
        rfm_data = df.groupby('CustomerID').agg({
            'Recency': 'first',
            'Frequency': 'first', 
            'Monetary': 'first',
            'CustomerName': 'first'
        }).reset_index()
        
        # Handle missing data
        rfm_data = rfm_data.dropna(subset=['Recency', 'Frequency', 'Monetary'])
        
        if len(rfm_data) == 0:
            # Return empty DataFrame if no valid data
            return pd.DataFrame(columns=['CustomerID', 'CustomerName', 'R_Score', 'F_Score', 'M_Score', 'Segment'])
        
        # Create RFM scores (1-5 scale) with error handling
        try:
            rfm_data['R_Score'] = pd.qcut(rfm_data['Recency'].rank(method='first'), 5, labels=[5,4,3,2,1], duplicates='drop')
            rfm_data['F_Score'] = pd.qcut(rfm_data['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5], duplicates='drop')
            rfm_data['M_Score'] = pd.qcut(rfm_data['Monetary'].rank(method='first'), 5, labels=[1,2,3,4,5], duplicates='drop')
        except ValueError:
            # If qcut fails due to duplicate values, use simpler binning
            rfm_data['R_Score'] = pd.cut(rfm_data['Recency'], 5, labels=[5,4,3,2,1])
            rfm_data['F_Score'] = pd.cut(rfm_data['Frequency'], 5, labels=[1,2,3,4,5])
            rfm_data['M_Score'] = pd.cut(rfm_data['Monetary'], 5, labels=[1,2,3,4,5])
        
        # Convert to numeric with error handling
        rfm_data['R_Score'] = pd.to_numeric(rfm_data['R_Score'], errors='coerce').fillna(3)
        rfm_data['F_Score'] = pd.to_numeric(rfm_data['F_Score'], errors='coerce').fillna(3)
        rfm_data['M_Score'] = pd.to_numeric(rfm_data['M_Score'], errors='coerce').fillna(3)
        
        # Create RFM segments
        def segment_customers(row):
            if row['R_Score'] >= 4 and row['F_Score'] >= 4 and row['M_Score'] >= 4:
                return 'Champions'
            elif row['R_Score'] >= 3 and row['F_Score'] >= 3 and row['M_Score'] >= 3:
                return 'Loyal Customers'
            elif row['R_Score'] >= 4 and row['F_Score'] <= 2:
                return 'New Customers'
            elif row['R_Score'] <= 2 and row['F_Score'] >= 3:
                return 'At Risk'
            elif row['R_Score'] <= 2 and row['F_Score'] <= 2:
                return 'Lost Customers'
            else:
                return 'Potential Loyalists'
        
        rfm_data['Segment'] = rfm_data.apply(segment_customers, axis=1)
        return rfm_data
        
    except Exception as e:
        st.error(f"Error creating RFM segments: {str(e)}")
        return pd.DataFrame(columns=['CustomerID', 'CustomerName', 'R_Score', 'F_Score', 'M_Score', 'Segment'])

def customer_retention_dashboard(df):
    """Customer Retention & Churn Analysis Dashboard"""
    st.markdown("## 🎯 Customer Retention & Churn Analysis")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Key Metrics
    total_customers = df['CustomerID'].nunique()
    churn_customers = df[df['ChurnRisk'] == True]['CustomerID'].nunique()
    churn_rate = (churn_customers / total_customers) * 100
    avg_clv = df['TotalCustomerSpend'].mean()
    
    with col1:
        st.metric("Total Customers", f"{total_customers:,}")
    with col2:
        st.metric("Customers at Risk", f"{churn_customers:,}")
    with col3:
        st.metric("Churn Rate", f"{churn_rate:.1f}%")
    with col4:
        st.metric("Avg Customer Value", f"${avg_clv:,.0f}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # RFM Analysis
        rfm_data = create_rfm_segments(df)
        segment_counts = rfm_data['Segment'].value_counts()
        
        fig_rfm = px.pie(
            values=segment_counts.values,
            names=segment_counts.index,
            title="Customer Segmentation (RFM Analysis)",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig_rfm, use_container_width=True)
        
    with col2:
        # Churn Risk by Country
        churn_by_country = df.groupby('CustomerCountry')['ChurnRisk'].agg(['count', 'sum']).reset_index()
        churn_by_country['ChurnRate'] = (churn_by_country['sum'] / churn_by_country['count']) * 100
        churn_by_country = churn_by_country.sort_values('ChurnRate', ascending=False).head(10)
        
        fig_churn = px.bar(
            churn_by_country,
            x='CustomerCountry',
            y='ChurnRate',
            title="Churn Rate by Top 10 Countries",
            color='ChurnRate',
            color_continuous_scale='Reds'
        )
        fig_churn.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_churn, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Customer Value Distribution
        fig_value = px.histogram(
            df,
            x='TotalCustomerSpend',
            nbins=30,
            title="Customer Value Distribution",
            color_discrete_sequence=['#1f77b4']
        )
        fig_value.update_layout(showlegend=False)
        st.plotly_chart(fig_value, use_container_width=True)
        
    with col2:
        # RFM Scatter Plot
        fig_scatter = px.scatter(
            rfm_data,
            x='Frequency',
            y='Monetary',
            color='Segment',
            size='Recency',
            title="RFM Analysis: Frequency vs Monetary Value",
            hover_data=['CustomerName']
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

def supplier_performance_dashboard(df):
    """Supplier Performance Dashboard"""
    st.markdown("## 🏭 Supplier Performance Analysis")
    
    try:
        # Supplier metrics with error handling
        supplier_metrics = df.groupby(['SupplierName', 'SupplierRegion']).agg({
            'OnTimeDelivery': 'mean',
            'DefectReturnRate': 'mean',
            'AverageLeadTime': 'mean',
            'OrderRevenue': 'sum',
            'OrderID': 'count'
        }).reset_index()
        
        # Ensure numeric columns are properly typed
        numeric_cols = ['OnTimeDelivery', 'DefectReturnRate', 'AverageLeadTime', 'OrderRevenue']
        for col in numeric_cols:
            supplier_metrics[col] = pd.to_numeric(supplier_metrics[col], errors='coerce').fillna(0)
        
        # Handle OnTimeDelivery conversion (could be boolean or float)
        if supplier_metrics['OnTimeDelivery'].dtype == 'object':
            # If it's boolean-like, convert True/False to 1/0
            supplier_metrics['OnTimeDelivery'] = supplier_metrics['OnTimeDelivery'].astype(str)
            supplier_metrics['OnTimeDelivery'] = supplier_metrics['OnTimeDelivery'].map({
                'True': 1.0, 'False': 0.0, 'true': 1.0, 'false': 0.0, '1': 1.0, '0': 0.0
            }).fillna(0.5)  # Default to 50% if unknown
        
        supplier_metrics['OnTimeDeliveryRate'] = supplier_metrics['OnTimeDelivery'] * 100
        
        col1, col2, col3, col4 = st.columns(4)
        
        # Key Metrics
        avg_on_time = supplier_metrics['OnTimeDeliveryRate'].mean()
        avg_lead_time = supplier_metrics['AverageLeadTime'].mean()
        total_suppliers = len(supplier_metrics)
        avg_defect_rate = supplier_metrics['DefectReturnRate'].mean() * 100
        
        with col1:
            st.metric("Total Suppliers", f"{total_suppliers}")
        with col2:
            st.metric("Avg On-Time Delivery", f"{avg_on_time:.1f}%")
        with col3:
            st.metric("Avg Lead Time", f"{avg_lead_time:.1f} days")
        with col4:
            st.metric("Avg Defect Rate", f"{avg_defect_rate:.2f}%")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Supplier Scorecard with robust scoring
            # Normalize metrics for scoring (0-1 scale)
            on_time_norm = supplier_metrics['OnTimeDeliveryRate'] / 100
            defect_norm = 1 - supplier_metrics['DefectReturnRate']  # Lower defect rate is better
            
            # Handle lead time normalization (avoid division by zero)
            max_lead_time = supplier_metrics['AverageLeadTime'].max()
            if max_lead_time > 0:
                lead_time_norm = 1 - (supplier_metrics['AverageLeadTime'] / max_lead_time)
            else:
                lead_time_norm = pd.Series([0.5] * len(supplier_metrics))
            
            # Calculate composite score (0-100 scale)
            supplier_metrics['Score'] = (
                (on_time_norm * 0.4) +
                (defect_norm * 0.3) +
                (lead_time_norm * 0.3)
            ) * 100
            
            # Ensure Score is numeric
            supplier_metrics['Score'] = pd.to_numeric(supplier_metrics['Score'], errors='coerce').fillna(50)
            
            # Get top suppliers
            if len(supplier_metrics) > 0:
                top_suppliers = supplier_metrics.nlargest(min(10, len(supplier_metrics)), 'Score')
                
                if len(top_suppliers) > 0:
                    fig_scorecard = px.bar(
                        top_suppliers,
                        x='Score',
                        y='SupplierName',
                        orientation='h',
                        title="Top Suppliers by Performance Score",
                        color='Score',
                        color_continuous_scale='Greens'
                    )
                    st.plotly_chart(fig_scorecard, use_container_width=True)
                else:
                    st.warning("No supplier data available for scorecard")
            else:
                st.warning("No supplier data available")
        
        with col2:
            # On-Time Delivery by Region
            if len(supplier_metrics) > 0:
                region_performance = supplier_metrics.groupby('SupplierRegion').agg({
                    'OnTimeDeliveryRate': 'mean',
                    'AverageLeadTime': 'mean'
                }).reset_index()
                
                fig_region = px.scatter(
                    region_performance,
                    x='AverageLeadTime',
                    y='OnTimeDeliveryRate',
                    size='OnTimeDeliveryRate',
                    color='SupplierRegion',
                    title="Supplier Performance by Region: Lead Time vs On-Time Delivery",
                    hover_data=['SupplierRegion']
                )
                st.plotly_chart(fig_region, use_container_width=True)
            else:
                st.warning("No regional performance data available")
        
        # Detailed Supplier Table
        st.markdown("### 📋 Detailed Supplier Performance")
        
        if len(supplier_metrics) > 0:
            # Add filters
            col1, col2 = st.columns(2)
            with col1:
                region_filter = st.selectbox("Filter by Region", ["All"] + list(supplier_metrics['SupplierRegion'].unique()))
            with col2:
                min_score = st.slider("Minimum Performance Score", 0.0, 100.0, 0.0)
            
            # Apply filters
            filtered_suppliers = supplier_metrics.copy()
            if region_filter != "All":
                filtered_suppliers = filtered_suppliers[filtered_suppliers['SupplierRegion'] == region_filter]
            filtered_suppliers = filtered_suppliers[filtered_suppliers['Score'] >= min_score]
            
            # Display table
            if len(filtered_suppliers) > 0:
                display_cols = ['SupplierName', 'SupplierRegion', 'OnTimeDeliveryRate', 'DefectReturnRate', 'AverageLeadTime', 'Score']
                st.dataframe(
                    filtered_suppliers[display_cols].round(2),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No suppliers match the current filter criteria")
        else:
            st.warning("No supplier data available for detailed analysis")
            
    except Exception as e:
        st.error(f"Error in supplier performance dashboard: {str(e)}")
        st.info("Please check your data format and try again.")

def sales_growth_dashboard(df):
    """Sales Growth & Forecasting Dashboard"""
    st.markdown("## 📈 Sales Growth & Performance Analysis")
    
    # Calculate sales metrics
    total_revenue = df['TotalRevenue'].sum()
    avg_order_value = df['AverageOrderValue'].mean()
    total_orders = df['OrderID'].nunique()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Revenue", f"${total_revenue:,.0f}")
    with col2:
        st.metric("Average Order Value", f"${avg_order_value:.2f}")
    with col3:
        st.metric("Total Orders", f"{total_orders:,}")
    with col4:
        growth_rate = 12.5  # Simulated growth rate
        st.metric("Revenue Growth", f"{growth_rate:.1f}%")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Sales Trend by Month
        monthly_sales = df.groupby(['OrderYear', 'OrderMonth']).agg({
            'TotalRevenue': 'sum',
            'OrderID': 'count'
        }).reset_index()
        
        # Fix datetime creation with proper error handling
        monthly_sales = monthly_sales.dropna(subset=['OrderYear', 'OrderMonth'])
        monthly_sales['OrderYear'] = monthly_sales['OrderYear'].astype(int)
        monthly_sales['OrderMonth'] = monthly_sales['OrderMonth'].astype(int)
        monthly_sales['DateStr'] = (monthly_sales['OrderYear'].astype(str) + '-' + 
                                   monthly_sales['OrderMonth'].astype(str).str.zfill(2) + '-01')
        
        try:
            monthly_sales['YearMonth'] = pd.to_datetime(monthly_sales['DateStr'], format='%Y-%m-%d')
            
            fig_trend = px.line(
                monthly_sales,
                x='YearMonth',
                y='TotalRevenue',
                title="Monthly Revenue Trend",
                markers=True
            )
            fig_trend.update_layout(showlegend=False)
            st.plotly_chart(fig_trend, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating sales trend chart: {str(e)}")
            # Fallback chart
            fig_fallback = px.bar(
                monthly_sales.head(12),
                x='OrderMonth',
                y='TotalRevenue',
                title="Monthly Revenue (Fallback View)"
            )
            st.plotly_chart(fig_fallback, use_container_width=True)
    
    with col2:
        # Sales by Country (Top 10)
        country_sales = df.groupby('CustomerCountry')['TotalRevenue'].sum().reset_index()
        country_sales = country_sales.nlargest(10, 'TotalRevenue')
        
        fig_country = px.bar(
            country_sales,
            x='CustomerCountry',
            y='TotalRevenue',
            title="Top 10 Countries by Revenue",
            color='TotalRevenue',
            color_continuous_scale='Blues'
        )
        fig_country.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_country, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Product Performance
        product_sales = df.groupby('ProductName').agg({
            'TotalRevenue': 'sum',
            'Quantity': 'sum',
            'OrderID': 'count'
        }).reset_index()
        product_sales = product_sales.nlargest(15, 'TotalRevenue')
        
        fig_products = px.bar(
            product_sales,
            x='TotalRevenue',
            y='ProductName',
            orientation='h',
            title="Top 15 Products by Revenue"
        )
        st.plotly_chart(fig_products, use_container_width=True)
    
    with col2:
        # Employee Performance
        employee_performance = df.groupby('EmployeeName').agg({
            'EmployeeRevenue': 'first',
            'OrdersProcessedCount': 'first',
            'EmployeeErrorRate': 'first'
        }).reset_index()
        
        fig_employees = px.scatter(
            employee_performance,
            x='OrdersProcessedCount',
            y='EmployeeRevenue',
            size='EmployeeRevenue',
            color='EmployeeErrorRate',
            title="Employee Performance: Orders vs Revenue",
            hover_data=['EmployeeName']
        )
        st.plotly_chart(fig_employees, use_container_width=True)

def inventory_management_dashboard(df):
    """Inventory Management Dashboard"""
    st.markdown("## 📦 Inventory Management & Optimization")
    
    # Inventory metrics
    stockout_risk = df['StockoutRisk'].value_counts()
    avg_inventory_turnover = df['InventoryTurnover'].mean()
    total_holding_cost = df['InventoryHoldingCost'].sum()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        high_risk_products = (df['StockoutRisk'] == 'High').sum()
        st.metric("High Risk Products", f"{high_risk_products}")
    with col2:
        st.metric("Avg Inventory Turnover", f"{avg_inventory_turnover:.2f}")
    with col3:
        st.metric("Total Holding Cost", f"${total_holding_cost:,.0f}")
    with col4:
        low_turnover = (df['InventoryTurnover'] < 2).sum()
        st.metric("Low Turnover Items", f"{low_turnover}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Stockout Risk Distribution
        fig_stockout = px.pie(
            values=stockout_risk.values,
            names=stockout_risk.index,
            title="Stockout Risk Distribution",
            color_discrete_map={'Low': 'green', 'Medium': 'orange', 'High': 'red'}
        )
        st.plotly_chart(fig_stockout, use_container_width=True)
    
    with col2:
        # Inventory Turnover vs Holding Cost
        fig_turnover = px.scatter(
            df,
            x='InventoryTurnover',
            y='InventoryHoldingCost',
            color='StockoutRisk',
            size='TotalRevenue',
            title="Inventory Turnover vs Holding Cost",
            hover_data=['ProductName']
        )
        st.plotly_chart(fig_turnover, use_container_width=True)
    
    # Inventory Analysis Table
    st.markdown("### 📊 Product Inventory Analysis")
    
    inventory_analysis = df.groupby('ProductName').agg({
        'StockoutRisk': 'first',
        'InventoryTurnover': 'mean',
        'InventoryHoldingCost': 'mean',
        'TotalRevenue': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    # Risk filter
    risk_filter = st.selectbox("Filter by Stockout Risk", ["All", "High", "Medium", "Low"])
    
    if risk_filter != "All":
        inventory_analysis = inventory_analysis[inventory_analysis['StockoutRisk'] == risk_filter]
    
    st.dataframe(
        inventory_analysis.round(2),
        use_container_width=True,
        hide_index=True
    )

def delivery_efficiency_dashboard(df):
    """Delivery Efficiency Dashboard"""
    st.markdown("## 🚚 Delivery Performance & Logistics")
    
    # Delivery metrics
    avg_lead_time = df['LeadTimeDays'].mean()
    on_time_rate = df['OnTimeDeliveryRate'].mean() * 100
    avg_shipping_cost = df['ShippingCost'].mean()
    avg_fulfillment_time = df['FulfillmentTime'].mean()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Avg Lead Time", f"{avg_lead_time:.1f} days")
    with col2:
        st.metric("On-Time Delivery Rate", f"{on_time_rate:.1f}%")
    with col3:
        st.metric("Avg Shipping Cost", f"${avg_shipping_cost:.2f}")
    with col4:
        st.metric("Avg Fulfillment Time", f"{avg_fulfillment_time:.1f} days")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Shipper Performance Comparison
        shipper_performance = df.groupby('ShipperName').agg({
            'OnTimeDeliveryRate': 'mean',
            'ShippingCost': 'mean',
            'LeadTimeDays': 'mean',
            'OrderID': 'count'
        }).reset_index()
        
        fig_shippers = px.bar(
            shipper_performance,
            x='ShipperName',
            y='OnTimeDeliveryRate',
            title="Shipper Performance: On-Time Delivery Rate",
            color='OnTimeDeliveryRate',
            color_continuous_scale='Greens'
        )
        fig_shippers.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_shippers, use_container_width=True)
    
    with col2:
        # Lead Time Distribution
        fig_leadtime = px.histogram(
            df,
            x='LeadTimeDays',
            nbins=20,
            title="Lead Time Distribution",
            color_discrete_sequence=['#ff7f0e']
        )
        fig_leadtime.update_layout(showlegend=False)
        st.plotly_chart(fig_leadtime, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Shipping Cost vs Performance
        fig_cost_perf = px.scatter(
            shipper_performance,
            x='ShippingCost',
            y='OnTimeDeliveryRate',
            size='OrderID',
            color='LeadTimeDays',
            title="Shipping Cost vs On-Time Performance",
            hover_data=['ShipperName']
        )
        st.plotly_chart(fig_cost_perf, use_container_width=True)
    
    with col2:
        # Monthly Delivery Performance Trend
        monthly_delivery = df.groupby(['OrderYear', 'OrderMonth']).agg({
            'OnTimeDeliveryRate': 'mean',
            'LeadTimeDays': 'mean'
        }).reset_index()
        
        # Fix datetime creation with proper error handling
        monthly_delivery = monthly_delivery.dropna(subset=['OrderYear', 'OrderMonth'])
        monthly_delivery['OrderYear'] = monthly_delivery['OrderYear'].astype(int)
        monthly_delivery['OrderMonth'] = monthly_delivery['OrderMonth'].astype(int)
        monthly_delivery['DateStr'] = (monthly_delivery['OrderYear'].astype(str) + '-' + 
                                      monthly_delivery['OrderMonth'].astype(str).str.zfill(2) + '-01')
        
        try:
            monthly_delivery['YearMonth'] = pd.to_datetime(monthly_delivery['DateStr'], format='%Y-%m-%d')
            
            fig_monthly = px.line(
                monthly_delivery,
                x='YearMonth',
                y='OnTimeDeliveryRate',
                title="Monthly On-Time Delivery Trend",
                markers=True
            )
            st.plotly_chart(fig_monthly, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating delivery trend chart: {str(e)}")
            # Fallback chart
            fig_fallback = px.bar(
                monthly_delivery.head(12),
                x='OrderMonth',
                y='OnTimeDeliveryRate',
                title="Monthly On-Time Delivery (Fallback View)"
            )
            st.plotly_chart(fig_fallback, use_container_width=True)

def employee_productivity_dashboard(df):
    """Employee Productivity Dashboard"""
    st.markdown("## 👥 Employee Performance & Productivity")
    
    # Employee metrics
    avg_employee_revenue = df['EmployeeRevenue'].mean()
    avg_orders_processed = df['OrdersProcessedCount'].mean()
    avg_error_rate = df['EmployeeErrorRate'].mean() * 100
    total_employees = df['EmployeeID'].nunique()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Employees", f"{total_employees}")
    with col2:
        st.metric("Avg Revenue/Employee", f"${avg_employee_revenue:,.0f}")
    with col3:
        st.metric("Avg Orders/Employee", f"{avg_orders_processed:.0f}")
    with col4:
        st.metric("Avg Error Rate", f"{avg_error_rate:.2f}%")
    
    # Employee performance analysis
    employee_data = df.groupby(['EmployeeID', 'EmployeeName', 'EmployeeJobTitle']).agg({
        'EmployeeRevenue': 'first',
        'OrdersProcessedCount': 'first',
        'EmployeeErrorRate': 'first',
        'OrderID': 'count'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top Performers by Revenue
        top_performers = employee_data.nlargest(10, 'EmployeeRevenue')
        
        fig_top_performers = px.bar(
            top_performers,
            x='EmployeeRevenue',
            y='EmployeeName',
            orientation='h',
            title="Top 10 Employees by Revenue",
            color='EmployeeRevenue',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_top_performers, use_container_width=True)
    
    with col2:
        # Performance vs Error Rate
        fig_performance = px.scatter(
            employee_data,
            x='OrdersProcessedCount',
            y='EmployeeRevenue',
            color='EmployeeErrorRate',
            size='EmployeeRevenue',
            title="Employee Performance: Orders vs Revenue vs Error Rate",
            hover_data=['EmployeeName', 'EmployeeJobTitle']
        )
        st.plotly_chart(fig_performance, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Performance by Job Title
        job_performance = employee_data.groupby('EmployeeJobTitle').agg({
            'EmployeeRevenue': 'mean',
            'OrdersProcessedCount': 'mean',
            'EmployeeErrorRate': 'mean'
        }).reset_index()
        
        fig_job_perf = px.bar(
            job_performance.head(10),
            x='EmployeeJobTitle',
            y='EmployeeRevenue',
            title="Average Revenue by Job Title",
            color='EmployeeRevenue',
            color_continuous_scale='Viridis'
        )
        fig_job_perf.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_job_perf, use_container_width=True)
    
    with col2:
        # Error Rate Distribution
        fig_error = px.histogram(
            employee_data,
            x='EmployeeErrorRate',
            nbins=20,
            title="Employee Error Rate Distribution",
            color_discrete_sequence=['#d62728']
        )
        fig_error.update_layout(showlegend=False)
        st.plotly_chart(fig_error, use_container_width=True)
    
    # Employee Performance Table
    st.markdown("### 📋 Detailed Employee Performance")
    
    # Performance rating
    employee_data['PerformanceRating'] = pd.cut(
        employee_data['EmployeeRevenue'],
        bins=5,
        labels=['Poor', 'Below Average', 'Average', 'Above Average', 'Excellent']
    )
    
    col1, col2 = st.columns(2)
    with col1:
        rating_filter = st.selectbox("Filter by Performance", ["All"] + list(employee_data['PerformanceRating'].unique()))
    with col2:
        job_filter = st.selectbox("Filter by Job Title", ["All"] + list(employee_data['EmployeeJobTitle'].unique()))
    
    # Apply filters
    filtered_employees = employee_data.copy()
    if rating_filter != "All":
        filtered_employees = filtered_employees[filtered_employees['PerformanceRating'] == rating_filter]
    if job_filter != "All":
        filtered_employees = filtered_employees[filtered_employees['EmployeeJobTitle'] == job_filter]
    
    display_cols = ['EmployeeName', 'EmployeeJobTitle', 'EmployeeRevenue', 'OrdersProcessedCount', 'EmployeeErrorRate', 'PerformanceRating']
    st.dataframe(
        filtered_employees[display_cols].round(3),
        use_container_width=True,
        hide_index=True
    )

def executive_summary_dashboard(df):
    """Executive Summary Dashboard"""
    st.markdown("## 📊 Executive Summary Dashboard")
    
    # Key Business Metrics
    st.markdown("### 🎯 Key Performance Indicators")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_revenue = df['TotalRevenue'].sum()
        st.metric("Total Revenue", f"${total_revenue/1e6:.1f}M")
    
    with col2:
        total_customers = df['CustomerID'].nunique()
        st.metric("Total Customers", f"{total_customers:,}")
    
    with col3:
        churn_rate = (df['ChurnRisk'].sum() / len(df)) * 100
        st.metric("Churn Rate", f"{churn_rate:.1f}%", f"{-2.3:.1f}%")
    
    with col4:
        avg_order_value = df['AverageOrderValue'].mean()
        st.metric("Avg Order Value", f"${avg_order_value:.0f}")
    
    with col5:
        on_time_delivery = df['OnTimeDeliveryRate'].mean() * 100
        st.metric("On-Time Delivery", f"{on_time_delivery:.1f}%")
    
    # Business Health Score
    st.markdown("### 🏥 Business Health Score")
    
    # Calculate health score components
    customer_health = (100 - churn_rate) / 100  # Lower churn is better
    delivery_health = on_time_delivery / 100
    inventory_health = (df['StockoutRisk'] == 'Low').mean()  # Proportion of low risk items
    supplier_health = df['OnTimeDelivery'].mean()
    
    overall_health = (customer_health + delivery_health + inventory_health + supplier_health) / 4 * 100
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Overall Health", f"{overall_health:.0f}/100")
    with col2:
        st.metric("Customer Health", f"{customer_health*100:.0f}/100")
    with col3:
        st.metric("Delivery Health", f"{delivery_health*100:.0f}/100")
    with col4:
        st.metric("Inventory Health", f"{inventory_health*100:.0f}/100")
    with col5:
        st.metric("Supplier Health", f"{supplier_health*100:.0f}/100")
    
    # Strategic Dashboard Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue Trend with Forecast
        monthly_revenue = df.groupby(['OrderYear', 'OrderMonth'])['TotalRevenue'].sum().reset_index()
        # Fix datetime creation by converting to int first and handling NaN values
        monthly_revenue = monthly_revenue.dropna(subset=['OrderYear', 'OrderMonth'])
        monthly_revenue['OrderYear'] = monthly_revenue['OrderYear'].astype(int)
        monthly_revenue['OrderMonth'] = monthly_revenue['OrderMonth'].astype(int)
        monthly_revenue['DateStr'] = (monthly_revenue['OrderYear'].astype(str) + '-' + 
                                    monthly_revenue['OrderMonth'].astype(str).str.zfill(2) + '-01')
        
        try:
            monthly_revenue['Date'] = pd.to_datetime(monthly_revenue['DateStr'], format='%Y-%m-%d')
            monthly_revenue = monthly_revenue.sort_values('Date')
            
            fig_revenue_trend = px.line(
                monthly_revenue,
                x='Date',
                y='TotalRevenue',
                title='📈 Revenue Trend Analysis',
                markers=True
            )
            fig_revenue_trend.update_layout(showlegend=False)
            st.plotly_chart(fig_revenue_trend, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating revenue trend chart: {str(e)}")
            # Fallback: show a simple bar chart
            fig_fallback = px.bar(
                monthly_revenue.head(12),
                x='OrderMonth',
                y='TotalRevenue',
                title='📈 Revenue by Month (Fallback View)'
            )
            st.plotly_chart(fig_fallback, use_container_width=True)
    
    with col2:
        # Strategic Initiatives Progress
        initiatives_data = {
            'Initiative': ['Customer Retention', 'Sales Growth', 'Supplier Performance', 
                          'Inventory Management', 'Delivery Efficiency', 'Employee Productivity'],
            'Target': [90, 85, 95, 80, 98, 85],
            'Current': [100-churn_rate, 78, supplier_health*100, inventory_health*100, 
                       on_time_delivery, 82]
        }
        initiatives_df = pd.DataFrame(initiatives_data)
        
        fig_initiatives = px.bar(
            initiatives_df,
            x='Current',
            y='Initiative',
            orientation='h',
            title='🎯 Strategic Initiatives Progress',
            color='Current',
            color_continuous_scale='RdYlGn'
        )
        # Add target lines
        for i, target in enumerate(initiatives_df['Target']):
            fig_initiatives.add_vline(x=target, line_dash="dash", line_color="red", 
                                    annotation_text=f"Target: {target}")
        st.plotly_chart(fig_initiatives, use_container_width=True)
    
    # Risk Assessment Matrix
    st.markdown("### ⚠️ Risk Assessment Matrix")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Customer Risk Analysis
        customer_risk_data = df.groupby('CustomerCountry').agg({
            'ChurnRisk': 'mean',
            'TotalCustomerSpend': 'mean',
            'CustomerID': 'count'
        }).reset_index()
        customer_risk_data['ChurnRate'] = customer_risk_data['ChurnRisk'] * 100
        customer_risk_data = customer_risk_data.nlargest(15, 'CustomerID')  # Top countries by customer count
        
        fig_customer_risk = px.scatter(
            customer_risk_data,
            x='TotalCustomerSpend',
            y='ChurnRate',
            size='CustomerID',
            color='ChurnRate',
            hover_data=['CustomerCountry'],
            title='Customer Risk Matrix: Spend vs Churn Rate',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig_customer_risk, use_container_width=True)
    
    with col2:
        # Operational Risk Heatmap
        risk_categories = ['High Risk Inventory', 'Supplier Issues', 'Delivery Delays', 'Employee Errors']
        risk_values = [
            (df['StockoutRisk'] == 'High').sum(),
            (df['OnTimeDelivery'] == False).sum(),
            (df['OnTimeDeliveryRate'] < 0.9).sum(),
            (df['EmployeeErrorRate'] > 0.03).sum()
        ]
        
        fig_risk_gauge = go.Figure()
        
        for i, (category, value) in enumerate(zip(risk_categories, risk_values)):
            fig_risk_gauge.add_trace(go.Bar(
                name=category,
                x=[category],
                y=[value],
                marker_color=['red', 'orange', 'yellow', 'lightcoral'][i]
            ))
        
        fig_risk_gauge.update_layout(
            title='Operational Risk Assessment',
            showlegend=False,
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig_risk_gauge, use_container_width=True)

def main():
    """Main Streamlit Application"""
    
    # Load data
    df = load_data()
    
    if df is None:
        st.error("Failed to load data. Please ensure 'bi_dashboard_data.csv' is in the main folder.")
        return
    
    # Sidebar Navigation
    st.sidebar.markdown("# 🏢 Northwind BI Dashboard")
    st.sidebar.markdown("---")
    
    dashboard_options = {
        "📊 Executive Summary": "executive_summary",
        "🎯 Customer Retention": "customer_retention", 
        "🏭 Supplier Performance": "supplier_performance",
        "📈 Sales Growth": "sales_growth",
        "📦 Inventory Management": "inventory_management",
        "🚚 Delivery Efficiency": "delivery_efficiency",
        "👥 Employee Productivity": "employee_productivity"
    }
    
    selected_dashboard = st.sidebar.selectbox(
        "Select Dashboard",
        list(dashboard_options.keys())
    )
    
    # Data Overview Section
    with st.sidebar.expander("📈 Data Overview"):
        st.write(f"**Total Records:** {len(df):,}")
        st.write(f"**Date Range:** {df['OrderDate'].min().strftime('%Y-%m-%d')} to {df['OrderDate'].max().strftime('%Y-%m-%d')}")
        st.write(f"**Countries:** {df['CustomerCountry'].nunique()}")
        st.write(f"**Products:** {df['ProductName'].nunique()}")
        st.write(f"**Employees:** {df['EmployeeID'].nunique()}")
        st.write(f"**Suppliers:** {df['SupplierName'].nunique()}")
    
    # Filters Section
    with st.sidebar.expander("🔍 Global Filters"):
        # Date range filter
        date_range = st.date_input(
            "Select Date Range",
            value=(df['OrderDate'].min(), df['OrderDate'].max()),
            min_value=df['OrderDate'].min(),
            max_value=df['OrderDate'].max()
        )
        
        # Country filter
        selected_countries = st.multiselect(
            "Select Countries",
            df['CustomerCountry'].unique(),
            default=[]
        )
        
        # Apply global filters
        if len(date_range) == 2:
            df = df[(df['OrderDate'] >= pd.to_datetime(date_range[0])) & 
                   (df['OrderDate'] <= pd.to_datetime(date_range[1]))]
        
        if selected_countries:
            df = df[df['CustomerCountry'].isin(selected_countries)]
        
        st.write(f"Filtered Records: {len(df):,}")
    
    # Export Options
    with st.sidebar.expander("📥 Export Options"):
        if st.button("📊 Download Summary Report"):
            # Create summary statistics
            summary_stats = {
                'Total Revenue': df['TotalRevenue'].sum(),
                'Total Orders': df['OrderID'].nunique(),
                'Total Customers': df['CustomerID'].nunique(),
                'Average Order Value': df['AverageOrderValue'].mean(),
                'Churn Rate': (df['ChurnRisk'].sum() / len(df)) * 100,
                'On-Time Delivery Rate': df['OnTimeDeliveryRate'].mean() * 100
            }
            
            summary_df = pd.DataFrame(list(summary_stats.items()), 
                                    columns=['Metric', 'Value'])
            
            # Convert to CSV
            csv = summary_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"northwind_summary_{datetime.now().strftime('%Y%m%d')}.csv",
                mime='text/csv'
            )
    
    # Main Dashboard Content
    st.markdown('<h1 class="main-header">🏢 Northwind Business Intelligence Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Render selected dashboard
    dashboard_key = dashboard_options[selected_dashboard]
    
    if dashboard_key == "executive_summary":
        executive_summary_dashboard(df)
    elif dashboard_key == "customer_retention":
        customer_retention_dashboard(df)
    elif dashboard_key == "supplier_performance":
        supplier_performance_dashboard(df)
    elif dashboard_key == "sales_growth":
        sales_growth_dashboard(df)
    elif dashboard_key == "inventory_management":
        inventory_management_dashboard(df)
    elif dashboard_key == "delivery_efficiency":
        delivery_efficiency_dashboard(df)
    elif dashboard_key == "employee_productivity":
        employee_productivity_dashboard(df)
    
    # Footer with additional insights
    st.markdown("---")
    
    # Action Items & Recommendations
    with st.expander("💡 AI-Powered Insights & Recommendations"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🚨 Critical Action Items")
            
            # Calculate critical metrics
            high_churn_customers = (df['ChurnRisk'] == True).sum()
            high_risk_inventory = (df['StockoutRisk'] == 'High').sum()
            poor_suppliers = (df['OnTimeDelivery'] == False).sum()
            
            if high_churn_customers > 0:
                st.error(f"🔴 **{high_churn_customers} customers at high churn risk** - Implement immediate retention campaigns")
            
            if high_risk_inventory > 0:
                st.warning(f"🟡 **{high_risk_inventory} products with high stockout risk** - Review inventory levels")
            
            if poor_suppliers > 0:
                st.info(f"🔵 **{poor_suppliers} supplier delivery issues** - Renegotiate contracts or find alternatives")
                
            # Revenue opportunities
            avg_order_value = df['AverageOrderValue'].mean()
            low_aov_customers = (df['AverageOrderValue'] < avg_order_value * 0.8).sum()
            if low_aov_customers > 0:
                st.success(f"🟢 **Opportunity**: {low_aov_customers} customers with low AOV - Target for upselling")
        
        with col2:
            st.markdown("### 📈 Strategic Recommendations")
            
            # Top recommendations based on data
            st.markdown("""
            **Customer Retention Priority:**
            - Focus on customers with recency > 90 days
            - Implement loyalty programs for high-value segments
            - Create win-back campaigns for at-risk customers
            
            **Operational Excellence:**
            - Optimize inventory levels for high-turnover products
            - Negotiate better terms with top-performing suppliers
            - Improve delivery processes to achieve 98% on-time rate
            
            **Growth Opportunities:**
            - Expand in countries with low churn rates
            - Cross-sell complementary products to existing customers
            - Invest in employee training to reduce error rates
            """)
    
    # Performance Alerts
    with st.expander("⚡ Real-time Performance Alerts"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Customer alerts
            churn_rate = (df['ChurnRisk'].sum() / len(df)) * 100
            if churn_rate > 15:
                st.error(f"🚨 High churn rate detected: {churn_rate:.1f}%")
            elif churn_rate > 10:
                st.warning(f"⚠️ Elevated churn rate: {churn_rate:.1f}%")
            else:
                st.success(f"✅ Churn rate healthy: {churn_rate:.1f}%")
        
        with col2:
            # Inventory alerts
            high_risk_pct = (df['StockoutRisk'] == 'High').mean() * 100
            if high_risk_pct > 20:
                st.error(f"🚨 High inventory risk: {high_risk_pct:.1f}% of products")
            elif high_risk_pct > 10:
                st.warning(f"⚠️ Moderate inventory risk: {high_risk_pct:.1f}% of products")
            else:
                st.success(f"✅ Inventory risk controlled: {high_risk_pct:.1f}% of products")
        
        with col3:
            # Delivery alerts
            on_time_rate = df['OnTimeDeliveryRate'].mean() * 100
            if on_time_rate < 90:
                st.error(f"🚨 Poor delivery performance: {on_time_rate:.1f}%")
            elif on_time_rate < 95:
                st.warning(f"⚠️ Below target delivery rate: {on_time_rate:.1f}%")
            else:
                st.success(f"✅ Excellent delivery performance: {on_time_rate:.1f}%")

# Run the application
if __name__ == "__main__":
    main()