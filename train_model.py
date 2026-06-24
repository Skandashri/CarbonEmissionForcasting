import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import joblib

# Load dataset
data = pd.read_csv('dataset/emissions.csv')

# Features
X = data[['electricity', 'fuel', 'transport_distance', 'employees']]

# Target
y = data['emission']

# Train model
model = RandomForestRegressor()
model.fit(X, y)

# Save model
joblib.dump(model, 'model/model.pkl')

print("Model trained and saved successfully!")