# Northwind Business Intelligence Dashboard

**Created by: Gio Anthony Callos**

A comprehensive Streamlit-based Business Intelligence dashboard for analyzing Northwind Traders data, providing actionable insights across customer retention, supplier performance, sales growth, inventory management, delivery efficiency, and employee productivity.

## 📊 Features

### Executive Summary Dashboard
- Key Performance Indicators (KPIs)
- Business Health Score
- Revenue Trend Analysis
- Strategic Initiatives Progress
- Risk Assessment Matrix

### Customer Retention & Churn Analysis
- RFM (Recency, Frequency, Monetary) customer segmentation
- Customer churn risk analysis
- Customer value distribution
- Churn rate by country analysis

### Supplier Performance Analysis
- Supplier scorecard with performance metrics
- On-time delivery analysis
- Lead time analysis by region
- Defect rate monitoring

### Sales Growth & Performance
- Monthly revenue trends
- Sales by country analysis
- Product performance metrics
- Employee performance correlation

### Inventory Management
- Stockout risk assessment
- Inventory turnover analysis
- Holding cost optimization
- Product inventory analysis

### Delivery Efficiency
- Shipper performance comparison
- Lead time distribution
- Shipping cost vs performance analysis
- Monthly delivery trends

### Employee Productivity
- Employee performance metrics
- Performance vs error rate analysis
- Job title performance comparison
- Employee rating system

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or navigate to the project directory:**
   ```bash
   cd DiaTrack_DFU_Detection_Models/DS_Class/yong
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   # Activate the virtual environment
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

## 📁 Data Requirements

The application expects a CSV file named `bi_dashboard_data.csv` in the same directory as the application. The CSV should contain the following key columns:

### Required Columns:
- `OrderDate` - Date of order
- `CustomerID` - Unique customer identifier
- `CustomerName` - Customer name
- `CustomerCountry` - Customer country
- `ProductName` - Product name
- `Quantity` - Order quantity
- `ProductPrice` - Unit price
- `TotalRevenue` - Total revenue
- `EmployeeID` - Employee identifier
- `EmployeeName` - Employee name
- `SupplierName` - Supplier name
- `ShipperName` - Shipper name

### Optional Columns:
- `ChurnRisk` - Customer churn risk (boolean)
- `StockoutRisk` - Inventory stockout risk level
- `OnTimeDelivery` - Delivery performance
- `LeadTimeDays` - Delivery lead time
- `EmployeeErrorRate` - Employee error rate

## 🎯 Usage

1. **Prepare your data:**
   - Ensure `bi_dashboard_data.csv` is in the application directory
   - Verify all required columns are present

2. **Run the application:**
   ```bash
   streamlit run app.py
   ```

3. **Access the dashboard:**
   - Open your web browser
   - Navigate to the URL displayed in the terminal (typically http://localhost:8501)

4. **Navigate the dashboard:**
   - Use the sidebar to select different dashboard views
   - Apply global filters for date range and countries
   - Export summary reports as needed

## 📈 Dashboard Navigation

### Sidebar Features:
- **Dashboard Selection:** Choose from 7 different analytical views
- **Data Overview:** Quick statistics about your dataset
- **Global Filters:** Apply date range and country filters
- **Export Options:** Download summary reports

### Interactive Features:
- **Dynamic Filtering:** Filter data by various criteria
- **Interactive Charts:** Hover for detailed information
- **Performance Alerts:** Real-time alerts for key metrics
- **AI-Powered Insights:** Automated recommendations based on data

## 🔧 Configuration

### Customizing the Dashboard:
- Modify `app.py` to add new metrics or visualizations
- Update CSS styles in the `st.markdown()` section
- Add new dashboard functions following the existing pattern

### Data Processing:
- The application includes robust error handling for missing data
- Automatic data type conversion and validation
- Fallback mechanisms for visualization errors

## 📊 Key Metrics Tracked

### Customer Metrics:
- Total customers
- Churn rate
- Customer lifetime value
- RFM segmentation scores

### Operational Metrics:
- On-time delivery rate
- Inventory turnover
- Supplier performance scores
- Employee productivity rates

### Financial Metrics:
- Total revenue
- Average order value
- Revenue growth trends
- Holding costs

## 🚨 Performance Alerts

The dashboard includes intelligent alerting for:
- High churn rates (>15%)
- Inventory risk levels
- Delivery performance issues
- Supplier performance problems

## 📝 Dependencies

- **streamlit:** Web application framework
- **pandas:** Data manipulation and analysis
- **numpy:** Numerical computing
- **plotly:** Interactive visualizations
- **seaborn:** Statistical visualization
- **matplotlib:** Plotting library

## 🐛 Troubleshooting

### Common Issues:

1. **Data Loading Errors:**
   - Ensure `bi_dashboard_data.csv` exists in the correct location
   - Check column names match expected format
   - Verify date columns are in proper format

2. **Visualization Errors:**
   - Check for missing or invalid data in numeric columns
   - Ensure categorical data has sufficient unique values

3. **Performance Issues:**
   - Large datasets may require filtering
   - Consider data preprocessing for better performance

### Error Handling:
The application includes comprehensive error handling for:
- Missing files
- Invalid data types
- Visualization failures
- Calculation errors

## 🤝 Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is created for educational and demonstration purposes.

## 📞 Support

For questions or issues, please check the error messages in the application or review the data format requirements.

---

**Created by: Gio Anthony Callos**
*Business Intelligence Dashboard for Northwind Traders*</content>
<parameter name="filePath">d:\User\Downloads\DiaTrack\DFU_Healing_ML\DiaTrack_DFU_Detection_Models\DS_Class\yong\README.md
