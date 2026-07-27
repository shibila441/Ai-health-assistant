from flask import Flask, render_template, request,redirect,url_for,session,flash
import joblib
from db import users_collection,predictions_collection
from datetime import datetime
from werkzeug.security import generate_password_hash,check_password_hash
from bson import ObjectId
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import csv
from io import StringIO
from flask import make_response
app = Flask(__name__)
app.secret_key="my_secret_key"

model = joblib.load("model/heart_model.pkl")


@app.route("/")
def home():

    total_users = users_collection.count_documents({})

    total_predictions = predictions_collection.count_documents({})

    return render_template(
        "index.html",
        total_users=total_users,
        total_predictions=total_predictions
    )


@app.route("/predict", methods=["GET", "POST"])
def predict():

    if "logged_in" not in session:
        return redirect(url_for("login_page"))

    result = None

    if request.method == "GET":
        return render_template("predict.html")

    if request.method == "POST":

        # Age
        age = int(request.form["age"])

        # Gender
        gender = request.form["gender"]
        gender = 1 if gender == "Male" else 0

        # Chest Pain Type
        chest_pain_type = request.form["chest_pain_type"]
        cp_map = {
            "Typical Angina": 1,
            "Atypical Angina": 2,
            "Non-anginal Pain": 3,
            "Asymptomatic": 4
        }
        chest_pain_type = cp_map[chest_pain_type]

        # Resting Blood Pressure
        resting_blood_pressure = int(request.form["resting_blood_pressure"])

        # Cholesterol
        cholesterol = int(request.form["cholesterol"])

        # Fasting Blood Sugar
        fbs = request.form["fbs"]
        fbs = 1 if fbs == "Yes" else 0

        # Resting ECG
        restecg = request.form["restecg"]
        restecg_map = {
            "Normal": 0,
            "ST-T Wave Abnormality": 1,
            "Left Ventricular Hypertrophy": 2
        }
        restecg = restecg_map[restecg]

        # Maximum Heart Rate
        maximum_heart_rate = int(request.form["maximum_heart_rate"])

        # Exercise Induced Angina
        exercise_induced_angina = request.form["exercise_induced_angina"]
        exercise_induced_angina = 1 if exercise_induced_angina == "Yes" else 0

        # Oldpeak
        oldpeak = float(request.form["oldpeak"])

        # Slope
        slope = request.form["slope"]
        slope_map = {
            "Upsloping": 1,
            "Flat": 2,
            "Downsloping": 3
        }
        slope = slope_map[slope]

        # Number of Major Vessels
        ca = int(request.form["ca"])

        # Thal
        thal = request.form["thal"]
        thal_map = {
            "Normal": 3,
            "Fixed Defect": 6,
            "Reversible Defect": 7
        }
        thal = thal_map[thal]

        # Prepare features
        features = [[
            age,
            gender,
            chest_pain_type,
            resting_blood_pressure,
            cholesterol,
            fbs,
            restecg,
            maximum_heart_rate,
            exercise_induced_angina,
            oldpeak,
            slope,
            ca,
            thal
        ]]

        # Prediction
        prediction = model.predict(features)
        probability = model.predict_proba(features)
        confidence = round(probability[0][prediction[0]] * 100, 2)
        

        if prediction[0] == 1:
            result = "⚠️ High Risk of Heart Disease"
            recommendation = [
                "Visit a cardiologist",
                "Monitor blood pressure",
                "Reduce cholesterol",
                "Seek medical attention"
            ]
        else:
            result = "❤️ Low Risk of Heart Disease"
            recommendation = [
                "Exercise regularly",
                "Eat a healthy balanced diet",
                "Monitor your blood pressure",
                "Visit your doctor regularly"
            ]
        email = session["user_email"]

        current_time = datetime.now().strftime("%d-%m-%Y %I:%M %p")

        prediction_data = {
           "email": email,
           "age":age,
           "gender":gender,
          "result": result,
          "resting_blood_pressure": resting_blood_pressure,
          "cholesterol": cholesterol,
          "maximum_heart_rate": maximum_heart_rate,
           "exercise_induced_angina": exercise_induced_angina,
           "chest_pain_type": chest_pain_type,
           "fbs": fbs,
          "restecg": restecg,
           "oldpeak": oldpeak,
           "slope": slope,
           "ca": ca,
         "thal": thal,
          "confidence": confidence,

          "date":current_time



}

        predictions_collection.insert_one(prediction_data)
        print(prediction_data)

        return render_template(
            "result.html",
            result=result,
            recommendation=recommendation,
            confidence=confidence
        )

@app.route("/login", methods=["GET"])
def login_page():
    
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"].strip().lower()
    password = request.form["password"]


    user=users_collection.find_one({
        "email":email
    })
    if user is None:
        return render_template("login.html",message="Email not found")
    if not check_password_hash(user["password"],password):
        return render_template("login.html",message="Incorrect Password")

    session["logged_in"]=True
    session["user_email"]=email

    return redirect(url_for("predict"))

@app.route("/logout")
def logout():

    session.pop("logged_in", None)
    session.pop("user_email", None)

    return redirect(url_for("home"))

@app.route("/history")
def history():

    if "logged_in" not in session:
        return redirect(url_for("login_page"))

    email = session["user_email"]
    search=request.args.get("search")

    if search:
         predictions = predictions_collection.find({
        "email": email,
        "result": {"$regex": search, "$options": "i"}
    })

    else:
         predictions = predictions_collection.find({
        "email": email
    })

    return render_template("history.html", predictions=predictions)

@app.route("/prediction/<prediction_id>")
def prediction_details(prediction_id):

    prediction = predictions_collection.find_one({
    "_id": ObjectId(prediction_id)
})
    return render_template(
    "prediction_details.html",
    prediction=prediction
)

@app.route("/delete_prediction/<prediction_id>")
def delete_prediction(prediction_id):

    predictions_collection.delete_one({
        "_id": ObjectId(prediction_id)
    })

    return redirect(url_for("history"))

    

@app.route("/profile")
def profile():

    if "logged_in" not in session:
        return redirect(url_for("login_page"))

    email = session["user_email"]

    user = users_collection.find_one({
        "email": email
    })
    total_predictions = predictions_collection.count_documents({
    "email": email
})

    return render_template("profile.html", user=user,total_predictions=total_predictions)



@app.route("/signup", methods=["GET"])
def signup_page():
    return render_template("signup.html")


@app.route("/signup", methods=["POST"])
def signup():

    name = request.form["name"]
    email = request.form["email"].strip().lower()
    password = request.form["password"]
    password=generate_password_hash(password)
    
    

    user_data = {
        "name": name,
        "email": email,
        "password": password
    }

    existing_user=users_collection.find_one({
        "email":email
    })
    if existing_user:
        flash("Email already exists!","danger")
        return redirect(url_for("signup_page"))

    users_collection.insert_one(user_data)

    flash("Account created successfully ! please login.","success")
    return redirect(url_for("login_page"))

@app.route("/dashboard")
def dashboard():
    email=session["user_email"]

    total_predictions = predictions_collection.count_documents({
        "email":email
    })
    high_risk = predictions_collection.count_documents({
      "email": email,
      "result": "⚠️ High Risk of Heart Disease"
})
    low_risk = predictions_collection.count_documents({
      "email": email,
      "result": "❤️ Low Risk of Heart Disease"

    }) 

    latest_prediction = predictions_collection.find_one(
       {"email": email},
       sort=[("_id", -1)]
)
    recent_predictions = predictions_collection.find(
    {"email": email}
    ).sort("_id", -1).limit(5)

    trend_data = list(
    predictions_collection.find(
        {"email": email}
    ).sort("_id", 1)
)


    return render_template(
        "dashboard.html",
        total_predictions=total_predictions,
        high_risk=high_risk,
        low_risk=low_risk,
        latest_prediction=latest_prediction,
        recent_predictions=recent_predictions,
        trend_data=trend_data
    )

@app.route("/download_report/<prediction_id>")
def download_report(prediction_id):
    prediction=predictions_collection.find_one({
        "_id":ObjectId(prediction_id)
})
    gender = "Male" if prediction["gender"] == 1 else "Female"
    cp_map = {
    1: "Typical Angina",
    2: "Atypical Angina",
    3: "Non-anginal Pain",
    4: "Asymptomatic"
}
    chest_pain = cp_map[prediction["chest_pain_type"]]

    fbs = "Yes" if prediction["fbs"] == 1 else "No"

    ecg_map = {
        0: "Normal",
        1: "ST-T Wave Abnormality",
        2: "Left Ventricular Hypertrophy"
}
    rest_ecg = ecg_map[prediction["restecg"]]

    angina = "Yes" if prediction["exercise_induced_angina"] == 1 else "No"

    slope_map = {
      1: "Upsloping",
      2: "Flat",
      3: "Downsloping"
}
    slope = slope_map[prediction["slope"]]

    thal_map = {
    3: "Normal",
    6: "Fixed Defect",
    7: "Reversible Defect"
}
    thal = thal_map[prediction["thal"]]

    doc = SimpleDocTemplate("report.pdf")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("<b>Heart Disease Prediction Report</b>", styles["Heading1"]))
    story.append(Paragraph(f"Date: {prediction['date']}", styles["Normal"]))
    story.append(Paragraph(f"Age: {prediction['age']}", styles["Normal"]))
    story.append(Paragraph(f"Result: {prediction['result']}", styles["Normal"]))
    story.append(Paragraph(f"Confidence: {prediction['confidence']}%", styles["Normal"]))
    story.append(Paragraph(f"Gender: {gender}", styles["Normal"]))
    story.append(Paragraph(f"Chest Pain Type: {chest_pain}", styles["Normal"]))
    story.append(Paragraph(f"Blood Pressure: {prediction['resting_blood_pressure']}", styles["Normal"]))
    story.append(Paragraph(f"Cholesterol: {prediction['cholesterol']}", styles["Normal"]))
    story.append(Paragraph(f"Fasting Blood Sugar: {fbs}", styles["Normal"]))
    story.append(Paragraph(f"Rest ECG: {rest_ecg}", styles["Normal"]))
    story.append(Paragraph(f"Maximum Heart Rate: {prediction['maximum_heart_rate']}", styles["Normal"]))
    story.append(Paragraph(f"Exercise Induced Angina: {angina}", styles["Normal"]))
    story.append(Paragraph(f"Old Peak: {prediction['oldpeak']}", styles["Normal"]))
    story.append(Paragraph(f"Slope: {slope}", styles["Normal"]))
    story.append(Paragraph(f"Major Vessels: {prediction['ca']}", styles["Normal"]))
    story.append(Paragraph(f"Thal: {thal}", styles["Normal"]))
    doc.build(story)
    return send_file(
    "report.pdf",
    as_attachment=True
)


@app.route("/export_csv")
def export_csv():

    if "logged_in" not in session:
        return redirect(url_for("login_page"))

    email = session["user_email"]

    predictions = predictions_collection.find({
        "email": email
    })

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Date",
        "Age",
        "Gender",
        "Result",
        "Confidence",
        "Chest Pain Type",
        "Blood Pressure",
        "Cholesterol",
        "Fasting Blood Sugar",
        "Rest ECG",
        "Maximum Heart Rate",
        "Exercise Induced Angina",
        "Old Peak",
        "Slope",
        "Major Vessels",
        "Thal"
    ])

    cp_map = {
        1: "Typical Angina",
        2: "Atypical Angina",
        3: "Non-anginal Pain",
        4: "Asymptomatic"
    }

    ecg_map = {
        0: "Normal",
        1: "ST-T Wave Abnormality",
        2: "Left Ventricular Hypertrophy"
    }

    slope_map = {
        1: "Upsloping",
        2: "Flat",
        3: "Downsloping"
    }

    thal_map = {
        3: "Normal",
        6: "Fixed Defect",
        7: "Reversible Defect"
    }

    for prediction in predictions:

        writer.writerow([
            prediction.get("date", ""),
            prediction.get("age", ""),
            "Male" if prediction.get("gender") == 1 else "Female",
            prediction.get("result", ""),
            prediction.get("confidence", ""),

            cp_map.get(prediction.get("chest_pain_type"), "N/A"),

            prediction.get("resting_blood_pressure", ""),
            prediction.get("cholesterol", ""),

            "Yes" if prediction.get("fbs") == 1 else "No",

            ecg_map.get(prediction.get("restecg"), "N/A"),

            prediction.get("maximum_heart_rate", ""),

            "Yes" if prediction.get("exercise_induced_angina") == 1 else "No",

            prediction.get("oldpeak", "N/A"),

            slope_map.get(prediction.get("slope"), "N/A"),

            prediction.get("ca", "N/A"),

            thal_map.get(prediction.get("thal"), "N/A")
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=prediction_history.csv"
    response.headers["Content-Type"] = "text/csv"

    return response

@app.route("/edit_profile", methods=["GET", "POST"])
def edit_profile():

    if "logged_in" not in session:
        return redirect(url_for("login_page"))

    email = session["user_email"]

    user = users_collection.find_one({
        "email": email
    })

    if request.method == "GET":
        return render_template("edit_profile.html", user=user)

    name = request.form["name"]

    users_collection.update_one(
        {"email": email},
        {
            "$set": {
                "name": name
            }
        }
    )
    flash("Profile updated successfully!", "success")

    return redirect(url_for("profile"))
     


if __name__ == "__main__":
    app.run(debug=True)