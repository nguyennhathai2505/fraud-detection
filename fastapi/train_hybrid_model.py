import pandas as pd
import numpy as np
import joblib
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import os
import pymysql
import json
from datetime import datetime

# ==========================
# 1. Load và chuẩn bị dữ liệu
# ==========================
print("Loading data...")
df = pd.read_csv('../data/creditcard.csv')
X = df.drop(['Time', 'Class'], axis=1)
y = df['Class']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"Train: {X_train.shape}, Test: {X_test.shape}")

# ==========================
# 2. Huấn luyện XGBoost
# ==========================
print("Training XGBoost...")
model_xgb = xgb.XGBClassifier(
    scale_pos_weight=sum(y_train==0)/sum(y_train==1),
    n_estimators=200,
    max_depth=8,
    learning_rate=0.05,
    random_state=42
)
model_xgb.fit(X_train_scaled, y_train)
xgb_score = model_xgb.score(X_test_scaled, y_test)
print(f"XGBoost accuracy: {xgb_score:.4f}")

# ==========================
# 3. Huấn luyện Autoencoder (PyTorch)
# ==========================
class Autoencoder(nn.Module):
    def __init__(self, input_dim, encoding_dim=10):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, encoding_dim)
        )
        self.decoder = nn.Sequential(
            nn.Linear(encoding_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 64),
            nn.ReLU(),
            nn.Linear(64, input_dim)
        )

    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded

# Chỉ train trên dữ liệu normal (class 0)
X_train_normal = X_train_scaled[y_train == 0]
X_train_tensor = torch.tensor(X_train_normal, dtype=torch.float32)

input_dim = X_train_scaled.shape[1]
autoencoder = Autoencoder(input_dim, encoding_dim=10)
criterion = nn.MSELoss()
optimizer = optim.Adam(autoencoder.parameters(), lr=0.001)

epochs = 50
batch_size = 256
print("Training Autoencoder...")
for epoch in range(epochs):
    for i in range(0, len(X_train_tensor), batch_size):
        batch = X_train_tensor[i:i+batch_size]
        optimizer.zero_grad()
        outputs = autoencoder(batch)
        loss = criterion(outputs, batch)
        loss.backward()
        optimizer.step()
    if (epoch+1) % 10 == 0:
        print(f'Epoch {epoch+1}, Loss: {loss.item():.6f}')

# Tính reconstruction error trên tập test
X_test_tensor = torch.tensor(X_test_scaled, dtype=torch.float32)
with torch.no_grad():
    reconstructions = autoencoder(X_test_tensor)
    mse = torch.mean((reconstructions - X_test_tensor)**2, dim=1).numpy()
mse_min, mse_max = mse.min(), mse.max()
print(f"MSE range: [{mse_min:.4f}, {mse_max:.4f}]")

# ==========================
# 4. Lưu models
# ==========================
os.makedirs('models', exist_ok=True)
joblib.dump(model_xgb, 'models/xgboost_model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
torch.save(autoencoder.state_dict(), 'models/autoencoder.pth')
np.save('models/mse_normalization.npy', {'min': mse_min, 'max': mse_max})
print("Models saved successfully.")

# ==========================
# 5. Lưu metadata vào database (model versioning)
# ==========================
try:
    conn = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='root',      # thay bằng pass thật
        database='fraud_detection'
    )
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO model_versions 
        (name, version, file_path, type, accuracy, parameters, trained_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        'XGBoost_Autoencoder_Hybrid',
        '1.0',
        'models/xgboost_model.pkl',
        'hybrid',
        xgb_score,
        json.dumps({'alpha': 0.7, 'encoding_dim': 10, 'epochs': epochs}),
        datetime.now()
    ))
    conn.commit()
    conn.close()
    print("Model metadata saved to database.")
except Exception as e:
    print(f"Could not save to DB: {e}")