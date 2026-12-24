import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.feature_extraction import DictVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

import pickle

# Parameters

C = 0.01
max_iter = 2000
seed = 25

# Data preparation

df = pd.read_csv("credit_card_fraud_2026.csv")

df = df.drop(columns='transaction_id')

categorical = ['merchant_category', 'card_type', 'auth_method', 'channel', 'device_type']

binary = ['is_foreign_transaction', 'is_new_merchant', 'used_vpn',
          'ip_country_mismatch', 'billing_shipping_mismatch',
          'is_ai_generated_scam_attempt']

numerical = ['amount_usd', 'hours_since_last_txn', 'txn_count_last_24h',
             'distance_from_home_km', 'card_age_months', 'customer_age',
             'account_balance_usd', 'cvv_retry_count', 'velocity_score',
             'time_of_day_hour', 'day_of_week', 'merchant_risk_score',
             'prior_disputes']

for col in categorical:
    df[col] = df[col].str.lower().str.replace(' ', '_')

df[binary] = df[binary].astype(int)

df.is_fraud = (df.is_fraud > 0).astype(int)

df_full_train, df_test = train_test_split(df, test_size=0.2, random_state=seed, stratify=df.is_fraud)
df_full_train = df_full_train.reset_index(drop=True)
df_test = df_test.reset_index(drop=True)

y_full_train = df_full_train.is_fraud.values
y_test = df_test.is_fraud.values

del df_full_train['is_fraud']
del df_test['is_fraud']

# Train logistic regression

dicts_full_train = df_full_train[categorical + binary + numerical].to_dict(orient='records')
dv = DictVectorizer(sparse=False)
X_full_train = dv.fit_transform(dicts_full_train)
dicts_test = df_test[categorical + binary + numerical].to_dict(orient='records')
X_test = dv.transform(dicts_test)

scaler = StandardScaler()
X_full_train = scaler.fit_transform(X_full_train)
X_test = scaler.transform(X_test)

model = LogisticRegression(C=C, max_iter=max_iter, random_state=seed)
model.fit(X_full_train, y_full_train)

# Evaluate the final model

y_pred = model.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, y_pred)
pr_auc = average_precision_score(y_test, y_pred)
print(f"Test AUC: {auc}")
print(f"Test PR AUC: {pr_auc}")

# Saving the model to pickle

with open('model.bin', 'wb') as f_out:
    pickle.dump((dv, scaler, model), f_out)

print("Model has been saved to 'model.bin'")