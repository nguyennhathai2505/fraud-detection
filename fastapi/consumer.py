"""
FastAPI Consumer for Fraud Detection
- Listens to scoring_queue, processes transactions, updates DB, sends alerts.
- Uses environment variables for configuration.
- Includes auto-reconnect, logging, and error handling.
"""

import json
import logging
import os
import time
from typing import Dict, Any, Optional

import pika
import pymysql
import joblib
import numpy as np


# ============================
# Configuration
# ============================
class Config:
    """Centralized configuration from environment variables."""
    
    # Database
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.getenv('DB_PORT', '3306'))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'root')
    DB_DATABASE = os.getenv('DB_DATABASE', 'fraud_detection')
    DB_CHARSET = 'utf8mb4'

    # RabbitMQ
    RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', '127.0.0.1')
    RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', '5672'))
    RABBITMQ_VHOST = os.getenv('RABBITMQ_VHOST', '/')
    RABBITMQ_USER = os.getenv('RABBITMQ_USER', 'guest')
    RABBITMQ_PASSWORD = os.getenv('RABBITMQ_PASSWORD', 'guest')
    RABBITMQ_HEARTBEAT = int(os.getenv('RABBITMQ_HEARTBEAT', '60'))

    # Queue names
    SCORING_QUEUE = os.getenv('SCORING_QUEUE', 'scoring_queue')
    ALERT_QUEUE = os.getenv('ALERT_QUEUE', 'alert_queue')

    # Model paths
    MODEL_PATH = os.getenv('MODEL_PATH', 'models/model.pkl')
    SCALER_PATH = os.getenv('SCALER_PATH', 'models/scaler.pkl')

    # Alert threshold
    ALERT_THRESHOLD = float(os.getenv('ALERT_THRESHOLD', '0.7'))

    # Log level
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')


# ============================
# Logging Setup
# ============================
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================
# Database Helpers
# ============================
def get_db_connection() -> pymysql.Connection:
    """Create a new database connection using configuration."""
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
# Model Loader
# ============================
def load_model_and_scaler():
    """Load ML model and scaler from disk."""
    try:
        model = joblib.load(Config.MODEL_PATH)
        scaler = joblib.load(Config.SCALER_PATH)
        logger.info(f"Model and scaler loaded from {Config.MODEL_PATH} and {Config.SCALER_PATH}")
        return model, scaler
    except Exception as e:
        logger.error(f"Failed to load model/scaler: {e}")
        raise


# ============================
# Alert Producer
# ============================
def send_alert(transaction_id: int, fraud_probability: float, prediction: int) -> bool:
    """
    Publish alert message to RabbitMQ alert_queue.
    Returns True if successful, False otherwise.
    """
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
            'score': float(fraud_probability),
            'prediction': int(prediction)
        })
        channel.basic_publish(
            exchange='',
            routing_key=Config.ALERT_QUEUE,
            body=message,
            properties=pika.BasicProperties(delivery_mode=2)  # persistent
        )
        connection.close()
        logger.info(f"Alert sent for transaction {transaction_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to send alert for transaction {transaction_id}: {e}")
        return False


# ============================
# Transaction Processor
# ============================
def process_transaction(transaction_id: int, model, scaler) -> bool:
    """
    Process a single transaction:
      - Fetch features from DB
      - Run prediction
      - Update DB with result
      - Send alert if probability exceeds threshold
    Returns True if processing succeeded, False otherwise.
    """
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # Fetch features
            cursor.execute("SELECT features FROM transactions WHERE id = %s", (transaction_id,))
            row = cursor.fetchone()
            if not row:
                logger.error(f"Transaction {transaction_id} not found")
                return False

            features_json = row[0]
            features = json.loads(features_json)

            # Predict
            X = np.array(features).reshape(1, -1)
            X_scaled = scaler.transform(X)
            pred = int(model.predict(X_scaled)[0])
            prob = float(model.predict_proba(X_scaled)[0][1])

            # Update DB
            cursor.execute("""
                UPDATE transactions
                SET is_fraud = %s, fraud_probability = %s,
                    queue_status = 'completed', processed_at = NOW()
                WHERE id = %s
            """, (pred, prob, transaction_id))
            conn.commit()

            logger.info(f"Transaction {transaction_id} processed: is_fraud={pred}, prob={prob:.4f}")

            # Send alert if needed
            if prob >= Config.ALERT_THRESHOLD:
                send_alert(transaction_id, prob, pred)

            return True

    except Exception as e:
        logger.error(f"Error processing transaction {transaction_id}: {e}", exc_info=True)
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()


# ============================
# RabbitMQ Callback
# ============================
def callback(ch, method, properties, body, model, scaler):
    """RabbitMQ callback for scoring_queue messages."""
    try:
        data = json.loads(body)
        transaction_id = data['transaction_id']
        logger.info(f"Received transaction {transaction_id} for scoring")
        success = process_transaction(transaction_id, model, scaler)
        if success:
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            # Negative acknowledge and requeue for retry
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON message: {body}. Error: {e}")
        ch.basic_ack(delivery_tag=method.delivery_tag)  # discard
    except Exception as e:
        logger.error(f"Unexpected callback error: {e}", exc_info=True)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


# ============================
# Main Consumer Loop
# ============================
def run_consumer():
    """Main loop with auto-reconnect."""
    model, scaler = load_model_and_scaler()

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
            channel.basic_consume(
                queue=Config.SCORING_QUEUE,
                on_message_callback=lambda ch, method, properties, body: callback(
                    ch, method, properties, body, model, scaler
                )
            )
            logger.info("Waiting for messages. Press CTRL+C to exit.")
            channel.start_consuming()

        except KeyboardInterrupt:
            logger.info("Shutting down consumer...")
            break
        except Exception as e:
            logger.error(f"Consumer connection error: {e}. Reconnecting in 5 seconds...")
            time.sleep(5)
            continue


if __name__ == '__main__':
    run_consumer()