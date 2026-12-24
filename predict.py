import pickle

from flask import Flask, request, jsonify

# Parameters

threshold = 0.1

# Load the model

with open('model.bin', 'rb') as f_in:
    dv, scaler, model = pickle.load(f_in)

app = Flask('credit-card-fraud')


@app.route('/predict', methods=['POST'])
def predict():
    transaction = request.get_json()
    X = dv.transform([transaction])
    X = scaler.transform(X)
    y_pred = model.predict_proba(X)[0, 1]
    fraud = y_pred >= threshold
    result = {
        'fraud_probability': float(y_pred),
        'fraud': bool(fraud)
    }
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=9696)