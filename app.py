from flask import Flask, render_template, request
import joblib
import pandas as pd

app = Flask(__name__)

# Load model
model = joblib.load('model/model.pkl')

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/forecast', methods=['POST'])
def forecast():

    electricity = float(request.form['electricity'])
    fuel = float(request.form['fuel'])
    transport = float(request.form['transport'])
    employees = int(request.form['employees'])

    data = pd.DataFrame({
        'electricity': [electricity],
        'fuel': [fuel],
        'transport_distance': [transport],
        'employees': [employees]
    })

    prediction = model.predict(data)[0]

    return render_template(
        'result.html',
        prediction=round(prediction, 2)
    )

@app.route('/report')
def report():
    return "Report Download Feature Coming Soon"

if __name__ == "__main__":
    app.run(debug=True)