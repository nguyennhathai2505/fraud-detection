# 🚀 Fraud Detection System – Real-time AI Transaction Monitoring

[![Laravel](https://img.shields.io/badge/Laravel-11.x-FF2D20?style=flat-square&logo=laravel)](https://laravel.com)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3.x-FF6600?style=flat-square&logo=rabbitmq)](https://rabbitmq.com)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-EE4C2C?style=flat-square&logo=pytorch)](https://pytorch.org)
[![XGBoost](https://img.shields.io/badge/XGBoost-1.7+-FF6F00?style=flat-square)](https://xgboost.readthedocs.io)

## 📋 Mục lục
- [Tổng quan](#-tổng-quan)
- [Tính năng chính](#-tính-năng-chính)
- [Kiến trúc hệ thống](#-kiến-trúc-hệ-thống)
- [Công nghệ sử dụng](#-công-nghệ-sử-dụng)
- [Yêu cầu hệ thống](#-yêu-cầu-hệ-thống)
- [Cài đặt & thiết lập](#-cài-đặt--thiết-lập)
- [Cấu hình](#-cấu-hình)
- [Chạy hệ thống](#-chạy-hệ-thống)
- [Kiểm thử pipeline](#-kiểm-thử-pipeline)
- [Tài liệu API](#-tài-liệu-api)
- [Dashboard & giám sát](#-dashboard--giám-sát)
- [Huấn luyện & tự động huấn luyện lại](#-huấn-luyện--tự-động-huấn-luyện-lại)
- [Cấu trúc dự án](#-cấu-trúc-dự-án)
- [Sơ đồ cơ sở dữ liệu](#-sơ-đồ-cơ-sở-dữ-liệu)
- [Xử lý sự cố](#-xử-lý-sự-cố)
- [Đóng góp](#-đóng-góp)
- [Giấy phép](#-giấy-phép)

---

## 📖 Tổng quan

**Fraud Detection System** là một nền tảng xử lý giao dịch tài chính theo thời gian thực, sử dụng kết hợp Machine Learning và Deep Learning để phát hiện gian lận. Hệ thống được thiết kế theo kiến trúc microservices với xử lý bất đồng bộ, có khả năng giải thích dự đoán (Explainable AI) nhằm hỗ trợ các chuyên viên phân tích đưa ra quyết định chính xác hơn.

**Bài toán**: Giao dịch gian lận thẻ tín dụng gây thiệt hại lớn cho ngân hàng và người dùng. Hệ thống này giải quyết bằng cách:
- Phát hiện gian lận trong thời gian thực ngay khi giao dịch được gửi lên.
- Sử dụng mô hình lai (XGBoost + Autoencoder) để đạt độ chính xác cao.
- Cung cấp lời giải thích cho từng dự đoán (SHAP), giúp analyst hiểu rõ lý do.
- Cho phép analyst phản hồi, tạo vòng lặp cải thiện mô hình liên tục.

---

## ⚡ Tính năng chính

### 1️⃣ Xử lý giao dịch thời gian thực
- Xử lý bất đồng bộ với hàng đợi RabbitMQ.
- API không bị chặn (non‑blocking), đáp ứng nhanh.
- Có thể mở rộng theo chiều ngang bằng cách thêm worker.

### 2️⃣ Pipeline ML/DL tiên tiến
- Mô hình lai: XGBoost (học có giám sát) kết hợp Autoencoder (học không giám sát).
- Sử dụng 29 đặc trưng từ bộ dữ liệu Credit Card Fraud Detection.
- Xử lý mất cân bằng dữ liệu (fraud chiếm < 1%) bằng class weighting.

### 3️⃣ Giải thích AI (Explainable AI – XAI)
- Tích hợp SHAP để hiển thị mức độ ảnh hưởng của từng đặc trưng.
- Trực quan hóa bằng biểu đồ trên dashboard.
- Analyst hiểu rõ nguyên nhân mỗi giao dịch bị gắn cờ.

### 4️⃣ Dashboard & Human‑in‑the‑loop
- Lọc, sắp xếp giao dịch theo mức rủi ro (cao/trung bình/thấp).
- Cho phép analyst gửi phản hồi (fraud/normal, kèm ghi chú).
- Cảnh báo thời gian thực qua WebSocket khi phát hiện giao dịch đáng ngờ.

### 5️⃣ Quản lý phiên bản mô hình & tự động huấn luyện lại
- Lưu trữ metadata mô hình trong cơ sở dữ liệu.
- Tự động huấn luyện lại hàng đêm với dữ liệu mới (bao gồm phản hồi của analyst).
- Worker tự động tải mô hình mới mà không cần dừng dịch vụ (qua Redis pub/sub).

---

## 🏗️ Kiến trúc hệ thống

Hệ thống bao gồm 4 thành phần chính:

1. **Laravel API Gateway**: nhận giao dịch từ client, lưu vào database, đẩy message vào hàng đợi `scoring_queue` của RabbitMQ. Đồng thời cung cấp giao diện dashboard, xử lý feedback và hiển thị giải thích.

2. **RabbitMQ Message Broker**: làm trung gian giao tiếp, gồm hai hàng đợi chính – `scoring_queue` (chứa yêu cầu dự đoán) và `alert_queue` (chứa cảnh báo gian lận).

3. **FastAPI ML Worker**: lắng nghe `scoring_queue`, lấy `transaction_id`, truy vấn database để lấy đặc trưng, chạy mô hình XGBoost + Autoencoder để tính điểm gian lận, tạo giải thích SHAP, cập nhật kết quả vào database, và nếu điểm vượt ngưỡng thì gửi message vào `alert_queue`.

4. **Laravel Alert Consumer**: lắng nghe `alert_queue`, tạo bản ghi Alert trong database và phát sự kiện WebSocket để cập nhật dashboard theo thời gian thực.

Ngoài ra, còn có Redis làm bộ nhớ đệm và pub/sub, và WebSocket server (Laravel WebSockets) để truyền thông tin real‑time đến trình duyệt.

---

## 🛠️ Công nghệ sử dụng

| Thành phần | Công nghệ | Phiên bản |
|------------|-----------|-----------|
| Web framework (Laravel) | Laravel | 11.x |
| Ngôn ngữ (PHP) | PHP | 8.2+ |
| Cơ sở dữ liệu | MySQL | 8.0 |
| Bộ đệm / pub/sub | Redis | 7.x |
| Message broker | RabbitMQ | 3.x |
| Web framework (Python) | FastAPI | 0.100+ |
| ML/DL | XGBoost, PyTorch, Scikit‑learn | 1.7+, 2.x, 1.3+ |
| Giải thích mô hình | SHAP | 0.44+ |
| WebSocket | Laravel WebSockets (Pusher) | latest |
| Frontend | Laravel Blade, Chart.js, Pusher.js | – |
| Container | Docker / Docker Compose | latest |

---

## 📋 Yêu cầu hệ thống

Trước khi cài đặt, hãy đảm bảo bạn đã có:

- ✅ PHP 8.2 trở lên (khuyến nghị [Laravel Herd](https://herd.laravel.com))
- ✅ Composer (trình quản lý gói PHP)
- ✅ Python 3.10 trở lên
- ✅ MySQL 8.0 trở lên
- ✅ Docker và Docker Compose (để chạy Redis và RabbitMQ)
- ✅ Node.js & npm (cho frontend WebSocket)
- ✅ Git (để clone và quản lý mã nguồn)

---

## 🔧 Cài đặt & thiết lập

### Bước 1: Clone dự án
```bash
git clone https://github.com/yourusername/fraud-detection-system.git
cd fraud-detection-system
``` 
### Bước 2: Cài đặt laravel Backend
cd laravel

#### cài đặt packages và tạo database
composer instal
- cp .env.example .env
- php artisan key:generate
- CREATE DATABASE fraud_detection CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
- php artisan migrate

#### cấu hình .env

- APP_NAME=FraudDetection
- APP_ENV=local
- APP_DEBUG=true
- APP_URL=http://127.0.0.1:8000

- DB_CONNECTION=mysql
- DB_HOST=127.0.0.1
- DB_PORT=3306
- DB_DATABASE=fraud_detection
- DB_USERNAME=root
- DB_PASSWORD=your_mysql_password

#### RabbitMQ Configuration
- QUEUE_CONNECTION=rabbitmq
- RABBITMQ_HOST=127.0.0.1
- RABBITMQ_PORT=5672
- RABBITMQ_VHOST=/
- RABBITMQ_LOGIN=guest
- RABBITMQ_PASSWORD=guest
- RABBITMQ_QUEUE=scoring_queue
- RABBITMQ_HEARTBEAT=60

#### Redis Configuration (cho caching & queue)
- REDIS_HOST=127.0.0.1
- REDIS_PASSWORD=null
- REDIS_PORT=6379

#### WebSocket Configuration (Laravel Echo + Pusher)
- PUSHER_APP_ID=local
- PUSHER_APP_KEY=local
- PUSHER_APP_SECRET=local
- PUSPER_HOST=127.0.0.1
- PUSHER_PORT=6001
- PUSHER_SCHEME=http
- PUSHER_APP_CLUSTER=mt1

- BROADCAST_DRIVER=pusher

### Bước 3: Cài đặt FastAPI ML Service


cd fastapi

- Tạo môi trường ảo Python
- python -m venv venv
- source venv/bin/activate  # Windows: venv\Scripts\activate

- Cài đặt các gói Python
pip install -r requirements.txt

### Bước 4: Tải dataset
- Tải bộ dữ liệu `Credit Card Fraud Detection` từ Kaggle và đặt file `creditcard.csv` vào thư mục data/ trong thư mục gốc dự án.
- mkdir data (Đặt file creditcard.csv vào thư mục data/)

### Bước 5: Chạy Docker (Redis & RabbitMQ)
-  Từ thư mục gốc dự án
- docker-compose up -d
- docker ps

### Bước 6: Huấn luyện mô hình ban đầu
- cd fastapi 
- python train_hybrid_model.py
#### Quán trình này sẽ:
* Huấn luyện XGBoost Classifier
* Huấn luyện Autoencoder (Pytorch)
* Lưu các model vào thứ muc `models/`
* Lưu meta data vào trong bảng `model_versions`