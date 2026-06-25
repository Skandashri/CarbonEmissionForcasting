from multiprocessing import reduction

from flask import Flask, render_template, request, send_file
import joblib
import pandas as pd
import os
from datetime import datetime
from reportlab.pdfgen import canvas
from database import get_connection
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
import numpy as np
import shap



app = Flask(__name__)

# Load model
model = joblib.load('model/model.pkl')
explainer = shap.Explainer(model)

# Store latest values (for report)
latest_prediction = 0
latest_electricity = 0
latest_fuel = 0
latest_transport = 0
latest_employees = 0
latest_rating = ""
latest_score = 0
latest_risk = ""
latest_grade = ""
latest_trees_needed = 0
latest_target = 0
latest_reduction = 0
latest_recommendations = []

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
    global latest_rating
    global latest_score
    global latest_risk
    global latest_grade
    global latest_trees_needed
    global latest_target
    global latest_reduction 
    global latest_recommendations

    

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
    
    # Generate SHAP explanation
    shap_values = explainer(data)

    plt.figure()

    shap.plots.bar(
        shap_values[0],
        show=False
    )

    os.makedirs("static", exist_ok=True)

    plt.savefig(
        "static/shap_explanation.png",
        bbox_inches="tight"
    )

    plt.close()

    # Find most important feature
    importance = abs(shap_values.values[0])

    feature_names = data.columns

    top_feature = feature_names[
        importance.argmax()
    ]

    latest_prediction = prediction

   # =========================
# ADVANCED CARBON REDUCTION SIMULATOR
# =========================

    reduced_electricity = electricity * 0.8
    reduced_fuel = fuel * 0.9

    simulation_data = pd.DataFrame({
        'electricity': [reduced_electricity],
        'fuel': [reduced_fuel],
        'transport_distance': [transport],
        'employees': [employees]
    })
    simulated_prediction = float(
        model.predict(simulation_data)[0]
    )

    emission_saved = round(
        prediction - simulated_prediction,
        2
    )

    if emission_saved > 100:
        impact = "Excellent Reduction Potential 🌱"

    elif emission_saved > 50:
        impact = "Good Reduction Potential ✅"

    else:
        impact = "Limited Reduction Potential ⚠"
    impact = impact,

    electricity_saved = round(
        electricity - reduced_electricity,
        2
    )

    fuel_saved = round(
        fuel - reduced_fuel,
        2
    )


    conn = get_connection()
    cursor = conn.cursor()

    # Save prediction
    cursor.execute("""
        INSERT INTO emission_records
        (electricity, fuel, transport_distance, employees, predicted_emission)
        VALUES (%s, %s, %s, %s, %s)
    """, (electricity, fuel, transport, employees, prediction))

    conn.commit()

    # =========================
    # EMISSION TREND GRAPH
    # =========================
    cursor.execute("""
        SELECT predicted_emission
        FROM emission_records
        ORDER BY id DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()

        # =========================
    # NEXT MONTH FORECAST
    # =========================

    forecast_value = prediction

    if len(rows) >= 2:

        emissions_history = [row[0] for row in rows]

        X = np.array(
            range(len(emissions_history))
        ).reshape(-1,1)

        y = np.array(emissions_history)

        lr = LinearRegression()

        lr.fit(X,y)

        next_month = np.array(
            [[len(emissions_history)]]
        )

        forecast_value = round(
            float(lr.predict(next_month)[0]),
            2
        )

    emissions = [row[0] for row in rows]
    emissions.reverse()

    labels = [f"P{i+1}" for i in range(len(emissions))]

    plt.figure(figsize=(6,4))
    plt.plot(labels, emissions, marker='o')
    plt.title("Carbon Emission Trend")
    plt.xlabel("Predictions")
    plt.ylabel("CO₂ Emission (tons)")
    plt.grid(True)

    os.makedirs("static", exist_ok=True)
    plt.savefig("static/chart.png")
    plt.close()

    # =========================
    # FUEL CONTRIBUTION
    # =========================
    plt.figure(figsize=(5,5))

    plt.pie(
        [fuel, electricity + transport],
        labels=["Fuel", "Others"],
        autopct='%1.1f%%'
    )

    plt.title("Fuel Contribution")

    plt.savefig("static/fuel_chart.png")
    plt.close()

    # =========================
    # ELECTRICITY CONTRIBUTION
    # =========================
    plt.figure(figsize=(5,5))

    plt.pie(
        [electricity, fuel + transport],
        labels=["Electricity", "Others"],
        autopct='%1.1f%%'
    )

    plt.title("Electricity Contribution")

    plt.savefig("static/electricity_chart.png")
    plt.close()



    cursor.close()
    conn.close()

    # =========================
# AI RECOMMENDATIONS
# =========================

    recommendations = []

    if electricity > 1500:
        recommendations.append(
            "High electricity usage detected. Consider solar panels and LED lighting."
        )

    if fuel > 500:
        recommendations.append(
            "Fuel consumption is high. Optimize vehicle routes and reduce idle engine time."
        )
    latest_recommendations = recommendations

    if transport > 700: 
        recommendations.append(
            "Transportation emissions are high. Encourage EVs and route optimization."
        )

    if employees > 100:
        recommendations.append(
         "Large workforce detected. Consider hybrid work policies."
        )

    if prediction > 350:
        recommendations.append(
            "Critical emission level detected. Immediate sustainability measures recommended."
        )

    if len(recommendations) == 0:
        recommendations.append(
            "Excellent sustainability performance. Maintain current practices."
        )


    # =========================
    # RISK LEVEL
    # =========================

    if prediction < 200:
        risk = "🟢 LOW"

    elif prediction < 350:
        risk = "🟡 MEDIUM"

    else:
        risk = "🔴 HIGH"

    # =========================
    # SUSTAINABILITY SCORE
    # =========================

    score = 100

    if electricity > 1500:
        score -= 20

    if fuel > 500:
        score -= 20

    if transport > 700:
        score -= 20

    if prediction > 350:
        score -= 40

    score = max(score, 0)

    # =========================
    # GREEN RATING
    # =========================

    if score >= 80:
        rating = "🌟 Excellent"

    elif score >= 60:
        rating = "✅ Good"

    elif score >= 40:
        rating = "⚠ Average"

    else:
        rating = "🚨 Poor"

    # =========================
    # CARBON REDUCTION TARGET
    # =========================

    target = round(prediction * 0.8, 2)
    reduction = round(prediction - target, 2)
        # =========================
    # CARBON FOOTPRINT GRADE
    # =========================

    if prediction < 150:
        grade = "A+"

    elif prediction < 250:
        grade = "A"

    elif prediction < 350:
        grade = "B"

    elif prediction < 450:
        grade = "C"

    else:
        grade = "D"

    # =========================
    # TREES REQUIRED CALCULATOR
    # =========================

    trees_needed = int(prediction * 45.45)
    # Save latest analytics for PDF

    latest_rating = rating
    latest_score = score
    latest_risk = risk
    latest_grade = grade
    latest_trees_needed = trees_needed
    latest_target = target
    latest_reduction = reduction    

    return render_template(
        'result.html',
        prediction=round(prediction, 2),
        electricity_saved=electricity_saved,
        fuel_saved=fuel_saved,
        top_feature=top_feature,
        simulated_prediction=round(simulated_prediction, 2),
        emission_saved=emission_saved,
        recommendations=recommendations,
        forecast_value=forecast_value,
        risk=risk,
        score=score,
        rating=rating,
        target=target,
        reduction=reduction,
        grade=grade,
        trees_needed=trees_needed
    )

# ---------------- REPORT ----------------
@app.route('/report')
def report():
    global latest_rating
    global latest_score
    global latest_risk
    global latest_grade
    global latest_trees_needed
    global latest_target
    global latest_reduction 
    global latest_recommendations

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
    # Analytics Section

    c.drawString(
        100,
        620,
        f"Risk Level: {latest_risk}"
    )

    c.drawString(
        100,
        600,
        f"Sustainability Score: {latest_score}/100"
    )

    c.drawString(
        100,
        580,
        f"Trees Required: {latest_trees_needed}"
    )

    c.drawString(
        100,
        560,
        f"Target Emission: {latest_target}"
    )

    c.drawString(
        100,
        540,
        f"Required Reduction: {latest_reduction}"
    )
    c.drawString(
        100,
        520,
        f"Green Rating: {latest_rating}"
    )

    c.drawString(
        100,
        500,
        f"Carbon Grade: {latest_grade}"
    )
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, 470, "Recommendations")

    c.setFont("Helvetica", 12)

    y = 445

    for rec in latest_recommendations:
        c.drawString(120, y, f"• {rec}")
        y -= 20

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
        history_y = y - 25
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, history_y, "Recent Emission History")
        history_y -= 30
        c.setFont("Helvetica", 12)

        

        if history:
            for i, row in enumerate(history):
                c.drawString(
                    120,
                    history_y,
                    f"{i+1}. {round(row[0], 2)} tons CO2"
                )
                history_y -= 25
               
        else:
            c.drawString(120, y, "No previous records found.")

        cursor.close()
        conn.close()

    except Exception as e:
        c.drawString(100, 560, f"Error loading history: {str(e)}")
    
    chart_path = "static/chart.png"

    if os.path.exists(chart_path):
        c.showPage()

        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, 780, "Emission Trend Analysis")

        c.drawImage(
            chart_path,
            40,
            350,
            width=520,
            height=320
        )

    fuel_chart = "static/fuel_chart.png"

    if os.path.exists(fuel_chart):
        c.showPage()

        c.drawImage(
            fuel_chart,
            50,
            450,
            width=250,
            height=250
        )
    
    electricity_chart = "static/electricity_chart.png"

    if os.path.exists(electricity_chart):
        c.drawImage(
            electricity_chart,
            300,
            450,
            width=250,
            height=250
        )
    c.save()

    return send_file(pdf_file, as_attachment=True)


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)

#----------------- HISTORY ---------------
@app.route('/history')
def history():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM emission_records
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'history.html',
        records=records
    )