# Weather-Based Crop Recommendation System Using Machine Learning

A web-based crop recommendation system that uses Machine Learning to recommend suitable crops based on soil nutrients and environmental conditions.

## 1. Project Overview

The Weather-Based Crop Recommendation System helps users identify potentially suitable crops using seven input parameters:

- Nitrogen (N)
- Phosphorus (P)
- Potassium (K)
- Temperature
- Humidity
- Soil pH
- Rainfall

The system uses a trained Machine Learning classification model to predict a crop.

## 2. Technologies Used

**Frontend**
- Python
- Streamlit
- Requests

**Backend**
- Python
- Flask REST API
- JSON

**Machine Learning**
- Pandas
- NumPy
- Scikit-learn
- Joblib

**Database**
- SQLite3

**Testing and Development**
- Pytest
- Postman
- Visual Studio Code
- Git and GitHub

## 3. Main Features

### User Module
- User registration with email OTP verification
- User login and logout
- User dashboard
- Crop prediction
- Prediction history
- User profile

### Admin Module
- Separate admin login
- Admin dashboard
- Manage crop records
- View and manage registered users
- View prediction records
- Admin logout

Admin accounts are created through a local setup script. Public admin registration is not available.

## 4. System Architecture

The application follows a frontend-backend architecture:

1. Streamlit provides the user interface.
2. The frontend sends HTTP requests containing JSON data.
3. Flask receives and processes API requests.
4. The backend communicates with SQLite.
5. The Machine Learning service loads the trained model and generates crop predictions.
6. Flask returns the result to Streamlit.

The Streamlit frontend communicates with the backend API rather than directly accessing the database.

## 5. Machine Learning

The project uses a crop recommendation dataset containing seven input features and a crop label.

Two classification algorithms are compared:

- Decision Tree Classifier
- Random Forest Classifier

The model with the better test accuracy is selected and saved using Joblib.

**Important:** The project dataset is synthetic. The reported model accuracy is based on the project's test split and does not establish real-world agricultural accuracy.

## 6. Project Folder Structure

```text
weather-crop-recommendation/
│
├── backend/
│   ├── app.py
│   ├── config/
│   ├── controllers/
│   ├── database/
│   ├── ml_models/
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
├── frontend/
│   ├── app.py
│   ├── components/
│   ├── controllers/
│   ├── pages/
│   └── utils/
│
├── database/
│   └── crop_recommendation.db
│
├── ml/
│   ├── data/
│   │   └── synthetic/
│   │       └── crop_recommendation.csv
│   ├── data_validation.py
│   ├── test_model.py
│   └── train_model.py
│
├── tests/
│   ├── test_api.py
│   ├── test_database.py
│   └── test_model.py
│
├── create_admin.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.12 or newer
- pip
- Git

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd weather-crop-recommendation
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the actual repository URL.

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a local `.env` file by copying the example:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure:

- Flask secret key
- Gmail SMTP username
- Gmail App Password
- Email sender address

Generate a Flask secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Use your own Gmail App Password for OTP email functionality. Do not use your regular Gmail account password.

**Never upload `.env` to GitHub.**

### Step 5: Initialize the database

```bash
python -m backend.database.database
```

### Step 6: Train the Machine Learning model

```bash
python ml/train_model.py
```

The trained model is saved to:

```text
backend/ml_models/crop_recommendation_model.joblib
```

### Step 7: Insert crop records

```bash
python -m backend.database.seed_crops
```

### Step 8: Create the admin account

```bash
python create_admin.py
```

Follow the prompts to enter the admin name, email, and password.

The password is securely hashed before being stored.

## 8. Run the Application

The frontend and backend must run separately.

### Terminal 1: Start Flask backend

```bash
python run.py
```

Backend address:

```text
http://127.0.0.1:5000
```

Health check:

```text
http://127.0.0.1:5000/api/health
```

### Terminal 2: Start Streamlit frontend

Activate the virtual environment if necessary, then run:

```bash
python -m streamlit run frontend/app.py
```

Streamlit normally opens at:

```text
http://localhost:8501
```

## 9. Run Automated Tests

From the project root:

```bash
pytest -v
```

The tests cover the API, database, and Machine Learning components.

## 10. Security

- Passwords are stored as hashes.
- Database queries use parameterized SQL.
- OTP verification uses an expiry period and attempt limits.
- Flask sessions use HTTP-only cookies.
- Environment variables are used for secret configuration.
- Admin registration is restricted to the setup script.

## 11. Educational Disclaimer

This application provides Machine Learning-based crop recommendations for educational and decision-support purposes only.

It is not a substitute for professional agricultural advice, soil testing, or local agricultural expertise. The dataset is synthetic and predictions should not be treated as validated farming recommendations.

## 12. Future Enhancements

- Integration with real agricultural datasets
- Live weather API integration
- Improved model evaluation
- More detailed crop information
- Deployment to a cloud hosting platform

## 13. Project Purpose

This project was developed as part of the Bachelor of Computer Applications (BCA) academic curriculum to demonstrate the practical application of Machine Learning, Python web development, REST APIs, and database management.