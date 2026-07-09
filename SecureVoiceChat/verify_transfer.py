import os
import json
import time
import uuid
import hashlib
import socket
import struct
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.hmac import HMAC

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

os.makedirs('Keys', exist_ok=True)
os.makedirs('encrypted', exist_ok=True)

RECEIVER_IP = os.environ.get('RECEIVER_IP', '127.0.0.1')
PORT = int(os.environ.get('RECEIVER_PORT', '5000'))

# ensure keys exist
if not os.path.exists('Keys/sender_private.pem'):
    sender_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    sender_public = sender_private.public_key()
    with open('Keys/sender_private.pem', 'wb') as f:
        f.write(sender_private.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    with open('Keys/sender_public.pem', 'wb') as f:
        f.write(sender_public.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))

if not os.path.exists('Keys/receiver_public.pem'):
    raise FileNotFoundError('Receiver public key not found. Start receiver first so it generates Keys/receiver_public.pem')

with open('Keys/receiver_public.pem', 'rb') as f:
    receiver_public = serialization.load_pem_public_key(f.read())

with open('Keys/sender_private.pem', 'rb') as f:
    sender_private = serialization.load_pem_private_key(f.read(), password=None)

audio_data = b'hello secure voice transfer test payload' * 10
metadata = {
    'voice_id': str(uuid.uuid4()),
    'sender_id': 'user_A',
    'receiver_id': 'user_B',
    'duration': '1s',
    'format': '.wav',
    'timestamp': time.time(),
    'nonce': os.urandom(12).hex(),
}
metadata_json = json.dumps(metadata, sort_keys=True).encode()

# AES-GCM
aes_key = AESGCM.generate_key(bit_length=256)
aesgcm = AESGCM(aes_key)
nonce = os.urandom(12)
encrypted_audio = aesgcm.encrypt(nonce, audio_data, metadata_json)

# HMAC and signature
hmac_key = hashlib.sha256(aes_key).digest()
h = HMAC(hmac_key, hashes.SHA256())
h.update(metadata_json)
metadata_hmac = h.finalize()
signature = sender_private.sign(metadata_json, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())

encrypted_key = receiver_public.encrypt(aes_key, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))

with open('encrypted/voice.enc', 'wb') as f:
    f.write(nonce + encrypted_audio)
with open('encrypted/aes_key.enc', 'wb') as f:
    f.write(encrypted_key)
with open('encrypted/signature.sig', 'wb') as f:
    f.write(signature)
with open('encrypted/metadata.json', 'w') as f:
    json.dump({'metadata': metadata, 'hmac': metadata_hmac.hex()}, f, indent=4)

# send files to receiver
with socket.create_connection((RECEIVER_IP, PORT), timeout=10) as sock:
    sock.sendall(b'PUBKEY')
    size = struct.unpack('!I', sock.recv(4))[0]
    sock.recv(size)

with socket.create_connection((RECEIVER_IP, PORT), timeout=10) as sock:
    sock.sendall(b'DATA')
    for name in ['metadata.json', 'voice.enc', 'aes_key.enc', 'signature.sig', 'sender_public.pem']:
        path = Path('encrypted' if name != 'sender_public.pem' else 'Keys') / name
        data = path.read_bytes()
        n = name.encode('utf-8')
        sock.sendall(struct.pack('!I', len(n)))
        sock.sendall(n)
        sock.sendall(struct.pack('!Q', len(data)))
        sock.sendall(data)
    sock.sendall(struct.pack('!I', 0))

for _ in range(20):
    if os.path.exists('received_audio.wav'):
        print('SUCCESS: received_audio.wav created')
        break
    time.sleep(0.5)
else:
    raise RuntimeError('Receiver did not create received_audio.wav')
