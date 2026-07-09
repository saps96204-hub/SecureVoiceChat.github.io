# 🔐 Secure Voice Chat - Web Dashboard

Giao diện web để quản lý và chạy ứng dụng Sender & Receiver.

## 📋 Yêu Cầu

- Python 3.9+
- Các thư viện trong `requirements.txt`

## 🚀 Cách Chạy

### 1. Cài đặt Dependencies

```bash
pip install -r requirements.txt
```

### 2. Chạy Server Flask

```bash
python server.py
```

Server sẽ chạy tại: **http://localhost:5001**

### 3. Mở Trình Duyệt

Vào đường dẫn: `http://localhost:5001`

### 4. Sử Dụng Giao Diện

- **Bước 1:** Cấu hình IP receiver trong `sender.py`
  ```python
  RECEIVER_IP = "your.receiver.ip"  # Thay bằng IP thực tế
  PORT = 5000
  ```

- **Bước 2:** Nhấn **"Chạy Receiver"** trước (để lắng nghe kết nối)

- **Bước 3:** Nhấn **"Chạy Sender"** (mở ứng dụng gửi)

- **Bước 4:** Chọn file âm thanh trong Sender GUI, nhấn gửi

- **Bước 5:** Receiver tự động nhận và phát âm thanh

## 📁 Cấu Trúc Thư Mục

```
SecureVoiceChat/
├── server.py                 # Flask server
├── sender.py                 # Ứng dụng gửi
├── receiver.py               # Ứng dụng nhận
├── generate_keys.py          # Tạo RSA keys
├── requirements.txt          # Dependencies
├── templates/
│   └── index.html           # Giao diện web
├── Keys/                     # Thư mục RSA keys
├── encrypted/                # File mã hóa
└── logs.txt                  # Lịch sử
```

## 🔑 Tạo Keys (Lần Đầu)

```bash
python generate_keys.py
```

Sẽ tạo ra:
- `Keys/sender_private.pem`
- `Keys/sender_public.pem`
- `Keys/receiver_private.pem`
- `Keys/receiver_public.pem`

## 🌐 API Endpoints

Flask server cung cấp các endpoint API:

- `GET /` - Trả về giao diện HTML
- `GET /api/status` - Kiểm tra trạng thái sender & receiver
- `POST /api/start-sender` - Chạy sender
- `POST /api/stop-sender` - Dừng sender
- `POST /api/start-receiver` - Chạy receiver
- `POST /api/stop-receiver` - Dừng receiver

## 🛡️ Bảo Mật

- **AES-GCM 256-bit:** Mã hóa âm thanh
- **RSA 2048-bit:** Trao đổi khóa
- **HMAC SHA-256:** Xác thực metadata
- **Phát hiện Replay:** Kiểm tra voice_id
- **TTL:** Tin nhắn hết hạn sau 5 phút

## ⚠️ Lưu Ý

1. **Port:** Server chạy trên port 5001, sender/receiver dùng port 5000
2. **IP:** Cập nhật `RECEIVER_IP` trong `sender.py` trước khi chạy
3. **Firewall:** Cho phép port 5000 trong firewall
4. **Keys:** Cả 2 máy cần phải có cùng keys

## 🐛 Khắc Phục Lỗi

### "Không thể kết nối"
- Kiểm tra IP receiver đúng chưa
- Kiểm tra receiver có đang chạy không
- Kiểm tra firewall

### "Port đang sử dụng"
- Dùng port khác hoặc kill process cũ
- ```powershell
  netstat -ano | findstr :5001
  taskkill /PID <PID> /F
  ```

### "Keys không tìm thấy"
- Chạy `python generate_keys.py` để tạo keys
- Hoặc sao chép keys từ máy khác

## 📞 Hỗ Trợ

Kiểm tra `logs.txt` để xem lịch sử hoạt động.

---

**🔐 Secure Voice Chat © 2026**
