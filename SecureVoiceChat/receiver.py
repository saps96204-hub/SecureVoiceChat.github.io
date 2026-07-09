import tkinter as tk
from tkinter import messagebox, ttk
import os
import json
import time
import hashlib
import winsound
import socket
import struct
import threading

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.hmac import HMAC
from cryptography.exceptions import InvalidSignature, InvalidTag

# =========================================
# KHỞI TẠO
# =========================================

REPLAY_FILE = "replay_cache.json"
RECEIVER_IP = "192.168.1.100"

def ensure_keys():
    os.makedirs("Keys", exist_ok=True)

    if not os.path.exists("Keys/receiver_private.pem"):
        from cryptography.hazmat.primitives.asymmetric import rsa
        receiver_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        receiver_public = receiver_private.public_key()
        with open("Keys/receiver_private.pem", "wb") as f:
            f.write(receiver_private.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()
            ))
        with open("Keys/receiver_public.pem", "wb") as f:
            f.write(receiver_public.public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo
            ))


ensure_keys()

if not os.path.exists(REPLAY_FILE):

    with open(REPLAY_FILE, "w") as f:
        json.dump([], f)

current_audio = "received_audio.wav"

# Ensure encrypted folder exists
os.makedirs("encrypted", exist_ok=True)

# Network listen config
LISTEN_HOST = '0.0.0.0'
LISTEN_PORT = 5000


def recv_all(conn, size):
    data = b""
    while len(data) < size:
        packet = conn.recv(min(4096, size - len(data)))
        if not packet:
            raise ConnectionError("Connection closed")
        data += packet
    return data


def handle_client(conn, addr):
    try:
        command = conn.recv(6).decode('utf-8', errors='ignore')

        if command == 'PUBKEY':
            with open('Keys/receiver_public.pem', 'rb') as f:
                key_data = f.read()
            conn.sendall(struct.pack('!I', len(key_data)))
            conn.sendall(key_data)
            return

        if command == 'DATA':
            while True:
                raw = recv_all(conn, 4)
                name_len = struct.unpack('!I', raw)[0]
                if name_len == 0:
                    break
                name = recv_all(conn, name_len).decode('utf-8')
                size = struct.unpack('!Q', recv_all(conn, 8))[0]
                content = recv_all(conn, size)

                if name == 'sender_public.pem':
                    path = os.path.join('Keys', name)
                else:
                    path = os.path.join('encrypted', name)
                with open(path, 'wb') as f:
                    f.write(content)

            try:
                root.after(100, receive_voice)
            except Exception:
                pass

    except Exception as e:
        print('Receiver socket error: - receiver.py:106', e)
    finally:
        try:
            conn.close()
        except Exception:
            pass


def start_listener():
    def _serve():
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((LISTEN_HOST, LISTEN_PORT))
        srv.listen(1)
        print(f"Receiver listening on {LISTEN_HOST}:{LISTEN_PORT} - receiver.py:120")
        while True:
            try:
                conn, addr = srv.accept()
                t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
                t.start()
            except Exception as e:
                print('Listener accept error: - receiver.py:127', e)

    t = threading.Thread(target=_serve, daemon=True)
    t.start()

# =========================================
# NHẬN & GIẢI MÃ
# =========================================


def play_audio_file(path):
    try:
        if path.lower().endswith(".wav"):
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            os.startfile(path)
    except Exception as e:
        messagebox.showerror(
            "Lỗi phát audio",
            str(e)
        )

def receive_voice():

    try:

        progress["value"] = 10
        root.update()

        # =================================
        # CHECK FILES
        # =================================

        required_files = [
            "encrypted/metadata.json",
            "encrypted/voice.enc",
            "encrypted/signature.sig",
            "encrypted/aes_key.enc",
            "Keys/sender_public.pem"
        ]

        for file in required_files:

            if not os.path.exists(file):

                messagebox.showerror(
                    "Lỗi",
                    f"Không tìm thấy file:\n{file}"
                )
                return

        status_label.config(
            text="📥 Đang nhận dữ liệu...",
            fg="yellow"
        )

        progress["value"] = 20
        root.update()

        # =================================
        # LOAD METADATA
        # =================================

        with open("encrypted/metadata.json", "r") as f:
            data = json.load(f)

        metadata = data["metadata"]

        metadata_json = json.dumps(
            metadata,
            sort_keys=True
        ).encode()

        stored_hmac = bytes.fromhex(
            data["hmac"]
        )

        # =================================
        # HIỂN THỊ METADATA
        # =================================

        metadata_box.delete("1.0", tk.END)

        metadata_box.insert(
            tk.END,
            json.dumps(metadata, indent=4)
        )

        progress["value"] = 30
        root.update()

        # =================================
        # REPLAY ATTACK DETECTION
        # =================================

        with open(REPLAY_FILE, "r") as f:
            replay_cache = json.load(f)

        if metadata["voice_id"] in replay_cache:

            raise Exception(
                "Replay attack detected!"
            )

        replay_cache.append(
            metadata["voice_id"]
        )

        with open(REPLAY_FILE, "w") as f:
            json.dump(replay_cache, f)

        # =================================
        # EXPIRED MESSAGE CHECK
        # =================================

        current_time = time.time()

        if current_time - metadata["timestamp"] > 300:

            raise Exception(
                "Tin nhắn đã hết hạn!"
            )

        # =================================
        # CHECK RECEIVER
        # =================================

        if metadata["receiver_id"] != "user_B":

            raise Exception(
                "Sai người nhận!"
            )

        progress["value"] = 45
        root.update()

        # =================================
        # LOAD PRIVATE KEY
        # =================================

        with open("Keys/receiver_private.pem", "rb") as f:

            receiver_private = serialization.load_pem_private_key(
                f.read(),
                password=None
            )

        # =================================
        # DECRYPT AES KEY
        # =================================

        with open("encrypted/aes_key.enc", "rb") as f:
            encrypted_key = f.read()

        aes_key = receiver_private.decrypt(
            encrypted_key,
            padding.OAEP(
                mgf=padding.MGF1(
                    algorithm=hashes.SHA256()
                ),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        progress["value"] = 60
        root.update()

        # =================================
        # VERIFY HMAC
        # =================================

        hmac_key = hashlib.sha256(aes_key).digest()

        h = HMAC(
            hmac_key,
            hashes.SHA256()
        )

        h.update(metadata_json)

        h.verify(stored_hmac)

        # =================================
        # VERIFY SIGNATURE
        # =================================

        with open("Keys/sender_public.pem", "rb") as f:

            sender_public = serialization.load_pem_public_key(
                f.read()
            )

        with open("encrypted/signature.sig", "rb") as f:
            signature = f.read()

        sender_public.verify(
            signature,
            metadata_json,
            padding.PSS(
                mgf=padding.MGF1(
                    hashes.SHA256()
                ),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        progress["value"] = 75
        root.update()

        # =================================
        # DECRYPT AUDIO
        # =================================

        with open("encrypted/voice.enc", "rb") as f:
            file_data = f.read()

        nonce = file_data[:12]
        ciphertext = file_data[12:]

        aesgcm = AESGCM(aes_key)

        decrypted_audio = aesgcm.decrypt(
            nonce,
            ciphertext,
            metadata_json
        )

        progress["value"] = 90
        root.update()

        # =================================
        # SAVE AUDIO
        # =================================

        with open(current_audio, "wb") as f:
            f.write(decrypted_audio)

        # =================================
        # PLAY AUDIO
        # =================================

        play_audio_file(current_audio)

        # =================================
        # LOG
        # =================================

        with open("logs.txt", "a", encoding="utf-8") as log:

            log.write(
                f"[RECEIVE] {metadata['voice_id']} - {time.ctime()}\n"
            )

        progress["value"] = 100

        status_label.config(
            text="✅ Giải mã thành công!",
            fg="#00ff88"
        )

        info_label.config(
            text=f"""
👤 Sender: {metadata['sender_id']}

📥 Receiver: {metadata['receiver_id']}

🎵 Format: {metadata['format']}

🕒 Timestamp: {metadata['timestamp']}

🔐 AES-GCM + RSA + HMAC Verified
""",
            fg="white"
        )

        messagebox.showinfo(
            "Thành công",
            "Đã giải mã và phát audio!"
        )

    except InvalidSignature:

        status_label.config(
            text="❌ Metadata hoặc chữ ký bị sửa!",
            fg="red"
        )

        messagebox.showerror(
            "Lỗi bảo mật",
            "Metadata hoặc chữ ký đã bị thay đổi!"
        )

    except InvalidTag:

        status_label.config(
            text="❌ Audio đã bị sửa!",
            fg="red"
        )

        messagebox.showerror(
            "Audio bị sửa",
            "File audio đã bị thay đổi!"
        )

    except Exception as e:

        status_label.config(
            text="❌ Giải mã thất bại!",
            fg="red"
        )

        messagebox.showerror(
            "Lỗi",
            str(e)
        )

# =========================================
# PHÁT LẠI AUDIO
# =========================================

def replay_audio():

    try:

        if os.path.exists(current_audio):

            play_audio_file(current_audio)

            status_label.config(
                text="▶ Đang phát lại audio",
                fg="#00ccff"
            )

    except Exception as e:

        messagebox.showerror(
            "Lỗi",
            str(e)
        )

# =========================================
# DỪNG AUDIO
# =========================================

def stop_audio():

    try:

        if current_audio.lower().endswith(".wav"):
            winsound.PlaySound(None, winsound.SND_PURGE)

        status_label.config(
            text="⏹ Đã dừng audio",
            fg="orange"
        )

    except:
        pass

# =========================================
# GUI
# =========================================

root = tk.Tk()

root.title("Secure Voice Receiver")
root.geometry("900x750")
root.configure(bg="#0d1117")

# =========================================
# HEADER
# =========================================

title = tk.Label(
    root,
    text="🔓 Secure Voice Receiver",
    font=("Arial", 28, "bold"),
    bg="#0d1117",
    fg="white"
)

title.pack(pady=20)

subtitle = tk.Label(
    root,
    text="AES-GCM + RSA + HMAC Secure Audio Receiver",
    font=("Arial", 12),
    bg="#0d1117",
    fg="#8b949e"
)

subtitle.pack()

# =========================================
# MAIN FRAME
# =========================================

main_frame = tk.Frame(
    root,
    bg="#161b22",
    bd=2,
    relief="ridge"
)

main_frame.pack(
    padx=30,
    pady=30,
    fill="both",
    expand=True
)

# =========================================
# RECEIVE BUTTON
# =========================================

receive_btn = tk.Button(
    main_frame,
    text="📥 Nhận & Giải Mã Voice",
    command=receive_voice,
    bg="#ff9800",
    fg="white",
    font=("Arial", 15, "bold"),
    width=28,
    height=2,
    relief="flat",
    cursor="hand2"
)

receive_btn.pack(pady=20)

# =========================================
# AUDIO CONTROLS
# =========================================

audio_frame = tk.Frame(
    main_frame,
    bg="#161b22"
)

audio_frame.pack(pady=10)

replay_btn = tk.Button(
    audio_frame,
    text="▶ Replay",
    command=replay_audio,
    bg="#2196F3",
    fg="white",
    font=("Arial", 12, "bold"),
    width=15
)

replay_btn.grid(row=0, column=0, padx=10)

stop_btn = tk.Button(
    audio_frame,
    text="⏹ Stop",
    command=stop_audio,
    bg="#f44336",
    fg="white",
    font=("Arial", 12, "bold"),
    width=15
)

stop_btn.grid(row=0, column=1, padx=10)

# =========================================
# PROGRESS BAR
# =========================================

progress = ttk.Progressbar(
    main_frame,
    orient="horizontal",
    length=550,
    mode="determinate"
)

progress.pack(pady=20)

# =========================================
# STATUS
# =========================================

status_label = tk.Label(
    main_frame,
    text="🟡 Chưa nhận audio",
    bg="#161b22",
    fg="yellow",
    font=("Arial", 13, "bold")
)

status_label.pack(pady=10)

# =========================================
# INFO PANEL
# =========================================

info_label = tk.Label(
    main_frame,
    text="Chưa có thông tin metadata",
    bg="#161b22",
    fg="white",
    justify="left",
    font=("Arial", 11)
)

info_label.pack(pady=20)

# =========================================
# METADATA TITLE
# =========================================

metadata_title = tk.Label(
    main_frame,
    text="📜 Metadata",
    bg="#161b22",
    fg="#58a6ff",
    font=("Arial", 14, "bold")
)

metadata_title.pack(pady=10)

# =========================================
# METADATA BOX
# =========================================

metadata_box = tk.Text(
    main_frame,
    height=14,
    width=80,
    bg="#0d1117",
    fg="#00ff88",
    insertbackground="white",
    font=("Consolas", 10),
    relief="flat"
)

metadata_box.pack(pady=10)

# =========================================
# FOOTER
# =========================================

footer = tk.Label(
    root,
    text="Secure Voice Chat Project © 2026",
    bg="#0d1117",
    fg="#6e7681",
    font=("Arial", 9)
)

footer.pack(pady=10)

# =========================================
# RUN
# =========================================

# Start TCP listener in background to accept incoming encrypted files
start_listener()

root.mainloop()