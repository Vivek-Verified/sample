from flask import Flask, render_template, request, jsonify
import joblib
import os
import numpy as np

app = Flask(__name__)

# Path to your trained model. Replace with your actual path/filename.
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model', 'weather_model.pkl')

# Load model at startup (safe fallback if file missing)
model = None
try:
    model = joblib.load(MODEL_PATH)
    print('Loaded model from', MODEL_PATH)
except Exception as e:
    print('Warning: could not load model:', e)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Expect JSON: {"lat": <float>, "lon": <float>} Returns JSON prediction."""
    data = request.get_json() or {}
    lat = data.get('lat')
    lon = data.get('lon')

    if lat is None or lon is None:
        return jsonify({'error': 'Missing lat/lon'}), 400

    # Example feature pipeline:
    X = np.array([[lat, lon]])

    if model is None:
        # Return a fake prediction to let frontend work while model is absent.
        pred = {
            'temperature_c': round(25.0 + (lat % 5) - (lon % 3), 2),
            'precipitation_mm': round(abs((lat + lon) % 10) / 2, 2),
            'forecast': 'sunny'
        }
        return jsonify({
            'prediction': pred,
            'warning': 'No trained model loaded; returning demo prediction.'
        })

    try:
        y = model.predict(X)
        # If model predicts a single target (e.g. temperature). If multi-output, adapt accordingly.
        if hasattr(y, '__iter__') and not isinstance(y, (float, int)):
            y0 = y[0]
        else:
            y0 = float(y)

        # Customize this mapping to match how your model was trained.
        prediction = {
            'temperature_c': float(y0),
            'note': 'Model output mapped to temperature (customize in app.py)'
        }
        return jsonify({'prediction': prediction})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
