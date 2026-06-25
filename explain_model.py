import joblib
import pandas as pd
import shap

# Load model
model = joblib.load('model/model.pkl')

# Sample input
data = pd.DataFrame({
    'electricity': [1400],
    'fuel': [350],
    'transport_distance': [650],
    'employees': [55]
})

# SHAP
explainer = shap.TreeExplainer(model)

shap_values = explainer.shap_values(data)

print(shap_values)
shap.summary_plot(
    shap_values,
    data,
    show=False
)