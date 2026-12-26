# Credit Card Fraud Detection

![credit card fraud detection](./Images/Credit%20Card%20Fraud%20Detection%20.png)

## Table of Contents
1. [Problem Description](#problem-description)
2. [Data Processing](#data-processing)
3. [Model Training](#model-training)
4. [Deployment](#deployment)
5. [Testing the Service](#testing-the-service)
6. [Dependencies and Environment Setup](#dependencies-and-environment-setup)
7. [Containerization](#containerization)
8. [Cloud Deployment](#cloud-deployment)
9. [Options for Reproducers](#options-for-reproducers)
10. [Illustrated Steps for AWS Elastic Beanstalk Deployment](#illustrated-steps-for-aws-elastic-beanstalk-deployment)
11. [Reproducibility](#reproducibility)
12. [Limitations](#limitations)

---

## Problem Description

Card fraud costs banks, merchants and customers billions every year, and fraudsters keep changing their tactics (VPNs, mismatched billing and shipping details, even AI-generated scams). Blocking every suspicious payment is not an option either, because each false alarm declines a legitimate customer.

This project predicts the **probability that a card transaction is fraudulent**, so a payment system can approve it, challenge it (for example with a one-time password) or block it in real time. The model is deployed as a web service (Flask, Docker, AWS Elastic Beanstalk).

## Data Processing

The data comes from the Kaggle dataset [Credit Card Fraud Detection 2026](https://www.kaggle.com/datasets/uditjain13/credit-card-fraud-detection-2026): 20,000 transactions, 26 columns, no missing values. Only **1.7%** of the transactions are fraudulent (339 cases), so the classes are heavily imbalanced and accuracy would be a misleading metric.

> **Note:** according to the dataset card, the data is **fully synthetic** (generated for machine-learning practice) and is not derived from any real cardholder, bank or transaction.

The dataset includes:
- **Features**: transaction details (amount, merchant category, channel, authentication method, time of day), card and customer details (card type and age, customer age, account balance), and behavioural and risk signals (velocity score, VPN use, IP/country mismatch, billing/shipping mismatch, CVV retries, merchant risk score, AI-generated scam flag).
- **Target**: `is_fraud`, a binary variable (1 = fraudulent, 0 = legitimate).

Steps carried out in `notebook.ipynb`:
- Exploratory Data Analysis (**EDA**): missing values, target imbalance, distributions, correlations.
- Feature importance analysis: fraud rate and risk ratio per category, mutual information, correlation with the target.
- Preprocessing: the row identifier is dropped, categorical values are cleaned, boolean flags are converted to 0/1, **one-hot encoding** (`DictVectorizer`) is applied to the categorical features, and the features are **standardised** for the logistic regression.
- A **stratified** 60/20/20 train/validation/test split, so each part keeps the same fraud rate.

Main findings from the EDA:
- The riskiest signals are the **AI-scam flag** (a small group), **billing/shipping mismatch**, **IP/country mismatch** and **foreign transactions**; **VPN use** and **new merchants** are also above average.
- **Crypto exchanges** and **gift cards** are the riskiest merchant categories, **no authentication** is risky, and **biometric** authentication is the safest.
- `channel`, `card_type` and `device_type` carry little signal.
- No single numerical feature is strongly correlated with fraud: the signal is spread over many weak features.

## Model Training

The following models were trained and tuned on the validation set:
- Logistic Regression.
- Decision Tree.
- Ensemble Models (Random Forest, XGBoost).

Because fraud is rare, models are compared with **ROC AUC** and **PR AUC** (average precision), not accuracy.

| Model | Tuned parameters | Validation ROC AUC |
|---|---|---|
| Logistic Regression | `C = 0.01` (standardised features) | ~0.95 |
| XGBoost | `eta = 0.1`, `max_depth = 2`, `min_child_weight = 1`, 104 rounds | ~0.94 |
| Random Forest | `n_estimators = 100`, `max_depth = 7`, `min_samples_leaf = 5` | ~0.92 |
| Decision Tree | `max_depth = 10`, `min_samples_leaf = 100` | ~0.87 |

**Final model: logistic regression.** It has the highest validation AUC, XGBoost is very close behind (the gap is within the noise of a validation set with only about 70 fraud cases), and it is the simplest model to serve and explain. It is retrained on the full training set (train + validation) and evaluated once on the untouched test set:

| Metric | Test set |
|---|---|
| ROC AUC | 0.943 |
| PR AUC | 0.410 (a random model would score about 0.017) |

The service returns a fraud probability and a decision (`fraud`). The decision threshold is set at the top of `predict.py` (`threshold = 0.1`). With only 1.7% fraud, the usual 0.5 cut-off flags almost nothing, so a lower threshold is used. The right value is a business choice that depends on the cost of a missed fraud against the cost of a false alarm.

## Deployment

The model is deployed using Flask (`predict.py`), providing a REST API to submit a transaction and receive a prediction. `train.py` trains the final model and saves the encoder, the scaler and the model together in `model.bin`.

Example response from `POST /predict`:
```json
{
  "fraud": false,
  "fraud_probability": 0.0018794553873463698
}
```

The request body is a JSON object with the 24 transaction fields (see `predict-test.py` for two complete examples).

### Testing the Service

1. Clone this repository:
   ```bash
   git clone https://github.com/william-kambi/Credit-Card-Fraud-Detection-.git
   cd Credit-Card-Fraud-Detection-
   ```
2. Install dependencies using uv:
   ```bash
   uv sync
   ```
3. Run the Flask service:
   ```bash
   uv run python predict.py
   ```
4. Send a POST request to the `/predict` endpoint with a JSON payload containing the transaction features:
- For testing **locally**, use:
   ```bash
   uv run python predict-test.py local
   ```
- For testing with the deployed **AWS environment**, first put the environment address in the `host` variable of `predict-test.py`, then run:
   ```bash
   uv run python predict-test.py
   ```
**Recommendation**: Run the testing command multiple times, since one of two example transactions (a legitimate purchase and a suspicious one) is selected at random. This increases the likelihood of observing both results (fraud and no fraud).

## Dependencies and Environment Setup

- Use `uv` to manage the environment (Python 3.11, pinned in `.python-version`):
  ```bash
  uv sync
  ```

- Key files:
  - `pyproject.toml` and `uv.lock`: dependency list and exact versions (scikit-learn is pinned, because the model is stored as a pickle).
  - `Dockerfile`: for containerization.
  - `train.py`: trains the final model and writes `model.bin`.
  - `predict.py`: the Flask prediction service.
  - `predict-test.py`: sends example transactions to the service.
  - `notebook.ipynb`: EDA, model selection and tuning.

## Containerization

A Docker image has been built to simplify deployment. It installs the locked dependencies with uv and serves the model with gunicorn. Steps to build and run:
```bash
docker build -t fraud-detection .
docker run -it --rm -p 9696:9696 fraud-detection
```
Then, in another terminal:
```bash
uv run python predict-test.py local
```

## Cloud Deployment

The service has been deployed on AWS Elastic Beanstalk (region `eu-north-1`) and tested with the same script, pointing at the environment address:
   ```bash
   uv run python predict-test.py
   ```
### Options for Reproducers
If you would like to test the deployment:

1. Create your own AWS Elastic Beanstalk environment using the commands below (the `Dockerfile` is all that Elastic Beanstalk needs).
2. Alternatively, contact me on [LinkedIn](https://www.linkedin.com/in/william-kambi/) so I can relaunch the AWS environment for testing purposes. The environment was running when the screenshots below were taken and has since been terminated to avoid costs.

### Illustrated Steps for AWS Elastic Beanstalk Deployment
1. Elastic Beanstalk initialisation
   ```bash
   eb init -p docker -r eu-north-1 fraud-detection
   ```
2. Elastic Beanstalk cloud deployment
   - EB create cloud environment
   ```bash
   eb create fraud-serving-env --single
   ```
   ![EB create cloud environment](Images/AWS_EB_create_info_cloud.png)
   - EB cloud environment status (`eb status`: Ready and Green)

   ![EB cloud environment status](Images/AWS_EB_status.png)
3. Local & cloud testing
   - Local Testing
   ```bash
   uv run python predict-test.py local
   ```
   ![Local testing](Images/AWS_EB_local_testing.png)
   - Cloud AWS EB Testing (after setting `host` to the address shown by `eb status`)
   ```bash
   uv run python predict-test.py
   ```
   ![Cloud testing](Images/AWS_EB_testing_cloud.png)
   - EB cloud environment terminating
   ```bash
   eb terminate fraud-serving-env
   ```
   ![EB cloud environment terminating](Images/AWS_EB_termination.png)

## Reproducibility

To reproduce this project:
1. Download the dataset from [Kaggle](https://www.kaggle.com/datasets/uditjain13/credit-card-fraud-detection-2026) or directly from the repository (`credit_card_fraud_2026.csv`).
2. Explore the data and the model selection using the `notebook.ipynb` file.
3. Train the model using:
   ```bash
   uv run python train.py
   ```
   This reproduces the test results above (ROC AUC 0.943, PR AUC 0.410) and writes `model.bin`. All random seeds are fixed (25) and the dependency versions are locked.
4. Follow the deployment instructions.

## Limitations
- **Few fraud cases.** There are 339 frauds in total and about 70 in the validation and test sets, so the metrics carry a few points of uncertainty.
- **No timestamp.** Real fraud systems are validated over time (train on the past, test on the future) because fraud patterns drift. This dataset only has the hour and the day of the week, so a stratified random split was used.
- **Decision threshold.** The cut-off in `predict.py` should be chosen with the real cost of a missed fraud and of a false alarm.