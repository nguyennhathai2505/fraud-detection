# train_model.py - cập nhật
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, roc_auc_score
import joblib
import os

print("Đang tải dữ liệu...")
df = pd.read_csv('../data/creditcard.csv')
print(f"Shape: {df.shape}")
print(f"Phân phối class:\n{df['Class'].value_counts()}")

# Tách features và label
X = df.drop(['Time', 'Class'], axis=1)
y = df['Class']

# Chuẩn hóa
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Chia train/test (giữ nguyên tỷ lệ fraud)
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Train size: {len(X_train)}, Test size: {len(X_test)}")
print(f"Fraud trong train: {sum(y_train)}, Fraud trong test: {sum(y_test)}")

# Huấn luyện XGBoost (cần cài: pip install xgboost)
try:
    import xgboost as xgb
    model = xgb.XGBClassifier(
        scale_pos_weight=sum(y_train==0)/sum(y_train==1),  # cân bằng
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42
    )
    model.fit(X_train, y_train)
    print("Đã train XGBoost thành công.")
except ImportError:
    print("XGBoost chưa cài, dùng RandomForest...")
    from sklearn.ensemble import RandomForestClassifier
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    print("Đã train RandomForest thành công.")

# Đánh giá
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]
print("\n--- Evaluation ---")
print(f"Accuracy: {model.score(X_test, y_test):.4f}")
print(f"AUC-ROC: {roc_auc_score(y_test, y_proba):.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Normal', 'Fraud']))

# Kiểm tra một vài mẫu
sample_fraud = X_test[y_test == 1][0:1]
prob_fraud = model.predict_proba(sample_fraud)[0][1]
print(f"\nXác suất fraud của một mẫu fraud: {prob_fraud:.6f}")

# Lưu model và scaler
os.makedirs('models', exist_ok=True)
joblib.dump(model, 'models/model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
print("Đã lưu model và scaler vào thư mục models.")