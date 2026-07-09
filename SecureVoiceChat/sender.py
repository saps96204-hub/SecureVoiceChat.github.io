import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import json
import time
import uuid
import hashlib
import socket
import struct

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.hmac import HMAC
from cryptography.exceptions import InvalidSignature

# THƯ MỤC

os.makedirs("encrypted", exist_ok=True)
os.makedirs("Keys", exist_ok=True)

# Network config (change RECEIVER_IP if receiver is on another machine)
RECEIVER_IP = os.environ.get("RECEIVER_IP", "172.16.68.63")
PORT = int(os.environ.get("RECEIVER_PORT", "5000"))

MAX_FILE_SIZE = 50 * 1024 * 1024
ALLOWED_FORMATS = [".wav", ".mp3"]

selected_file = ""

# =========================================
# TẠO KEY RSA
# =========================================

def generate_keys():

    if not os.path.exists("Keys/sender_private.pem"):

        sender_private = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        sender_public = sender_private.public_key()

        with open("Keys/sender_private.pem", "wb") as f:
            f.write(
                sender_private.private_bytes(
                    serialization.Encoding.PEM,
                    serialization.PrivateFormat.PKCS8,
                    serialization.NoEncryption()
                )
            )

        with open("Keys/sender_public.pem", "wb") as f:
            f.write(
                sender_public.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

    if not os.path.exists("Keys/receiver_private.pem"):

        receiver_private = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        receiver_public = receiver_private.public_key()

        with open("Keys/receiver_private.pem", "wb") as f:
            f.write(
                receiver_private.private_bytes(
                    serialization.Encoding.PEM,
                    serialization.PrivateFormat.PKCS8,
                    serialization.NoEncryption()
                )
            )

        with open("Keys/receiver_public.pem", "wb") as f:
            f.write(
                receiver_public.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

generate_keys()

# =========================================
# CHỌN FILE
# =========================================

def choose_file():

    global selected_file

    path = filedialog.askopenfilename(
        filetypes=[("Audio Files", "*.wav *.mp3")]
    )

    if path:

        ext = os.path.splitext(path)[1].lower()

        if ext not in ALLOWED_FORMATS:

            messagebox.showerror(
                "Lỗi",
                "Chỉ hỗ trợ file WAV hoặc MP3!"
            )
            return

        selected_file = path

        update_file_info()

# =========================================
# CẬP NHẬT FILE INFO
# =========================================

def update_file_info():

    size = os.path.getsize(selected_file) / 1024 / 1024

    file_info.config(
        text=f"""
📄 File: {os.path.basename(selected_file)}

📦 Size: {size:.2f} MB

🎵 Format: {os.path.splitext(selected_file)[1]}

🔒 Encryption: AES-GCM + RSA + HMAC
"""
    )

# =========================================
# GỬI TIN NHẮN
# =========================================

def send_voice():

    global selected_file

    if selected_file == "":

        messagebox.showerror(
            "Lỗi",
            "Vui lòng chọn file audio!"
        )
        return

    if os.path.getsize(selected_file) > MAX_FILE_SIZE:

        messagebox.showerror(
            "Lỗi",
            "File vượt quá 50MB!"
        )
        return

    try:

        status_label.config(
            text="⏳ Đang mã hóa...",
            fg="yellow"
        )

        progress["value"] = 20
        root.update()

        with open(selected_file, "rb") as f:
            audio_data = f.read()

        # =================================
        # METADATA
        # =================================

        metadata = {
            "voice_id": str(uuid.uuid4()),
            "sender_id": "user_A",
            "receiver_id": "user_B",
            "duration": "10s",
            "format": os.path.splitext(selected_file)[1],
            "timestamp": time.time(),
            "nonce": os.urandom(12).hex()
        }

        metadata_json = json.dumps(
            metadata,
            sort_keys=True
        ).encode()

        progress["value"] = 40
        root.update()

        # =================================
        # AES-GCM
        # =================================

        aes_key = AESGCM.generate_key(
            bit_length=256
        )

        aesgcm = AESGCM(aes_key)

        nonce = os.urandom(12)

        encrypted_audio = aesgcm.encrypt(
            nonce,
            audio_data,
            metadata_json
        )

        progress["value"] = 60
        root.update()

        # =================================
        # HMAC
        # =================================

        hmac_key = hashlib.sha256(aes_key).digest()

        h = HMAC(hmac_key, hashes.SHA256())

        h.update(metadata_json)

        metadata_hmac = h.finalize()

        # =================================
        # RSA SIGNATURE
        # =================================

        with open("Keys/sender_private.pem", "rb") as f:

            sender_private = serialization.load_pem_private_key(
                f.read(),
                password=None
            )

        signature = sender_private.sign(
            metadata_json,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        progress["value"] = 80
        root.update()

        # =================================
        # ENCRYPT AES KEY
        # =================================

        with open("Keys/receiver_public.pem", "rb") as f:

            receiver_public = serialization.load_pem_public_key(
                f.read()
            )

        encrypted_key = receiver_public.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(
                    algorithm=hashes.SHA256()
                ),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        # =================================
        # SAVE FILES
        # =================================

        with open("encrypted/voice.enc", "wb") as f:
            f.write(nonce + encrypted_audio)

        with open("encrypted/aes_key.enc", "wb") as f:
            f.write(encrypted_key)

        with open("encrypted/signature.sig", "wb") as f:
            f.write(signature)

        with open("encrypted/metadata.json", "w") as f:

            json.dump(
                {
                    "metadata": metadata,
                    "hmac": metadata_hmac.hex()
                },
                f,
                indent=4
            )

        progress["value"] = 100

        # =================================
        # LOG
        # =================================

        with open("logs.txt", "a", encoding="utf-8") as log:

            log.write(
                f"[SEND] {metadata['voice_id']} - {time.ctime()}\n"
            )

        status_label.config(
            text="✅ Gửi voice message thành công!",
            fg="#00ff88"
        )

        metadata_box.delete("1.0", tk.END)

        metadata_box.insert(
            tk.END,
            json.dumps(metadata, indent=4)
        )

        messagebox.showinfo(
            "Thành công",
            "Đã mã hóa và gửi voice message!"
        )

        # Try to transmit files to receiver over TCP
        try:
            status_label.config(text="📡 Đang gửi tới receiver...", fg="yellow")
            root.update()
            send_files_to_receiver()
            status_label.config(text="✅ Đã gửi tới receiver", fg="#00ff88")
        except Exception:
            # non-fatal: already saved locally
            pass

    except Exception as e:

        status_label.config(
            text="❌ Gửi thất bại!",
            fg="red"
        )

        messagebox.showerror(
            "Lỗi",
            str(e)
        )


def receive_exact(sock, size):
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("Connection closed while receiving data")
        data += chunk
    return data


def fetch_receiver_public_key():
    """Connect to the receiver, request its public key and store it locally."""
    with socket.create_connection((RECEIVER_IP, PORT), timeout=10) as sock:
        sock.sendall(b"PUBKEY")
        key_len = struct.unpack('!I', receive_exact(sock, 4))[0]
        key_bytes = receive_exact(sock, key_len)

    with open("Keys/receiver_public.pem", "wb") as f:
        f.write(key_bytes)

    return key_bytes


def send_files_to_receiver():
    """Send the four encrypted files in `encrypted/` to the receiver via TCP.

    Protocol: first request receiver public key, then for each file send
    4-byte name length, name (utf-8), 8-byte file size, then file bytes.
    """
    fetch_receiver_public_key()

    with socket.create_connection((RECEIVER_IP, PORT), timeout=10) as s:
        s.sendall(b"DATA")

        # Order and filenames expected by receiver
        order = ["metadata.json", "voice.enc", "aes_key.enc", "signature.sig", "sender_public.pem"]

        for name in order:
            path = os.path.join("encrypted", name)
            with open(path, "rb") as f:
                data = f.read()

            name_bytes = name.encode("utf-8")
            s.sendall(struct.pack('!I', len(name_bytes)))
            s.sendall(name_bytes)
            s.sendall(struct.pack('!Q', len(data)))
            s.sendall(data)

        # send termination (zero-length name)
        s.sendall(struct.pack('!I', 0))

# =========================================
# GUI
# =========================================

root = tk.Tk()

root.title("Secure Voice Message Sender")
root.geometry("850x700")
root.configure(bg="#0d1117")

# =========================================
# HEADER
# =========================================

title = tk.Label(
    root,
    text="🔐 Secure Voice Message Sender",
    font=("Arial", 28, "bold"),
    bg="#0d1117",
    fg="white"
)

title.pack(pady=20)

subtitle = tk.Label(
    root,
    text="AES-GCM + RSA + HMAC Secure Audio Encryption",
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
# FILE BUTTON
# =========================================

choose_btn = tk.Button(
    main_frame,
    text="📁 Chọn File Audio",
    command=choose_file,
    bg="#238636",
    fg="white",
    font=("Arial", 14, "bold"),
    width=25,
    height=2,
    relief="flat",
    cursor="hand2"
)

choose_btn.pack(pady=20)

# =========================================
# FILE INFO
# =========================================

file_info = tk.Label(
    main_frame,
    text="Chưa chọn file audio",
    bg="#161b22",
    fg="white",
    justify="left",
    font=("Arial", 11)
)

file_info.pack(pady=10)

# =========================================
# SEND BUTTON
# =========================================

send_btn = tk.Button(
    main_frame,
    text="🚀 Mã Hóa & Gửi Voice Message",
    command=send_voice,
    bg="#ff9800",
    fg="white",
    font=("Arial", 15, "bold"),
    width=30,
    height=2,
    relief="flat",
    cursor="hand2"
)

send_btn.pack(pady=20)

# =========================================
# PROGRESS BAR
# =========================================

progress = ttk.Progressbar(
    main_frame,
    orient="horizontal",
    length=500,
    mode="determinate"
)

progress.pack(pady=20)

# =========================================
# STATUS
# =========================================

status_label = tk.Label(
    main_frame,
    text="🟡 Sẵn sàng gửi",
    bg="#161b22",
    fg="yellow",
    font=("Arial", 12, "bold")
)

status_label.pack(pady=10)

# =========================================
# METADATA
# =========================================

metadata_title = tk.Label(
    main_frame,
    text="📜 Metadata",
    bg="#161b22",
    fg="#58a6ff",
    font=("Arial", 13, "bold")
)

metadata_title.pack(pady=10)

metadata_box = tk.Text(
    main_frame,
    height=12,
    width=70,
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

root.mainloop()