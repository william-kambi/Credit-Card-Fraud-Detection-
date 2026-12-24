import requests
import random, json, sys

# Environment check
if len(sys.argv) > 1 and sys.argv[1] == "local":
    host = "127.0.0.1:9696"
else:
    
    host = 'fraud-serving-env.eba-xxxxxxxx.eu-west-1.elasticbeanstalk.com'
url = "http://127.0.0.1:9696/predict"
print(f"Using endpoint {url}\n")

# Transaction 
transactions = [
    {
        'amount_usd': 235.87,
        'merchant_category': 'travel',
        'card_type': 'amex',
        'auth_method': 'otp',
        'channel': 'online',
        'device_type': 'iphone',
        'is_foreign_transaction': 0,
        'hours_since_last_txn': 10.5,
        'txn_count_last_24h': 1,
        'distance_from_home_km': 15.26,
        'card_age_months': 44,
        'customer_age': 27,
        'account_balance_usd': 1723.83,
        'is_new_merchant': 0,
        'used_vpn': 1,
        'ip_country_mismatch': 0,
        'billing_shipping_mismatch': 0,
        'cvv_retry_count': 0,
        'velocity_score': 19.2,
        'time_of_day_hour': 21,
        'day_of_week': 0,
        'is_ai_generated_scam_attempt': 0,
        'merchant_risk_score': 20.1,
        'prior_disputes': 1
    },
    {
        'amount_usd': 950.0,
        'merchant_category': 'crypto_exchange',
        'card_type': 'visa',
        'auth_method': 'no_authentication',
        'channel': 'online',
        'device_type': 'windows_pc',
        'is_foreign_transaction': 1,
        'hours_since_last_txn': 0.2,
        'txn_count_last_24h': 9,
        'distance_from_home_km': 150.0,
        'card_age_months': 6,
        'customer_age': 30,
        'account_balance_usd': 800.0,
        'is_new_merchant': 1,
        'used_vpn': 1,
        'ip_country_mismatch': 1,
        'billing_shipping_mismatch': 1,
        'cvv_retry_count': 3,
        'velocity_score': 60.0,
        'time_of_day_hour': 3,
        'day_of_week': 6,
        'is_ai_generated_scam_attempt': 1,
        'merchant_risk_score': 85.0,
        'prior_disputes': 2
    }
]
# request prediction
try:
    selected_transaction = random.choice(transactions)
    response = requests.post(url, json=selected_transaction)
    response.raise_for_status()  # HTTP errors management
    print(f"Transaction: {selected_transaction}")
    print(f"Prediction: {response.json()}")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")