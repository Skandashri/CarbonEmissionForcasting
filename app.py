from flask import Flask, render_template, request, send_file
import joblib
import pandas as pd
import os
from datetime import datetime
from reportlab.pdfgen import canvas
from database import get_connection
import matplotlib.pyplot as plt


app = Flask(__name__)

# Load model
model = joblib.load('model/model.pkl')

# Store latest values (for report)
latest_prediction = 0
latest_electricity = 0
latest_fuel = 0
latest_transport = 0
latest_employees = 0


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('index.html')


# ---------------- LOGIN ----------------
@app.route('/login')
def login():
    return render_template('login.html')


# ---------------- REGISTER ----------------
@app.route('/register')
def register():
    return render_template('register.html')


# ---------------- PREDICTION ----------------
@app.route('/forecast', methods=['POST'])
def forecast():

    global latest_prediction
    global latest_electricity
    global latest_fuel
    global latest_transport
    global latest_employees

    electricity = float(request.form['electricity'])
    fuel = float(request.form['fuel'])
    transport = float(request.form['transport'])
    employees = int(request.form['employees'])

    latest_electricity = electricity
    latest_fuel = fuel
    latest_transport = transport
    latest_employees = employees

    data = pd.DataFrame({
        'electricity': [electricity],
        'fuel': [fuel],
        'transport_distance': [transport],
        'employees': [employees]
    })

    prediction = float(model.predict(data)[0])
    latest_prediction = prediction

    conn = get_connection()
    cursor = conn.cursor()

    # Save prediction
    cursor.execute("""
        INSERT INTO emission_records
        (electricity, fuel, transport_distance, employees, predicted_emission)
        VALUES (%s, %s, %s, %s, %s)
    """, (electricity, fuel, transport, employees, prediction))

    conn.commit()

    # Generate graph using latest data
    cursor.execute("""
        SELECT predicted_emission
        FROM emission_records
        ORDER BY id DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()

    emissions = [row[0] for row in rows]
    emissions.reverse()

    print("CURRENT PREDICTION:", prediction)
    print("GRAPH VALUES:", emissions)

    labels = [f"P{i+1}" for i in range(len(emissions))]

    plt.figure(figsize=(6,4))
    plt.plot(labels, emissions, marker='o')
    plt.title("Carbon Emission Trend (Last 10 Predictions)")
    plt.xlabel("Predictions")
    plt.ylabel("CO₂ Emission (tons)")
    plt.grid(True)

    os.makedirs("static", exist_ok=True)
    plt.savefig("static/chart.png")
    plt.close()

    cursor.close()
    conn.close()

    return render_template(
        'result.html',
        prediction=round(prediction, 2)
    )


# ---------------- REPORT ----------------
@app.route('/report')
def report():

    os.makedirs("reports", exist_ok=True)
    pdf_file = "reports/emission_report.pdf"

    c = canvas.Canvas(pdf_file)
    c.setTitle("Carbon Emission Forecast Report")

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 800, "Carbon Emission Forecast Report")

    # Current Prediction Details
    c.setFont("Helvetica", 12)

    c.drawString(100, 760, f"Electricity Usage: {latest_electricity}")
    c.drawString(100, 740, f"Fuel Consumption: {latest_fuel}")
    c.drawString(100, 720, f"Transport Distance: {latest_transport}")
    c.drawString(100, 700, f"Number of Employees: {latest_employees}")
    c.drawString(
        100,
        680,
        f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    c.setFont("Helvetica-Bold", 12)
    c.drawString(
        100,
        650,
        f"Predicted Emission: {round(latest_prediction, 2)} tons CO2"
    )

    # ---------------- EMISSION HISTORY ----------------
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT predicted_emission
            FROM emission_records
            ORDER BY created_at DESC
            LIMIT 5
        """)

        history = cursor.fetchall()

        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, 600, "Recent Emission History")

        c.setFont("Helvetica", 12)

        y = 570

        if history:
            for i, row in enumerate(history):
                c.drawString(
                    120,
                    y,
                    f"{i+1}. {round(row[0], 2)} tons CO2"
                )
                y -= 20
        else:
            c.drawString(120, y, "No previous records found.")

        cursor.close()
        conn.close()

    except Exception as e:
        c.drawString(100, 560, f"Error loading history: {str(e)}")

    c.save()

    return send_file(pdf_file, as_attachment=True)


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)