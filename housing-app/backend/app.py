from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)
model = None
feature_names = None
scaler = None
model_metrics = {}
DEGREE = 2


def load_and_train():
    global model, feature_names, model_metrics

    csv_path = os.path.join(os.path.dirname(__file__), 'Housing.csv')
    df = pd.read_csv(csv_path)

    def convert_yes_no(val):
        val_str = str(val).strip().lower()
        if val_str == 'yes':
            return 1
        else:
            return 0

    df['mainroad'] = df['mainroad'].apply(convert_yes_no)
    df['guestroom'] = df['guestroom'].apply(convert_yes_no)
    df['basement'] = df['basement'].apply(convert_yes_no)
    df['hotwaterheating'] = df['hotwaterheating'].apply(convert_yes_no)
    df['airconditioning'] = df['airconditioning'].apply(convert_yes_no)
    df['prefarea'] = df['prefarea'].apply(convert_yes_no)

    def convert_furnishing(val):
        val_str = str(val).strip().lower()
        if val_str == 'furnished':
            return 2
        elif val_str == 'semi-furnished':
            return 1
        else:
            return 0
            
    df['furnishingstatus'] = df['furnishingstatus'].apply(convert_furnishing)

    feature_names = ['area', 'bedrooms', 'bathrooms', 'stories',
                     'mainroad', 'guestroom', 'basement', 'hotwaterheating',
                     'airconditioning', 'parking', 'prefarea', 'furnishingstatus']

    X = df[feature_names].values
    y = df['price'].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42)

    pipe = Pipeline([
        ('poly', PolynomialFeatures(degree=DEGREE, include_bias=False)),
        ('scaler', StandardScaler()),
        ('ridge', Ridge(alpha=10.0))
    ])

    pipe.fit(X_train, y_train)
    model = pipe

    y_pred = pipe.predict(X_test)
    r2   = r2_score(y_test, y_pred)
    mae  = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    model_metrics.update({
        'r2':    round(float(r2), 4),
        'mae':   round(float(mae), 2),
        'rmse':  round(float(rmse), 2),
        'train_samples': len(X_train),
        'test_samples':  len(X_test),
        'degree': DEGREE,
        'algorithm': f'Polynomial Ridge Regression (degree={DEGREE})'
    })

    print(f"[Model] Trained  R²={r2:.4f}  MAE={mae:,.0f}  RMSE={rmse:,.0f}")
    return df


df_global = load_and_train()


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'model_loaded': model is not None})


@app.route('/api/metrics', methods=['GET'])
def metrics():
    return jsonify(model_metrics)


@app.route('/api/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500

    data = request.get_json()

    try:
        area = float(data.get('area', 5000))
        bedrooms = float(data.get('bedrooms', 3))
        bathrooms = float(data.get('bathrooms', 2))
        stories = float(data.get('stories', 2))
        
        mainroad_val = str(data.get('mainroad', 'yes')).lower()
        if mainroad_val == 'yes':
            mainroad = 1
        else:
            mainroad = 0
            
        guestroom_val = str(data.get('guestroom', 'no')).lower()
        if guestroom_val == 'yes':
            guestroom = 1
        else:
            guestroom = 0
            
        basement_val = str(data.get('basement', 'no')).lower()
        if basement_val == 'yes':
            basement = 1
        else:
            basement = 0
            
        hotwater_val = str(data.get('hotwaterheating', 'no')).lower()
        if hotwater_val == 'yes':
            hotwaterheating = 1
        else:
            hotwaterheating = 0
            
        ac_val = str(data.get('airconditioning', 'no')).lower()
        if ac_val == 'yes':
            airconditioning = 1
        else:
            airconditioning = 0
            
        parking = float(data.get('parking', 1))
        
        prefarea_val = str(data.get('prefarea', 'no')).lower()
        if prefarea_val == 'yes':
            prefarea = 1
        else:
            prefarea = 0
            
        furnish_val = str(data.get('furnishingstatus', 'semi-furnished')).lower()
        if furnish_val == 'furnished':
            furnishingstatus = 2
        elif furnish_val == 'semi-furnished':
            furnishingstatus = 1
        else:
            furnishingstatus = 0

        row = np.array([[area, bedrooms, bathrooms, stories, mainroad, guestroom, basement, hotwaterheating, airconditioning, parking, prefarea, furnishingstatus]])

        prediction = float(model.predict(row)[0])
        prediction = max(prediction, 0)

        sensitivities = {}
        
        delta_map = {}
        delta_map['area'] = 500
        delta_map['bedrooms'] = 1
        delta_map['bathrooms'] = 1
        delta_map['stories'] = 1
        delta_map['mainroad'] = 1
        delta_map['guestroom'] = 1
        delta_map['basement'] = 1
        delta_map['hotwaterheating'] = 1
        delta_map['airconditioning'] = 1
        delta_map['parking'] = 1
        delta_map['prefarea'] = 1
        delta_map['furnishingstatus'] = 1

        index = 0
        for feat in feature_names:
            perturbed = row.copy()
            if feat in delta_map:
                delta = delta_map[feat]
            else:
                delta = 1
            
            perturbed[0][index] = perturbed[0][index] + delta
            perturbed_pred_array = model.predict(perturbed)
            perturbed_pred = float(perturbed_pred_array[0])
            
            diff = perturbed_pred - prediction
            sensitivities[feat] = round(diff / delta, 2)
            index = index + 1

        return jsonify({
            'prediction': round(prediction, 2),
            'formatted':  f"₹ {prediction:,.0f}",
            'sensitivities': sensitivities
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/dataset/stats', methods=['GET'])
def dataset_stats():
    stats = {
        'total_rows': len(df_global),
        'price_min':  round(float(df_global['price'].min()), 2),
        'price_max':  round(float(df_global['price'].max()), 2),
        'price_mean': round(float(df_global['price'].mean()), 2),
        'area_min':   round(float(df_global['area'].min()), 2),
        'area_max':   round(float(df_global['area'].max()), 2),
        'area_mean':  round(float(df_global['area'].mean()), 2),
    }
    return jsonify(stats)


@app.route('/api/dataset/scatter', methods=['GET'])
def scatter_data():
    sample = df_global[['area', 'price']].copy()
    sample = sample.sort_values('area')
    return jsonify({
        'points': sample.to_dict(orient='records')
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
