import pandas as pd
import joblib

model = joblib.load('models/model.pkl')
scaler = joblib.load('models/scaler.pkl')

df = pd.read_csv('../data/creditcard.csv')
X = df.drop(['Time', 'Class'], axis=1)
sample = X.iloc[0:1]  # dòng đầu tiên (là fraud trong dataset này)

sample_scaled = scaler.transform(sample)
pred = model.predict(sample_scaled)[0]
prob = model.predict_proba(sample_scaled)[0][1]

print(f"First row (fraud) - Prediction: {pred}, Probability: {prob:.6f}")

# Thử với một dòng normal (dòng không fraud)
sample_normal = X.iloc[100:101]
sample_normal_scaled = scaler.transform(sample_normal)
pred_n = model.predict(sample_normal_scaled)[0]
prob_n = model.predict_proba(sample_normal_scaled)[0][1]
print(f"Normal row - Prediction: {pred_n}, Probability: {prob_n:.6f}")