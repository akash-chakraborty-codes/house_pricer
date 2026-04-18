# HousePricer — ML Housing Price Predictor

Housing price prediction app using **Polynomial Ridge Regression (degree=2)**  
trained on the Kaggle Housing Prices Dataset (545 rows, 13 features).

---

## Project Structure

```
housing-app/
├── backend/
│   ├── app.py           # Flask API
│   ├── Housing.csv      # Dataset (545 rows)
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── main.jsx
    │   └── App.jsx      # React UI
    ├── index.html
    ├── package.json
    └── vite.config.js
```

---

## Setup & Run

### 1. Backend (Flask)

```bash
cd backend

# create virtual env (recommended)
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Flask will start on **http://localhost:5000**  
Model trains automatically on startup. You'll see metrics printed:

```
[Model] Trained  R²=0.xxxx  MAE=xxx,xxx  RMSE=xxx,xxx
```

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000** in your browser.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/metrics` | Model performance metrics |
| GET | `/api/dataset/stats` | Dataset statistics |
| GET | `/api/dataset/scatter` | Area vs Price data |
| POST | `/api/predict` | Predict house price |

### POST /api/predict

**Request body:**
```json
{
  "area": 5000,
  "bedrooms": 3,
  "bathrooms": 2,
  "stories": 2,
  "mainroad": "yes",
  "guestroom": "no",
  "basement": "no",
  "hotwaterheating": "no",
  "airconditioning": "no",
  "parking": 1,
  "prefarea": "no",
  "furnishingstatus": "semi-furnished"
}
```

**Response:**
```json
{
  "prediction": 5812000.0,
  "formatted": "₹ 5,812,000",
  "sensitivities": {
    "area": 1200.5,
    "bedrooms": -45000.0,
    ...
  }
}
```

---

## Model Details

- **Algorithm**: Polynomial Ridge Regression
- **Degree**: 2 (captures nonlinear price relationships)
- **Regularization**: Ridge L2, α=10 (prevents overfitting on small dataset)
- **Pipeline**: PolynomialFeatures → StandardScaler → Ridge
- **Train/Test split**: 80/20

### Features

| Feature | Type | Encoding |
|---------|------|----------|
| area | numeric | raw (sq ft) |
| bedrooms | numeric | raw |
| bathrooms | numeric | raw |
| stories | numeric | raw |
| parking | numeric | raw |
| mainroad | binary | yes=1, no=0 |
| guestroom | binary | yes=1, no=0 |
| basement | binary | yes=1, no=0 |
| hotwaterheating | binary | yes=1, no=0 |
| airconditioning | binary | yes=1, no=0 |
| prefarea | binary | yes=1, no=0 |
| furnishingstatus | ordinal | furnished=2, semi=1, unfurnished=0 |

---

## Dataset

Source: [Housing Prices Dataset — Kaggle](https://www.kaggle.com/datasets/yasserh/housing-prices-dataset)  
Notebook: mariamezzathammam/housing-price-dataset  
Rows: 545 | Target: `price` (INR)
