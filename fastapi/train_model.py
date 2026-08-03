# train_model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

# Đọc dữ liệu
df = pd.read_csv('../data/creditcard.csv')

# Tách features (V1 đến V28, Amount) và label (Class)
X = df.drop(['Time', 'Class'], axis=1)
y = df['Class']

# Scale dữ liệu (chuẩn hóa)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Chia train/test
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

# Huấn luyện mô hình (cân bằng weight để xử lý imbalance)
model = RandomForestClassifier(
    n_estimators=100,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)

# Lưu model và scaler
os.makedirs('models', exist_ok=True)
joblib.dump(model, 'models/model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
joblib.dump(X.columns.tolist(), 'models/feature_names.pkl')

print(f"✅ Model trained! Accuracy: {model.score(X_test, y_test):.4f}")
print(f"✅ Feature count: {len(X.columns)}")