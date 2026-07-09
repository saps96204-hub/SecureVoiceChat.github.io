# ⚡ Quick Start - Secure Voice Chat

Hướng dẫn bắt đầu nhanh 3 bước.

## 🔧 Bước 1: Chuẩn Bị (Lần Đầu)

### A. Tạo RSA Keys

```bash
python generate_keys.py
```

✅ Tạo ra 4 file keys trong thư mục `Keys/`

### B. Cài Dependencies

**Option 1: Windows Batch (Dễ nhất)**
```bash
run_server.bat
```

**Option 2: Windows PowerShell**
```bash
powershell -ExecutionPolicy Bypass -File run_server.ps1
```

**Option 3: Terminal**
```bash
pip install -r requirements.txt
```

---

## 🌐 Bước 2: Chạy Web Server

```bash
python server.py
```

Bạn sẽ thấy:
```
🚀 Server chạy tại http://localhost:5001
```

Mở browser: **http://localhost:5001**

---

## ⚙️ Bước 3: Cấu Hình & Chạy

### 3.1 Cập Nhật IP Receiver

Nếu chạy 2 máy khác nhau:

1. Mở `sender.py` (dùng editor)
2. Tìm dòng: `RECEIVER_IP = "26.40.92.172"`
3. Thay bằng IP thực tế (ví dụ: `"192.168.1.100"`)
4. Lưu file

💡 **Tìm IP receiver:**
```bash
ipconfig
```
Tìm "IPv4 Address" của máy receiver

### 3.2 Chạy Ứng Dụng

Trên browser (http://localhost:5001):

1. ✅ Nhấn **"▶ Chạy Receiver"** (bạn sẽ thấy cửa sổ Tkinter mở)
2. ✅ Nhấn **"▶ Chạy Sender"** (cửa sổ Sender mở)
3. ✅ Trạng thái sẽ chuyển thành **"🟢 Chạy"**

---

## 📝 Sử Dụng

### Gửi Tin Nhắn Âm Thanh

1. Cửa sổ **Sender** sẽ mở
2. Nhấn **"Chọn File Âm Thanh"** → Chọn file `.wav` hoặc `.mp3`
3. Nhấn **"Mã Hóa & Gửi"**
4. Cửa sổ **Receiver** tự động nhận, giải mã & phát âm thanh

### Dừng Ứng Dụng

Trên browser:
- **"⏹ Dừng Receiver"** - Tắt receiver
- **"⏹ Dừng Sender"** - Tắt sender

---

## 🔐 Bảo Mật - Các Lớp Mã Hóa

| Lớp | Công Nghệ | Mục Đích |
|-----|-----------|---------|
| **1** | AES-256-GCM | Mã hóa âm thanh |
| **2** | RSA 2048-bit | Bảo vệ khóa AES |
| **3** | HMAC-SHA256 | Xác thực metadata |
| **Bonus** | Replay Detection | Phát hiện tin cũ |

---

## 🐛 Khắc Phục Lỗi

### ❌ "Không thể kết nối" / "Connection refused"

**Kiểm tra:**
```bash
# Máy receiver - IP là gì?
ipconfig

# Firewall - Port 5000 mở chưa?
netstat -ano | findstr :5000
```

**Sửa:**
- Cập nhật `RECEIVER_IP` trong `sender.py` với IP đúng
- Cho phép port 5000 trong firewall

### ❌ "Port 5001 đang sử dụng"

```powershell
# Tìm process dùng port 5001
netstat -ano | findstr :5001

# Kill process (thay <PID> bằng số PID)
taskkill /PID <PID> /F
```

### ❌ "Module 'flask' not found"

```bash
pip install flask==2.3.2
# hoặc
pip install -r requirements.txt
```

### ❌ "Keys không tìm thấy"

```bash
# Tạo lại keys
python generate_keys.py
```

---

## 📂 Cấu Trúc File

```
SecureVoiceChat/
├── run_server.bat          ✅ Chạy trên Windows
├── run_server.ps1          ✅ Chạy trên Windows (PowerShell)
├── server.py               🔧 Flask backend
├── sender.py               📤 Gửi tin nhắn
├── receiver.py             📥 Nhận tin nhắn
├── generate_keys.py        🔑 Tạo keys
├── templates/
│   └── index.html          🌐 Web dashboard
├── Keys/                   🔐 RSA keys
├── encrypted/              📦 File mã hóa (tạo tự động)
└── logs.txt                📋 Lịch sử

```

---

## 💡 Mẹo

- **Localhost (1 máy):** IP = `127.0.0.1` hoặc `localhost`
- **Mạng cục bộ (2 máy):** Dùng IP LAN (192.168.x.x hoặc 10.x.x.x)
- **Qua Internet:** Cần cấu hình port forwarding / VPN

---

## 🚀 Chạy Lần Sau

```bash
# Terminal hoặc CMD
python server.py

# Hoặc double-click
run_server.bat
```

Truy cập: **http://localhost:5001**

---

**Enjoy! 🎉**
