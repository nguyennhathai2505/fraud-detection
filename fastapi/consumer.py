"""
FastAPI Consumer - Hybrid Model + SHAP Explanations
"""

import json
import logging
import os
import time
import numpy as np
import pika
import pymysql
import joblib
import torch
import torch.nn as nn
import shap

# ============================
# Configuration
# ============================
class Config:
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.getenv('DB_PORT', '3306'))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'root')
    DB_DATABASE = os.getenv('DB_DATABASE', 'fraud_detection')
    DB_CHARSET = 'utf8mb4'

    RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', '127.0.0.1')
    RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', '5672'))
    RABBITMQ_VHOST = os.getenv('RABBITMQ_VHOST', '/')
    RABBITMQ_USER = os.getenv('RABBITMQ_USER', 'guest')
    RABBITMQ_PASSWORD = os.getenv('RABBITMQ_PASSWORD', 'guest')
    RABBITMQ_HEARTBEAT = int(os.getenv('RABBITMQ_HEARTBEAT', '60'))

    SCORING_QUEUE = os.getenv('SCORING_QUEUE', 'scoring_queue')
    ALERT_QUEUE = os.getenv('ALERT_QUEUE', 'alert_queue')

    MODEL_PATH = os.getenv('MODEL_PATH', 'models/xgboost_model.pkl')
    SCALER_PATH = os.getenv('SCALER_PATH', 'models/scaler.pkl')
    AUTOENCODER_PATH = os.getenv('AUTOENCODER_PATH', 'models/autoencoder.pth')
    NORM_PATH = os.getenv('NORM_PATH', 'models/mse_normalization.npy')

    ALERT_THRESHOLD = float(os.getenv('ALERT_THRESHOLD', '0.7'))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # Trọng số kết hợp
    ALPHA = float(os.getenv('ALPHA', '0.7'))  # trọng số cho XGBoost


logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_db_connection():
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_DATABASE,
        charset=Config.DB_CHARSET,
        autocommit=False
    )


# ============================
# Load models
# ============================
class Autoencoder(nn.Module):
    def __init__(self, input_dim, encoding_dim=8):  # đổi thành 8
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 32),
            nn.ReLU(),
            nn.Linear(32, encoding_dim)
        )
        self.decoder = nn.Sequential(
            nn.Linear(encoding_dim, 32),
            nn.ReLU(),
            nn.Linear(32, input_dim)
        )

    def forward(self, x):
        return self.decoder(self.encoder(x))


def load_models():
    model_xgb = joblib.load(Config.MODEL_PATH)
    scaler = joblib.load(Config.SCALER_PATH)

    # Autoencoder
    input_dim = 29  # số features
    autoencoder = Autoencoder(input_dim, encoding_dim=8)
    autoencoder.load_state_dict(torch.load(Config.AUTOENCODER_PATH, map_location=torch.device('cpu')))
    autoencoder.eval()

    # Normalization cho MSE
    norm_data = np.load(Config.NORM_PATH, allow_pickle=True).item()
    mse_min, mse_max = norm_data['min'], norm_data['max']

    # SHAP explainer
    explainer = shap.TreeExplainer(model_xgb)

    return model_xgb, scaler, autoencoder, explainer, mse_min, mse_max


model_xgb, scaler, autoencoder, explainer, mse_min, mse_max = load_models()
logger.info("All models loaded successfully.")


# ============================
# Alert Producer
# ============================
def send_alert(transaction_id, fraud_score, prediction):
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=Config.RABBITMQ_HOST,
                port=Config.RABBITMQ_PORT,
                virtual_host=Config.RABBITMQ_VHOST,
                credentials=pika.PlainCredentials(Config.RABBITMQ_USER, Config.RABBITMQ_PASSWORD),
                heartbeat=Config.RABBITMQ_HEARTBEAT
            )
        )
        channel = connection.channel()
        channel.queue_declare(queue=Config.ALERT_QUEUE, durable=True)

        message = json.dumps({
            'transaction_id': transaction_id,
            'score': float(fraud_score),
            'prediction': int(prediction)
        })
        channel.basic_publish(
            exchange='',
            routing_key=Config.ALERT_QUEUE,
            body=message,
            properties=pika.BasicProperties(delivery_mode=2)
        )
        connection.close()
        logger.info(f"Alert sent for transaction {transaction_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to send alert: {e}")
        return False


# ============================
# Transaction Processor
# ============================
def process_transaction(transaction_id):
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT features FROM transactions WHERE id = %s", (transaction_id,))
            row = cursor.fetchone()
            if not row:
                logger.error(f"Transaction {transaction_id} not found")
                return False

            features = json.loads(row[0])
            X = np.array(features).reshape(1, -1)
            X_scaled = scaler.transform(X)

            # --- XGBoost ---
            prob_xgb = model_xgb.predict_proba(X_scaled)[0][1]

            # --- Autoencoder ---
            X_tensor = torch.tensor(X_scaled, dtype=torch.float32)
            with torch.no_grad():
                recon = autoencoder(X_tensor)
                mse = torch.mean((recon - X_tensor) ** 2, dim=1).numpy()[0]
            mse_norm = (mse - mse_min) / (mse_max - mse_min) if mse_max > mse_min else 0.0

            # --- Kết hợp điểm ---
            fraud_score = Config.ALPHA * prob_xgb + (1 - Config.ALPHA) * mse_norm
            prediction = 1 if fraud_score > Config.ALERT_THRESHOLD else 0

            # --- SHAP Explanation ---
            shap_values = explainer.shap_values(X_scaled)
            if isinstance(shap_values, list):
                shap_class1 = [float(v) for v in shap_values[1][0]]   # chuyển sang float Python
                base_value = float(explainer.expected_value[1])
            else:
                shap_class1 = [float(v) for v in shap_values[0]]
                base_value = float(explainer.expected_value)

            explanation_json = {
                'shap_values': shap_class1,
                'base_value': base_value,
                'features': [float(f) for f in features],  # chuyển hết sang float
                'prob_xgb': float(prob_xgb),
                'mse_norm': float(mse_norm),
                'fraud_score': float(fraud_score)
}

            # --- Update DB ---
            cursor.execute("""
                UPDATE transactions
                SET is_fraud = %s,
                    fraud_probability = %s,
                    explanation = %s,
                    queue_status = 'completed',
                    processed_at = NOW()
                WHERE id = %s
            """, (prediction, fraud_score, json.dumps(explanation_json), transaction_id))
            conn.commit()

            logger.info(f"Transaction {transaction_id} processed: score={fraud_score:.4f}")

            # --- Gửi alert nếu vượt ngưỡng ---
            if fraud_score >= Config.ALERT_THRESHOLD:
                send_alert(transaction_id, fraud_score, prediction)

            return True

    except Exception as e:
        logger.error(f"Error processing {transaction_id}: {e}", exc_info=True)
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()


# ============================
# RabbitMQ Callback
# ============================
def callback(ch, method, properties, body):
    try:
        data = json.loads(body)
        transaction_id = data['transaction_id']
        logger.info(f"Received transaction {transaction_id}")
        success = process_transaction(transaction_id)
        if success:
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    except Exception as e:
        logger.error(f"Callback error: {e}", exc_info=True)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


# ============================
# Main consumer loop
# ============================
def run_consumer():
    while True:
        try:
            logger.info(f"Connecting to RabbitMQ at {Config.RABBITMQ_HOST}:{Config.RABBITMQ_PORT}...")
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=Config.RABBITMQ_HOST,
                    port=Config.RABBITMQ_PORT,
                    virtual_host=Config.RABBITMQ_VHOST,
                    credentials=pika.PlainCredentials(Config.RABBITMQ_USER, Config.RABBITMQ_PASSWORD),
                    heartbeat=Config.RABBITMQ_HEARTBEAT,
                    connection_attempts=3,
                    retry_delay=2
                )
            )
            channel = connection.channel()
            channel.queue_declare(queue=Config.SCORING_QUEUE, durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=Config.SCORING_QUEUE, on_message_callback=callback)
            logger.info("Waiting for messages. Press CTRL+C to exit.")
            channel.start_consuming()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            break
        except Exception as e:
            logger.error(f"Connection error: {e}. Reconnecting in 5s...")
            time.sleep(5)


if __name__ == '__main__':
    run_consumer()