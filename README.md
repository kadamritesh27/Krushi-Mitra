![Krushi Mitra Banner](banner.png)
# 🌱 Krushi Mitra – Smart Agriculture Web Portal

### Smart Farming, Better Future.

Krushi Mitra is a web-based smart agriculture portal designed to help farmers access important agricultural information and digital services in one place.

The platform provides government scheme information, market prices, mandi rates, weather forecasts, crop recommendations, plant disease detection and an AI-powered farming assistant.

---

## 📌 Project Overview

Agriculture plays an important role in India's economy. Farmers often face difficulties accessing information about government schemes, crop prices, weather conditions and crop diseases.

Krushi Mitra aims to make agricultural information easier to access through a simple and user-friendly web application.

## 🎯 Project Objectives

- Provide agricultural information through a single platform.
- Help farmers discover government schemes.
- Provide market and mandi price information.
- Display weather information and forecasts.
- Assist farmers with crop recommendations.
- Help identify possible plant diseases using AI.
- Provide an AI farming assistant.

## 🚀 Features

| No. | Feature | Description |
|---|---|---|
| 1 | Home Page | Agriculture portal with farming information. |
| 2 | User Registration | New farmer account creation. |
| 3 | User Login | Secure user authentication. |
| 4 | Farmer Dashboard | Overview of portal services. |
| 5 | My Profile | Manage farmer information. |
| 6 | Government Schemes | Browse agricultural schemes. |
| 7 | Market Rates | Access agricultural market prices. |
| 8 | Mandi Prices | View available mandi price records. |
| 9 | Weather Forecast | View weather information. |
| 10 | Crop Recommendation | Get rule-based crop suggestions. |
| 11 | Plant Disease Detection | AI-based plant disease prediction. |
| 12 | Notifications | Receive agricultural updates. |
| 13 | Eligibility Checker | Preliminary scheme eligibility guidance. |
| 14 | AI Farming Chatbot | Ask farming-related questions. |
| 15 | One-Click Launcher | Start the application using run.bat. |

## 🛠️ Technologies Used

### Frontend
- HTML5
- CSS3
- JavaScript
- Bootstrap / custom CSS (where used)

### Backend
- Python
- Flask

### Database
- MySQL

### Artificial Intelligence
- Google Gemini API
- TensorFlow / Keras
- Plant Disease Detection Model

### External APIs
- OpenWeatherMap API
- Data.gov.in API

### Development Tools
- Visual Studio Code
- Git
- GitHub

## 📂 Project Structure

```text
Krushi-Mitra/
│
├── app.py
├── README.md
├── requirements.txt
├── run.bat
├── .env.example
├── .gitignore
│
├── models/
│   └── plantulus-doctor/
│       ├── plantulus_doctor.keras
│       ├── classes.json
│       ├── class_info.json
│       └── preprocessing.json
│
├── static/
│   └── css/
│       └── style.css
│
└── templates/
    ├── base.html
    ├── home.html
    ├── dashboard.html
    ├── login.html
    ├── register.html
    ├── profile.html
    ├── schemes.html
    ├── market.html
    ├── mandi_prices.html
    ├── weather.html
    ├── crop_recommendation.html
    ├── plant_disease.html
    ├── chatbot.html
    ├── eligibility.html
    └── notifications.html
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/kadamritesh27/Krushi-Mitra.git
```

### 2. Open Project Folder

```bash
cd Krushi-Mitra
```

### 3. Create Virtual Environment

```bash
python -m venv .venv-ai
```

### 4. Activate Virtual Environment

For Windows PowerShell:

```powershell
.\.venv-ai\Scripts\Activate.ps1
```

### 5. Install Required Packages

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root folder.

Use `.env.example` as a reference and add your own API keys and database credentials.

Required configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
WEATHER_API_KEY=your_weather_api_key
DATA_GOV_API_KEY=your_data_gov_api_key

SECRET_KEY=your_flask_secret_key

DB_HOST=localhost
DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_NAME=krushi_sahayak
```

**Important:** Never upload your real `.env` file or API keys to GitHub.

### 7. Configure MySQL

- Install and start MySQL Server.
- Create the database named `krushi_sahayak`.
- Configure the database credentials in your `.env` file.

### 8. Run the Application

```bash
python app.py
```

Alternatively, on Windows, run:

```text
run.bat
```

### 9. Open in Browser

```text
http://127.0.0.1:5000
```

## 📸 Screenshots

Screenshots of the application will be added here.
## 📸 Project Screenshots

### Home Page
![Home Page](docs/screenshots/home.png)

### Farmer Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Plant Disease Detection
![Plant Disease Detection](docs/screenshots/plant-disease.png)

### Weather Forecast
![Weather](docs/screenshots/weather.png)

### Government Schemes
![Government Schemes](docs/screenshots/schemes.png)

### Mandi Prices
![Mandi Prices](docs/screenshots/mandi-prices.png)

### Crop Recommendation
![Crop Recommendation](docs/screenshots/crop-recommendation.png)

### AI Farming Assistant
![AI Chatbot](docs/screenshots/chatbot.png)

### Scheme Eligibility Checker
![Eligibility Checker](docs/screenshots/eligibility.png)

Store screenshots in a folder such as `docs/screenshots/` and add them to this section.

Example:

```markdown
![Home Page](docs/screenshots/home.png)
```

## 🔮 Future Enhancements

- Mobile application for farmers.
- Regional language support.
- Improved crop recommendation using machine learning.
- More agricultural government schemes.
- Advanced plant disease detection.
- Farmer-to-expert communication.
- Personalized farming notifications.

## ⚠️ Project Limitations

- Crop recommendations are based on predefined rules and are not a trained machine learning recommendation model.
- Plant disease predictions are AI-generated and may not always be accurate.
- Scheme eligibility results are preliminary guidance, not official government approval.
- Market and mandi prices depend on the availability and update frequency of external government data.
- Weather information depends on the external weather API.

## 🎓 Academic Project

**Project Name:** Krushi Mitra – Smart Agriculture Web Portal

**Project Type:** BCA Final Year Project

**Domain:** Agriculture and Information Technology

**Backend:** Python Flask

**Database:** MySQL

---

## 👨‍💻 Developer

Developed as an academic project to support digital agriculture and provide farmers with easy access to agricultural information.

## 📄 License

This project is developed for educational purposes.
## 🎓 Academic Project Disclaimer

Krushi Mitra is developed as a final-year academic project for educational and demonstration purposes. The information and predictions provided by this portal are intended to assist farmers and should not replace professional agricultural advice or official government information.

## 🙏 Acknowledgements

We would like to express our sincere gratitude to our project guide, faculty members, and department for their valuable guidance and support throughout the development of Krushi Mitra.

We also acknowledge the developers and providers of the technologies and services used in this project, including Python, Flask, MySQL, Google Gemini API, OpenWeatherMap, TensorFlow, and Data.gov.in.

Finally, we thank our college for providing the opportunity and resources to complete this academic project.