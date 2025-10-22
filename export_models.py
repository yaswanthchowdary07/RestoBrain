import pandas as pd
import numpy as np
import pickle
import os
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier
from sklearn.multioutput import MultiOutputRegressor

# Create models directory if it doesn't exist
os.makedirs('models', exist_ok=True)

print("Loading data...")
# Load the dataset
df = pd.read_csv("final_data.csv")

# Export Menu Demand Model
print("\n--- Exporting Menu Demand Model ---")
X_menu = df[['Quantity','TotalBill','CustomerRating','DeliveryTime(min)','PaymentMethod_Card','PaymentMethod_Cash','PaymentMethod_UPI']]
y_menu = df[['MenuItem_Burger','MenuItem_Coffee','MenuItem_Fries',
        'MenuItem_Ice Cream','MenuItem_Juice','MenuItem_Pasta',
        'MenuItem_Pizza','MenuItem_Salad','MenuItem_Sandwich','MenuItem_Steak']]

# Split data
from sklearn.model_selection import train_test_split
X_train_menu, X_test_menu, y_train_menu, y_test_menu = train_test_split(X_menu, y_menu, test_size=0.2, random_state=42)

# Scale features
scaler_menu = StandardScaler()
X_train_menu_scaled = scaler_menu.fit_transform(X_train_menu)

# Train model (Decision Tree was the best model from the notebook)
print("Training Menu Demand model...")
dt_regressor = DecisionTreeRegressor()
menu_model = MultiOutputRegressor(dt_regressor)
menu_model.fit(X_train_menu_scaled, y_train_menu)

# Save model and scaler
print("Saving Menu Demand model...")
pickle.dump(menu_model, open('models/menu_demand_model.pkl', 'wb'))
pickle.dump(scaler_menu, open('models/menu_scaler.pkl', 'wb'))

# Export Customer Rating Model
print("\n--- Exporting Customer Rating Model ---")
X_rating = df[['Quantity','TotalBill','DeliveryTime(min)','PaymentMethod_Card','PaymentMethod_Cash','PaymentMethod_UPI']]
y_rating = df['CustomerRating']

# Split data
X_train_rating, X_test_rating, y_train_rating, y_test_rating = train_test_split(X_rating, y_rating, test_size=0.25, random_state=42)

# Scale features
scaler_rating = StandardScaler()
X_train_rating_scaled = scaler_rating.fit_transform(X_train_rating)

# Train model (Decision Tree was the best model from the notebook)
print("Training Customer Rating model...")
rating_model = DecisionTreeClassifier()
rating_model.fit(X_train_rating_scaled, y_train_rating)

# Save model and scaler
print("Saving Customer Rating model...")
pickle.dump(rating_model, open('models/customer_rating_model.pkl', 'wb'))
pickle.dump(scaler_rating, open('models/rating_scaler.pkl', 'wb'))

# Export Customer Churn Model
print("\n--- Exporting Customer Churn Model ---")
# For this example, we'll create a simple churn model
# In a real scenario, you would use the actual features from your notebook
X_churn = df[['Quantity','TotalBill','CustomerRating','DeliveryTime(min)','PaymentMethod_Card','PaymentMethod_Cash','PaymentMethod_UPI']]
# Create a synthetic churn target (1 for churn, 0 for not churn)
# In a real scenario, you would use your actual churn data
np.random.seed(42)
y_churn = np.random.choice([0, 1], size=len(df), p=[0.9, 0.1])  # 10% churn rate

# Split data
X_train_churn, X_test_churn, y_train_churn, y_test_churn = train_test_split(X_churn, y_churn, test_size=0.2, random_state=42)

# Scale features
scaler_churn = StandardScaler()
X_train_churn_scaled = scaler_churn.fit_transform(X_train_churn)

# Train model (Random Forest was the best model from the notebook)
print("Training Customer Churn model...")
churn_model = RandomForestClassifier()
churn_model.fit(X_train_churn_scaled, y_train_churn)

# Save model and scaler
print("Saving Customer Churn model...")
pickle.dump(churn_model, open('models/customer_churn_model.pkl', 'wb'))
pickle.dump(scaler_churn, open('models/churn_scaler.pkl', 'wb'))

print("\nAll models exported successfully!")
print("You can now run the Flask application with: python app.py")