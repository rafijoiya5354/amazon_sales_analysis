import os
import pandas as pd
import joblib
import json
import plotly
import plotly.express as px
from flask import Flask, render_template, request

app = Flask(__name__)

SALES_MODEL_PATH = 'sales_model.pkl'
VALUE_MODEL_PATH = 'high_value_model.pkl'

# Load data for the Dashboard
def load_data():
    # Load the raw dataset
    df = pd.read_csv('amazon_sales_dataset.csv')

    date_cols = ['order_date', 'ship_date', 'delivery_date']
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors='coerce')
    df.dropna(inplace=True)

    df['delivery_days'] = (df['delivery_date'] - df['order_date']).dt.days
    df['order_month'] = df['order_date'].dt.month

    df['high_value_customer'] = (df['total_sales'] > df['total_sales'].median()).astype(int)

    return df


# Load Models
sales_model = joblib.load(SALES_MODEL_PATH)
high_model = joblib.load(VALUE_MODEL_PATH)

def preprocess_input(data_dict, df_reference):

    input_df = pd.DataFrame([data_dict])


    categorical_cols = ['category', 'city']
    for col in categorical_cols:

        labels, uniques = pd.factorize(df_reference[col])
        mapping = {val: i for i, val in enumerate(uniques)}
        input_df[col] = input_df[col].map(mapping).fillna(0)

    return input_df


# Route

@app.route('/')
def index():
    return render_template('layout.html')


@app.route('/dashboard')
def dashboard():
    df = load_data()

    # KPIs
    kpi_data = {
        "total_orders": "{:,}".format(len(df)),
        "total_revenue": "${:,.2f}".format(df['total_sales'].sum()),
        "avg_order": "${:,.2f}".format(df['total_sales'].mean()),
        "high_value_count": "{:,}".format(len(df[df['high_value_customer'] == 1]))
    }


    # 1. Area Chart for Trends
    trend = df.resample('M', on='order_date')['total_sales'].sum().reset_index()
    fig1 = px.area(trend, x='order_date', y='total_sales', title='Revenue Growth Trend',
                   template="plotly_white", color_discrete_sequence=['#febd69'])

    # 2. Donut Chart for Payments
    fig2 = px.pie(df, names='payment_method', values='total_sales', hole=0.5,
                  title='Revenue Source Distribution')

    # 3. Horizontal Bar for Cities
    city_df = df.groupby('city')['total_sales'].sum().sort_values(ascending=False).head(10).reset_index()
    fig3 = px.bar(city_df, x='total_sales', y='city', orientation='h',
                  title='Top 10 Performing Cities', color='total_sales',
                  color_continuous_scale='Viridis')

    # 4. Category Comparison
    cat_df = df.groupby('category')['total_sales'].sum().reset_index()
    fig4 = px.bar(cat_df, x='category', y='total_sales', title='Sales by Category',
                  color='category', template="plotly_white")

    chartsJSON = json.dumps({
        "trend": fig1,
        "payment": fig2,
        "city": fig3,
        "category": fig4
    }, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template('dashboard.html', kpis=kpi_data, chartsJSON=chartsJSON)


def preprocess_input(raw_data, df):
    # Convert the single prediction request into a DataFrame
    input_df = pd.DataFrame([raw_data])

    # Ensure all numerical columns are the correct type
    input_df['quantity'] = input_df['quantity'].astype(int)
    input_df['unit_price'] = input_df['unit_price'].astype(float)
    input_df['discount'] = input_df['discount'].astype(float)
    input_df['shipping_cost'] = input_df['shipping_cost'].astype(float)
    input_df['delivery_days'] = input_df['delivery_days'].astype(int)
    input_df['order_month'] = input_df['order_month'].astype(int)

    # Return the DataFrame for model.predict()
    return input_df


@app.route('/predict', methods=['GET', 'POST'])
def predict():
    df = load_data()
    categories = sorted(df['category'].unique())
    cities = sorted(df['city'].unique())

    prediction = None
    if request.method == 'POST':
        try:
            # Matches 'name' attributes in the HTML form below
            raw_data = {
                'quantity': float(request.form['quantity']),
                'unit_price': float(request.form['unit_price']),
                'discount': float(request.form['discount']),
                'shipping_cost': float(request.form['shipping_cost']),
                'delivery_days': int(request.form['delivery_days']),
                'order_month': int(request.form['order_month']),
                'category': request.form['category'],
                'city': request.form['city']
            }

            processed_df = preprocess_input(raw_data, df)

            # Perform Predictions using your saved models
            pred_sales = sales_model.predict(processed_df)[0]
            pred_class = high_model.predict(processed_df)[0]

            prediction = {
                "sales": "{:,.2f}".format(pred_sales),
                "type": "High Value Customer" if pred_class == 1 else "Normal Customer",
                "class_color": "success" if pred_class == 1 else "primary"
            }
        except Exception as e:
            print(f"Prediction Error: {e}")

    return render_template('prediction.html', categories=categories, cities=cities, prediction=prediction)
if __name__ == '__main__':
    app.run(debug=True)