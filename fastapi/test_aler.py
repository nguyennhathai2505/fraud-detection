import pika
import json

connection = pika.BlockingConnection(pika.ConnectionParameters('127.0.0.1'))
channel = connection.channel()
channel.queue_declare(queue='alert_queue', durable=True)

msg = {
    'transaction_id': 1,
    'score': 0.85,
    'prediction': 1
}
channel.basic_publish(
    exchange='',
    routing_key='alert_queue',
    body=json.dumps(msg),
    properties=pika.BasicProperties(delivery_mode=2)
)
connection.close()
print("Test message sent: " + json.dumps(msg))