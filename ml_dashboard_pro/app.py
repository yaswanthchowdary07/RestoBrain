import os
import pickle
import numpy as np
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'ml_dashboard_secret_key'

# Configuration
class Config:
    DEBUG = True
    MODELS_DIR = 'models'
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload size

app.config.from_object(Config)

# Load models
print("Loading models...")
models_dir = '../models'  # Use existing models from parent directory

# Check if models directory exists, if not, suggest running export_models.py
if not os.path.exists(models_dir):
    print(f"Models directory not found at {models_dir}. Using fallback path...")
    models_dir = 'models'
    if not os.path.exists(models_dir):
        print(f"Models directory not found at {models_dir} either. Please run 'python export_models.py' first.")
        models_loaded = False
    else:
        models_loaded = True
else:
    models_loaded = True

if models_loaded:
    try:
        # Menu Demand Model
        menu_model = pickle.load(open(os.path.join(models_dir, 'menu_demand_model.pkl'), 'rb'))
        menu_scaler = pickle.load(open(os.path.join(models_dir, 'menu_scaler.pkl'), 'rb'))
        
        # Customer Rating Model
        rating_model = pickle.load(open(os.path.join(models_dir, 'customer_rating_model.pkl'), 'rb'))
        rating_scaler = pickle.load(open(os.path.join(models_dir, 'rating_scaler.pkl'), 'rb'))
        
        # Customer Churn Model
        churn_model = pickle.load(open(os.path.join(models_dir, 'customer_churn_model.pkl'), 'rb'))
        churn_scaler = pickle.load(open(os.path.join(models_dir, 'churn_scaler.pkl'), 'rb'))
        
        print("All models loaded successfully!")
    except Exception as e:
        print(f"Error loading models: {e}")
        models_loaded = False

# Menu items for the menu demand model
menu_items = ['Burger', 'Coffee', 'Fries', 'Ice Cream', 'Juice', 
              'Pasta', 'Pizza', 'Salad', 'Sandwich', 'Steak']

# Sample analytics data
analytics_data = {
    'daily_predictions': [15, 21, 18, 24, 29, 32, 28],
    'model_accuracy': {
        'menu_demand': 0.92,
        'customer_rating': 0.85,
        'customer_churn': 0.88
    },
    'user_count': 156,
    'prediction_count': 1243
}

# Routes
@app.route('/')
def home():
    return render_template('index.html', 
                          models_loaded=models_loaded,
                          analytics=analytics_data,
                          current_year=datetime.now().year)

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html',
                          analytics=analytics_data,
                          current_year=datetime.now().year)

@app.route('/menu_demand')
def menu_demand_page():
    return render_template('menu_demand.html', current_year=datetime.now().year)

@app.route('/customer_rating')
def customer_rating_page():
    return render_template('customer_rating.html', current_year=datetime.now().year)

@app.route('/customer_churn')
def customer_churn_page():
    return render_template('customer_churn.html', current_year=datetime.now().year)

@app.route('/about')
def about_page():
    return render_template('about.html', current_year=datetime.now().year)

@app.route('/predict_menu_demand', methods=['POST'])
def predict_menu_demand():
    if not models_loaded:
        return jsonify({'error': 'Models not loaded. Please run export_models.py first.'})
    
    try:
        # Get form data
        quantity = float(request.form.get('quantity'))
        total_bill = float(request.form.get('total_bill'))
        customer_rating = float(request.form.get('customer_rating'))
        delivery_time = float(request.form.get('delivery_time'))
        payment_method = request.form.get('payment_method')
        
        # One-hot encode payment method
        payment_card = 1 if payment_method == 'Card' else 0
        payment_cash = 1 if payment_method == 'Cash' else 0
        payment_upi = 1 if payment_method == 'UPI' else 0
        
        # Create input array
        input_data = np.array([[quantity, total_bill, customer_rating, delivery_time, 
                               payment_card, payment_cash, payment_upi]])
        
        # Scale input
        input_scaled = menu_scaler.transform(input_data)
        
        # Make prediction
        prediction = menu_model.predict(input_scaled)[0]
        
        # Format results
        results = {menu_items[i]: round(float(prediction[i]), 2) for i in range(len(menu_items))}
        
        # Filter out items with very low probability
        filtered_results = {item: value for item, value in results.items() if value > 0.1}
        
        # Log the prediction (in a real app, this would go to a database)
        print(f"Menu demand prediction made: {filtered_results}")
        
        return jsonify({
            'prediction': filtered_results,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/predict_customer_rating', methods=['POST'])
def predict_customer_rating():
    if not models_loaded:
        return jsonify({'error': 'Models not loaded. Please run export_models.py first.'})
    
    try:
        # Get form data
        quantity = float(request.form.get('quantity'))
        total_bill = float(request.form.get('total_bill'))
        delivery_time = float(request.form.get('delivery_time'))
        payment_method = request.form.get('payment_method')
        
        # One-hot encode payment method
        payment_card = 1 if payment_method == 'Card' else 0
        payment_cash = 1 if payment_method == 'Cash' else 0
        payment_upi = 1 if payment_method == 'UPI' else 0
        
        # Create input array
        input_data = np.array([[quantity, total_bill, delivery_time, 
                               payment_card, payment_cash, payment_upi]])
        
        # Scale input
        input_scaled = rating_scaler.transform(input_data)
        
        # Make prediction
        prediction = rating_model.predict(input_scaled)[0]
        
        # Log the prediction
        print(f"Customer rating prediction made: {prediction}")
        
        return jsonify({
            'prediction': int(prediction),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/predict_customer_churn', methods=['POST'])
def predict_customer_churn():
    if not models_loaded:
        return jsonify({'error': 'Models not loaded. Please run export_models.py first.'})
    
    try:
        # Get form data
        quantity = float(request.form.get('quantity'))
        total_bill = float(request.form.get('total_bill'))
        customer_rating = float(request.form.get('customer_rating'))
        delivery_time = float(request.form.get('delivery_time'))
        payment_method = request.form.get('payment_method')
        
        # One-hot encode payment method
        payment_card = 1 if payment_method == 'Card' else 0
        payment_cash = 1 if payment_method == 'Cash' else 0
        payment_upi = 1 if payment_method == 'UPI' else 0
        
        # Create input array
        input_data = np.array([[quantity, total_bill, customer_rating, delivery_time, 
                               payment_card, payment_cash, payment_upi]])
        
        # Scale input
        input_scaled = churn_scaler.transform(input_data)
        
        # Make prediction
        prediction = churn_model.predict(input_scaled)[0]
        probability = churn_model.predict_proba(input_scaled)[0][1]  # Probability of class 1 (churn)
        
        # Generate recommendations based on prediction
        if prediction == 1:
            if probability > 0.8:
                recommendation = "Critical risk! Immediate intervention required. Consider offering a significant discount or personalized outreach."
            else:
                recommendation = "Moderate risk of churning. Consider offering a personalized discount or reaching out to address any concerns."
        else:
            if probability > 0.4:
                recommendation = "Low risk, but monitor closely. Consider offering loyalty rewards to maintain satisfaction."
            else:
                recommendation = "Very low risk. Continue providing good service to maintain customer satisfaction."
        
        # Log the prediction
        print(f"Customer churn prediction made: {prediction} with probability {probability:.2f}")
        
        return jsonify({
            'prediction': int(prediction),
            'probability': round(float(probability), 2),
            'churn_status': 'Likely to Churn' if prediction == 1 else 'Not Likely to Churn',
            'recommendation': recommendation,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/analytics')
def get_analytics():
    """API endpoint for analytics data"""
    return jsonify(analytics_data)

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html', current_year=datetime.now().year), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html', current_year=datetime.now().year), 500

if __name__ == '__main__':
    app.run(debug=True, port=5050)  # Use a different port to avoid conflict with existing app