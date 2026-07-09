# SecureVoiceChat

Một ứng dụng gửi và nhận tin nhắn giọng nói được mã hóa an toàn sử dụng RSA, AES-GCM, HMAC và chữ ký số.

## 📋 Mô tả

SecureVoiceChat là một dự án Python bảo mật các tin nhắn giọng nói thông qua:
- **Mã hóa bất đối xứng (RSA 2048-bit)**: Để bảo vệ khóa AES
- **Mã hóa đối xứng (AES-256-GCM)**: Để mã hóa các tập tin âm thanh
- **HMAC**: Để xác thực tính toàn vẹn dữ liệu
- **Chữ ký số (RSA)**: Để xác minh người gửi
- **Bộ nhớ đệm phát lại (Replay Cache)**: Để ngăn chặn các cuộc tấn công phát lại

## 🚀 Tính năng

### Sender (Người gửi)
- Giao diện GUI dễ sử dụng với Tkinter
- Chọn file âm thanh (.wav, .mp3)
- Kiểm tra kích thước file (tối đa 50MB)
- Mã hóa toàn bộ tin nhắn giọng nói
- Ký số tin nhắn để xác thực
- Lưu dữ liệu mã hóa vào thư mục `encrypted/`
- Hiển thị thanh tiến độ

### Receiver (Người nhận)
- Giao diện GUI tương tác
- Giải mã và xác thực tin nhắn âm thanh
- Phát lại âm thanh đã giải mã
- Kiểm tra phát lại (Replay Detection)
- Xác minh chữ ký số
- Hiển thị thông tin metadata
- Lưu lịch sử âm thanh đã nhận

## 📁 Cấu trúc Dự Án

```
SecureVoiceChat/
├── README.md                    # Tài liệu này
├── generate_keys.py             # Tạo cặp khóa RSA
├── sender.py                    # Ứng dụng gửi tin nhắn giọng nói
├── receiver.py                  # Ứng dụng nhận tin nhắn giọng nói
├── logs.txt                     # File ghi nhật ký
├── replay_cache.json            # Bộ nhớ đệm phát lại
├── audio/                       # Thư mục lưu file âm thanh gốc
├── encrypted/                   # Thư mục lưu dữ liệu mã hóa
│   ├── voice.enc                # Âm thanh mã hóa
│   ├── aes_key.enc              # Khóa AES mã hóa
│   ├── signature.sig            # Chữ ký số
│   └── metadata.json            # Thông tin metadata
└── Keys/                        # Thư mục chứa cặp khóa RSA
    ├── sender_private.pem
    ├── sender_public.pem
    ├── receiver_private.pem
    └── receiver_public.pem
```

## ⚙️ Yêu cầu

- Python 3.8+
- Thư viện cần thiết:
  ```
  cryptography>=41.0.0
  pygame>=2.1.0
  ```

## 📦 Cài đặt

### 1. Clone hoặc tải xuống dự án

```bash
cd SecureVoiceChat
```

### 2. Cài đặt các thư viện phụ thuộc

```bash
pip install cryptography pygame
```

### 3. Tạo cặp khóa RSA

Chạy script generate_keys.py để tạo cặp khóa cho sender và receiver:

```bash
python generate_keys.py
```

Điều này sẽ tạo:
- `Keys/sender_private.pem`
- `Keys/sender_public.pem`
- `Keys/receiver_private.pem`
- `Keys/receiver_public.pem`

## 🎯 Hướng dẫn Sử dụng

### Bước 1: Tạo Khóa

```bash
python generate_keys.py
```

### Bước 2: Chạy Ứng dụng Sender

```bash
python sender.py
```

- Nhấp nút "Chọn File" để chọn file âm thanh
- Nhấp "Gửi" để mã hóa và lưu
- File sẽ được lưu trong thư mục `encrypted/`

### Bước 3: Chạy Ứng dụng Receiver

```bash
python receiver.py
```

- Nhấp "Nhận & Giải Mã" để giải mã tin nhắn
- Nếu xác thực thành công, nhấp "Phát" để nghe âm thanh
- Nếu đây là tin nhắn mã hóa, hãy nhấp "Giải Mã" trước

## 🔐 Quy Trình Mã Hóa/Giải Mã

### Gửi (Mã Hóa)

1. **Tạo khóa AES-256 ngẫu nhiên**
2. **Mã hóa file âm thanh** bằng AES-GCM
3. **Tính HMAC** cho xác thực
4. **Tạo chữ ký số (RSA)** từ dữ liệu
5. **Mã hóa khóa AES** bằng khóa công khai của receiver (RSA)
6. **Lưu dữ liệu mã hóa** vào `encrypted/`

**Dữ liệu lưu trữ:**
- `voice.enc` - Âm thanh mã hóa
- `aes_key.enc` - Khóa AES mã hóa (mã hóa RSA)
- `signature.sig` - Chữ ký số
- `metadata.json` - ID, timestamp, HMAC, nonce

### Nhận (Giải Mã)

1. **Kiểm tra file mã hóa** có tồn tại không
2. **Xác thực chữ ký số** (RSA)
3. **Xác thực HMAC** (kiểm tra tính toàn vẹn)
4. **Kiểm tra Replay Attack** (so sánh với bộ nhớ đệm)
5. **Giải mã khóa AES** bằng khóa riêng tư của receiver
6. **Giải mã file âm thanh** bằng AES-GCM
7. **Lưu âm thanh giải mã** và cập nhật replay cache

## 🛡️ Tính Năng Bảo Mật

| Tính Năng | Công Nghệ | Mục Đích |
|-----------|----------|---------|
| Mã hóa Âm thanh | AES-256-GCM | Bảo vệ giao tiếp |
| Khóa Bí Mật | RSA 2048-bit | Phân phối khóa an toàn |
| Xác Thực | HMAC-SHA256 | Phát hiện làm giả |
| Chữ Ký | RSA Signature | Xác minh người gửi |
| Replay Attack | Nonce + Cache | Ngăn chặn tái phát |
| Metadata | JSON + Timestamp | Theo dõi thông tin |

## 📝 Ví dụ Metadata

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": 1234567890.5,
  "hmac": "a1b2c3d4e5f6...",
  "nonce": "f7g8h9i0j1k2..."
}
```

## 🚨 Xử Lý Lỗi

Ứng dụng kiểm tra và xử lý các trường hợp sau:
- ❌ File audio không hợp lệ
- ❌ File quá lớn (> 50MB)
- ❌ Khóa mã hóa bị tổn hại
- ❌ Chữ ký không trùng khớp
- ❌ HMAC không hợp lệ
- ❌ Cuộc tấn công phát lại
- ❌ Lỗi giải mã AES-GCM

## 📊 Ghi Nhật Ký

Tất cả hoạt động được ghi trong `logs.txt`:
- Thời gian thao tác
- Trạng thái mã hóa/giải mã
- Lỗi (nếu có)

## 🔧 Cấu Hình

Các hằng số có thể tùy chỉnh trong code:
- `MAX_FILE_SIZE = 50 * 1024 * 1024` - Kích thước file tối đa (50MB)
- `ALLOWED_FORMATS = [".wav", ".mp3"]` - Định dạng âm thanh được phép
- `REPLAY_FILE = "replay_cache.json"` - File bộ nhớ đệm phát lại

## ⚠️ Lưu Ý Bảo Mật

1. **Bảo vệ khóa riêng tư** - Giữ file `.pem` an toàn
2. **Sử dụng kênh an toàn** - Chia sẻ khóa công khai qua kênh bảo mật
3. **Cập nhật thư viện** - Giữ `cryptography` và `pygame` cập nhật
4. **Xóa dữ liệu tạm** - Xóa file mã hóa sau khi kiểm chứng
5. **Không chia sẻ Keys** - Chỉ chia sẻ khóa công khai, không bao giờ chia sẻ khóa riêng

## 📚 Tài Liệu Tham Khảo

- [Cryptography Library](https://cryptography.io/)
- [NIST Recommendations](https://csrc.nist.gov/)
- [RSA Encryption](https://en.wikipedia.org/wiki/RSA_(cryptosystem))
- [AES-GCM](https://en.wikipedia.org/wiki/Authenticated_encryption)

## 🤝 Đóng Góp

Nếu bạn tìm thấy lỗ hổng bảo mật hoặc có đề xuất cải thiện, vui lòng liên hệ.

## 📄 Giấy Phép

Dự án này được tạo cho mục đích học tập.

## ❓ Câu Hỏi Thường Gặp

**Q: Làm cách nào để thay đổi định dạng âm thanh được hỗ trợ?**
A: Chỉnh sửa biến `ALLOWED_FORMATS` trong `sender.py` hoặc `receiver.py`

**Q: Tôi có thể tăng kích thước file tối đa không?**
A: Có, thay đổi `MAX_FILE_SIZE` trong `sender.py`

**Q: Làm cách nào để xóa bộ nhớ đệm phát lại?**
A: Xóa file `replay_cache.json`

**Q: Khóa RSA có độ an toàn cao không?**
A: RSA 2048-bit hiện tại vẫn an toàn, nhưng RSA 4096-bit được khuyên dùng cho tương lai

## 📞 Hỗ Trợ

Nếu gặp vấn đề:
1. Kiểm tra `logs.txt` để xem lỗi chi tiết
2. Đảm bảo tất cả thư viện được cài đặt
3. Kiểm tra quyền truy cập file
4. Tạo lại cặp khóa bằng `generate_keys.py`

---

**Tạo bởi:** Dự án Bảo Mật Giao Tiếp  
**Phiên bản:** 1.0  
**Ngày cập nhật:** 2026
