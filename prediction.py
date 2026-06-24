import joblib
import pandas as pd

model = joblib.load('model/model.pkl')

electricity = float(input("Enter Electricity Usage: "))
fuel = float(input("Enter Fuel Consumption: "))
transport = float(input("Enter Transport Distance: "))
employees = int(input("Enter Number of Employees: "))

data = pd.DataFrame({
    'electricity': [electricity],
    'fuel': [fuel],
    'transport_distance': [transport],
    'employees': [employees]
})

prediction = model.predict(data)

print("\nPredicted Emission:")
print(f"{prediction[0]:.2f} tons CO₂")
