import json
import os
import requests
import numpy as np
import keras
from PIL import Image
from werkzeug.utils import secure_filename
import uuid
from datetime import date, datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Flask application
app = Flask(__name__)
# Load Plant Disease AI Model
MODEL_PATH = os.path.join(
    app.root_path, "models", "plantulus-doctor", "plantulus_doctor.keras"
)

CLASS_PATH = os.path.join(
    app.root_path, "models", "plantulus-doctor", "classes.json"
)

disease_model = keras.models.load_model(MODEL_PATH)

with open(CLASS_PATH, "r", encoding="utf-8") as file:
    disease_classes = json.load(file)

print("Plant Disease AI Model Loaded Successfully!")
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")

# MySQL database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:"
    f"{os.getenv('DB_PASSWORD', '')}@"
    f"{os.getenv('DB_HOST', 'localhost')}/"
    f"{os.getenv('DB_NAME', 'krushi_sahayak')}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================
# DATABASE MODELS
# =========================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="farmer")

    # Farmer Profile Details
    phone = db.Column(db.String(15))
    village = db.Column(db.String(100))
    district = db.Column(db.String(100))
    state = db.Column(db.String(100))


class Scheme(db.Model):
    __tablename__ = "schemes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    eligibility = db.Column(db.Text)
    official_link = db.Column(db.String(500))

class MarketRate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100))
    market_name = db.Column(db.String(100))
    price = db.Column(db.Numeric(10, 2))
    rate_date = db.Column(db.Date)


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    message = db.Column(db.Text)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

# =========================
# AI FARMING CHATBOT
# =========================

@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():

    answer = ""

    if request.method == "POST":

        question = request.form.get("question", "").strip()

        if not question:
            answer = "Please enter your farming question."

        elif len(question) > 2000:
            answer = "Please keep your question under 2000 characters."

        else:
            api_key = os.getenv("GEMINI_API_KEY")

            if not api_key:
                answer = "Gemini API key is not configured."

            else:
                try:
                    client = genai.Client(api_key=api_key)

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=(
                            "You are Krushi Mitra, a helpful agriculture "
                            "assistant for Indian farmers. Answer in simple "
                            "language. Support English, Hindi and Marathi. "
                            "Give practical farming guidance. Do not invent "
                            "government schemes or guarantee crop yields. "
                            "For pesticide or fertilizer use, advise farmers "
                            "to follow product labels and local agricultural "
                            "expert guidance.\n\n"
                            f"Farmer's question: {question}"
                        )
                    )

                    answer = response.text or (
                        "Sorry, I could not generate an answer. Please try again."
                    )

                except Exception:
                    app.logger.exception("Gemini chatbot error")
                    answer = (
                        "Sorry, the AI service is temporarily unavailable. "
                        "Please try again later."
                    )

    return render_template(
        "chatbot.html",
        answer=answer
    )
# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():
    return render_template("home.html")


# =========================
# REGISTRATION
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"].lower()
        password = request.form["password"]

        if User.query.filter_by(email=email).first():

            flash("This email is already registered.")

        else:

            new_user = User(
                name=name,
                email=email,
                password=generate_password_hash(password)
            )

            db.session.add(new_user)
            db.session.commit()

            flash("Registration successful. Please log in.")

            return redirect(url_for("login"))

    return render_template("register.html")


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user = User.query.filter_by(
            email=request.form["email"].lower()
        ).first()

        if user and check_password_hash(
            user.password,
            request.form["password"]
        ):

            session["user_id"] = user.id
            session["name"] = user.name

            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.")

    return render_template("login.html")


# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")
@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    if request.method == "POST":

        user.name = request.form["name"].strip()
        user.phone = request.form["phone"].strip()
        user.village = request.form["village"].strip()
        user.district = request.form["district"].strip()
        user.state = request.form["state"].strip()

        db.session.commit()

        session["name"] = user.name

        flash("Profile updated successfully!")

        return redirect(url_for("profile"))

    return render_template("profile.html", user=user)


# =========================
# GOVERNMENT SCHEMES
# =========================

@app.route("/schemes")
def schemes():

    all_schemes = Scheme.query.all()

    return render_template(
        "schemes.html",
        schemes=all_schemes
    )


# =========================
# MARKET PRICES
# =========================

@app.route("/market")
def market():

    api_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

    api_key = os.getenv("DATA_GOV_API_KEY")

    live_rates = []
    api_error = None

    try:
        params = {
            "api-key": api_key,
            "format": "json",
            "limit": 1000,
            "filters[state]": "Maharashtra"
        }

        response = requests.get(
            api_url,
            params=params,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=(20, 120)
        )

        response.raise_for_status()

        data = response.json()

        live_rates = data.get("records", [])

    except requests.exceptions.RequestException:
        api_error = "Government market data is temporarily unavailable. Please try again later."

    except ValueError:
        api_error = "Unable to read government market data."

    return render_template(
        "market.html",
        live_rates=live_rates,
        api_error=api_error
    )


# =========================
# NOTIFICATIONS
# =========================

@app.route("/notifications")
def notifications():

    all_notifications = Notification.query.order_by(
        Notification.created_at.desc()
    ).all()

    return render_template(
        "notifications.html",
        notifications=all_notifications
    )


# =========================
# ELIGIBILITY CHECK
# =========================

# =========================
# SCHEME ELIGIBILITY CHECK
# =========================

@app.route("/eligibility", methods=["GET", "POST"])
def eligibility():

    result = None
    selected_scheme = None

    all_schemes = Scheme.query.all()

    if request.method == "POST":

        scheme_id = request.form.get("scheme_id", type=int)

        farmer_type = request.form.get("farmer_type", "").strip()
        owns_land = request.form.get("owns_land", "").strip()
        grows_crop = request.form.get("grows_crop", "").strip()

        selected_scheme = Scheme.query.get(scheme_id)

        if not selected_scheme:
            result = "Please select a valid government scheme."

        elif farmer_type not in ["landowner", "tenant", "other"]:
            result = "Please select a valid farmer category."

        elif owns_land not in ["yes", "no"]:
            result = "Please select your land ownership."

        elif grows_crop not in ["yes", "no", "not_sure"]:
            result = "Please select your crop information."

        else:

            scheme_name = selected_scheme.name.lower()

            if "pm-kisan" in scheme_name:

                if owns_land == "yes":
                    status = "Potentially Relevant"
                    message = (
                        "Your land ownership matches the basic "
                        "landholding requirement. Government exclusion "
                        "rules and land records must also be checked."
                    )
                else:
                    status = "Further Verification Required"
                    message = (
                        "PM-KISAN generally covers eligible landholding "
                        "farmer families. Check the official rules for "
                        "your circumstances."
                    )

            elif "fasal bima" in scheme_name:

                if grows_crop == "yes":
                    status = "Potentially Relevant"
                    message = (
                        "You grow a crop, but it must be notified in "
                        "your area. Verify the current crop and area "
                        "notification."
                    )
                else:
                    status = "Further Verification Required"
                    message = (
                        "Check whether your crop and location are "
                        "covered under the current scheme notification."
                    )

            elif "credit card" in scheme_name:

                if farmer_type in ["landowner", "tenant"]:
                    status = "Potentially Relevant"
                    message = (
                        "Your farmer category may be covered. "
                        "The bank will verify documents and applicable "
                        "scheme requirements."
                    )
                else:
                    status = "Further Verification Required"
                    message = (
                        "Check the applicable KCC guidelines for "
                        "your farming or allied activity."
                    )

            elif "soil health" in scheme_name:

                status = "Service Available"
                message = (
                    "Farmers can access soil testing services. "
                    "Contact your local agriculture department or "
                    "soil testing laboratory."
                )

            else:

                status = "Manual Verification Required"
                message = (
                    "Please check the eligibility criteria and "
                    "official guidelines for this scheme."
                )

            result = {
                "status": status,
                "message": message,
                "scheme": selected_scheme.name,
                "criteria": selected_scheme.eligibility
            }

    return render_template(
        "eligibility.html",
        result=result,
        schemes=all_schemes
    )


# =========================
# WEATHER AND 5-DAY FORECAST
# =========================

@app.route("/weather", methods=["GET", "POST"])
def weather():

    weather_data = None
    forecast = []
    error = None

    if request.method == "POST":

        city = request.form.get("city", "").strip()
        api_key = os.getenv("WEATHER_API_KEY")

        if not city:

            error = "Please enter a city name."

        elif not api_key:

            error = "Weather API key is missing. Check your .env file."

        else:

            try:

                # Current weather API
                current_url = (
                    "https://api.openweathermap.org/data/2.5/weather"
                )

                params = {
                    "q": city,
                    "appid": api_key,
                    "units": "metric"
                }

                response = requests.get(
                    current_url,
                    params=params,
                    timeout=10
                )

                data = response.json()

                if response.status_code == 200:

                    weather_data = {
                        "city": data["name"],
                        "temperature": data["main"]["temp"],
                        "humidity": data["main"]["humidity"],
                        "wind": data["wind"]["speed"],
                        "condition": data["weather"][0]["description"].title()
                    }

                    # Five-day forecast API
                    forecast_url = (
                        "https://api.openweathermap.org/data/2.5/forecast"
                    )

                    forecast_response = requests.get(
                        forecast_url,
                        params=params,
                        timeout=10
                    )

                    forecast_data = forecast_response.json()

                    if forecast_response.status_code == 200:

                        daily_data = {}

                        for item in forecast_data["list"]:

                            timestamp = datetime.fromtimestamp(
                                item["dt"]
                            )

                            day = timestamp.strftime("%Y-%m-%d")

                            if day not in daily_data:

                                daily_data[day] = {
                                    "date": timestamp.strftime("%A, %d %b"),
                                    "temps": [],
                                    "rain": [],
                                    
                                    "conditions": []
                                }

                            daily_data[day]["temps"].append(
                                item["main"]["temp"]
                            )

                            daily_data[day]["rain"].append(
                                item.get("pop", 0) * 100
                            )

                            daily_data[day]["conditions"].append(
                                item["weather"][0]["description"].title()
                            )

                        # Prepare daily forecast
                        for day, values in list(daily_data.items())[:5]:

                            forecast.append({

                                "date": values["date"],

                                "min_temp": round(
                                    min(values["temps"]), 1
                                ),

                                "max_temp": round(
                                    max(values["temps"]), 1
                                ),

                                "rain": round(
                                    max(values["rain"]), 1
                                ),

                                "condition": values["conditions"][
                                    len(values["conditions"]) // 2
                                ]

                            })

                    else:

                        error = (
                            "Current weather loaded, but forecast "
                            "is unavailable."
                        )

                else:

                    error = data.get(
                        "message",
                        "Unable to get weather information."
                    )

            except requests.RequestException:

                error = "Could not connect to the weather service."

            except (ValueError, KeyError, TypeError):

                error = "Invalid weather data received from the service."
    # Weather-based agricultural advisory
    advisory = []

    if weather_data:

        temperature = weather_data["temperature"]
        humidity = weather_data["humidity"]

        # Temperature advice
        if temperature >= 35:
            advisory.append(
                "High temperature: Irrigate crops when needed "
                "and avoid spraying during hot afternoon hours."
            )

        elif temperature <= 15:
            advisory.append(
                "Low temperature: Monitor crops for cold stress "
                "and protect sensitive plants."
            )

        else:
            advisory.append(
                "Temperature is moderate. Continue regular crop monitoring."
            )

        # Humidity advice
        if humidity >= 80:
            advisory.append(
                "High humidity: Monitor crops for fungal diseases "
                "and maintain proper field drainage."
            )

        elif humidity <= 35:
            advisory.append(
                "Low humidity: Check soil moisture regularly."
            )

        # Rainfall advice
        if forecast:

            maximum_rain = max(day["rain"] for day in forecast)

            if maximum_rain >= 70:
                advisory.append(
                    "High chance of rain: Check drainage and postpone "
                    "unnecessary irrigation."
                )

            elif maximum_rain >= 40:
                advisory.append(
                    "Moderate chance of rain: Monitor the forecast "
                    "before irrigation."
                )

            else:
                advisory.append(
                    "Low rain probability: Check soil moisture "
                    "before planning irrigation."
                )
    return render_template(
        "weather.html",
        weather=weather_data,
        forecast=forecast,
        error=error,
        advisory=advisory
    )

@app.route("/plant-disease", methods=["GET", "POST"])
def plant_disease():
    error = None
    image_path = None
    result = None

    if request.method == "POST":
        file = request.files.get("leaf_image")

        if not file or file.filename == "":
            error = "Please select a leaf image."

        else:
            try:
                filename = secure_filename(file.filename)

                if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
                    raise ValueError("Only JPG, JPEG and PNG images are allowed.")

                unique_name = str(uuid.uuid4()) + "_" + filename

                save_path = os.path.join(
                    app.root_path, "static", "uploads", unique_name
                )

                image = Image.open(file).convert("RGB")

                # Resize shorter side to 256 pixels
                width, height = image.size
                scale = 256 / min(width, height)

                new_width = round(width * scale)
                new_height = round(height * scale)

                image = image.resize(
                    (new_width, new_height),
                    Image.Resampling.BILINEAR
                )

                # Centre crop to 256 x 256
                left = (new_width - 256) // 2
                top = (new_height - 256) // 2

                image = image.crop((left, top, left + 256, top + 256))

                # Centre crop to 224 x 224
                image = image.crop((16, 16, 240, 240))

                # Convert image to model input
                image_array = np.array(image, dtype=np.float32)
                image_array = np.expand_dims(image_array, axis=0)

                # AI prediction
                predictions = disease_model.predict(
                    image_array, verbose=0
                )

                predicted_index = int(np.argmax(predictions[0]))
                confidence = float(predictions[0][predicted_index]) * 100

                disease_name = disease_classes[predicted_index]
                disease_name = disease_name.replace("_", " ").title()

                result = (
                    f"Prediction: {disease_name} | "
                    f"Model confidence: {confidence:.2f}%"
                )

                # Save uploaded image
                image.save(save_path)

                image_path = "uploads/" + unique_name

            except Exception as e:
                error = "Image processing failed: " + str(e)

    return render_template(
        "plant_disease.html",
        error=error,
        image_path=image_path,
        result=result
    )
# =========================
# RUN APPLICATION
# =========================
# =========================
# CROP RECOMMENDATION
# =========================

@app.route("/crop-recommendation", methods=["GET", "POST"])
def crop_recommendation():
    recommendations = []
    error = None

    if request.method == "POST":
        try:
            soil = request.form.get("soil_type")
            ph = float(request.form.get("ph"))
            season = request.form.get("season")
            temperature = float(request.form.get("temperature"))
            rainfall = float(request.form.get("rainfall"))
            water = request.form.get("water")

            if not 0 <= ph <= 14 or rainfall < 0:
                error = "Please enter valid soil pH and rainfall values."
            else:
                if season == "Kharif":
                    recommendations = ["Soybean", "Cotton", "Maize"]
                elif season == "Rabi":
                    recommendations = ["Wheat", "Gram", "Mustard"]
                elif season == "Summer":
                    recommendations = ["Moong", "Watermelon", "Cucumber"]

                if soil == "Black" and "Cotton" not in recommendations:
                    recommendations.insert(0, "Cotton")

                if water == "Low":
                    recommendations = [
                        crop for crop in recommendations
                        if crop in ["Gram", "Mustard", "Moong"]
                    ]

                if temperature < 10 or temperature > 45:
                    error = "Temperature is outside the supported range."
                    recommendations = []

                if not recommendations and not error:
                    error = "No suitable crop suggestion found."

        except (ValueError, TypeError):
            error = "Please enter valid numerical values."

    return render_template(
        "crop_recommendation.html",
        recommendations=recommendations,
        error=error
    )


# =========================
# MANDI PRICES
# =========================

@app.route("/mandi-prices", methods=["GET", "POST"])
def mandi_prices():
    prices = []
    error = None

    if request.method == "POST":
        state = request.form.get("state", "").strip()
        commodity = request.form.get("commodity", "").strip()

        if not state or not commodity:
            error = "Please select a state and enter a commodity."

        else:
            api_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
            api_key = os.getenv("DATA_GOV_API_KEY")

            if not api_key:
                error = "Government API key is not configured."

            else:
                try:
                    params = {
                        "api-key": api_key,
                        "format": "json",
                        "limit": 1000,
                        "filters[state]": state,
                        "filters[commodity]":commodity
                    }

                    response = requests.get(
                        api_url,
                        params=params,
                        headers={"User-Agent": "Mozilla/5.0"},
                        timeout=(20, 120)
                    )

                    response.raise_for_status()
                    records = response.json().get("records", [])

                    search_crop = commodity.lower().replace(
                        "soyabean", "soybean"
                    )

                    for item in records:
                        api_crop = item.get(
                            "commodity", ""
                        ).lower().replace("soyabean", "soybean")

                        if search_crop == api_crop:
                            prices.append({
                                "market": item.get("market", ""),
                                "commodity": item.get("commodity", ""),
                                "min_price": item.get("min_price", ""),
                                "max_price": item.get("max_price", ""),
                                "modal_price": item.get("modal_price", ""),
                                "date": item.get("arrival_date", "")
                            })

                    if not prices:
                        error = "No mandi price records found for this state and commodity."

                except requests.exceptions.RequestException:
                    error = "Government market data is temporarily unavailable."

                except ValueError:
                    error = "Unable to read government market data."

    return render_template(
        "mandi_prices.html",
        prices=prices,
        error=error
    )


# =========================
# START APPLICATION
# =========================

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)