from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import os

print("Đang tạo RSA Keys...")

# Tạo thư mục keys
os.makedirs("Keys", exist_ok=True)

def generate(name):

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    # Lưu private key
    with open(f"Keys/{name}_private.pem", "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Lưu public key
    with open(f"Keys/{name}_public.pem", "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

# Tạo sender key
generate("sender")

# Tạo receiver key
generate("receiver")

print("Đã tạo RSA keys thành công!")