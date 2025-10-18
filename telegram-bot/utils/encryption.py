"""
Encryption utilities - adapted from me-cli project
"""
import os
import json
import hashlib
import hmac
import base64
from datetime import datetime, timezone, timedelta
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import config

def load_ax_fp():
    """Load AX fingerprint from config"""
    return config.AX_FP

def ax_device_id():
    """Load AX device ID from config"""
    return config.AX_DEVICE_ID

def java_like_timestamp(dt: datetime) -> str:
    """
    Format datetime to Java-like timestamp
    Example: "2023-10-20T12:34:56.78+07:00"
    """
    ms = int(dt.microsecond / 10000)
    tz_offset = dt.strftime("%z")
    tz_formatted = f"{tz_offset[:3]}:{tz_offset[3:]}"
    return dt.strftime(f"%Y-%m-%dT%H:%M:%S.{ms:02d}") + tz_formatted

def ts_gmt7_without_colon(dt: datetime) -> str:
    """
    Format datetime to GMT+7 without colon
    Example: "20231020123456"
    """
    return dt.strftime("%Y%m%d%H%M%S")

def ax_api_signature(api_key: str, timestamp: str, contact: str, code: str, contact_type: str) -> str:
    """
    Generate AX API signature
    """
    message = f"{timestamp}{contact}{code}{contact_type}"
    signature = hmac.new(
        api_key.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    return signature

def encrypt_aes(plaintext: str, key_ascii: str) -> str:
    """
    Encrypt plaintext using AES
    """
    key = key_ascii.encode('utf-8')
    cipher = AES.new(key, AES.MODE_ECB)
    padded_data = pad(plaintext.encode('utf-8'), AES.block_size)
    encrypted = cipher.encrypt(padded_data)
    return base64.b64encode(encrypted).decode('utf-8')

def decrypt_aes(ciphertext: str, key_ascii: str) -> str:
    """
    Decrypt ciphertext using AES
    """
    key = key_ascii.encode('utf-8')
    cipher = AES.new(key, AES.MODE_ECB)
    encrypted_data = base64.b64decode(ciphertext)
    decrypted = cipher.decrypt(encrypted_data)
    unpadded = unpad(decrypted, AES.block_size)
    return unpadded.decode('utf-8')

def encryptsign_xdata(api_key: str, data: dict) -> tuple:
    """
    Encrypt and sign x-data
    Returns: (encrypted_data, signature)
    """
    json_str = json.dumps(data, separators=(',', ':'))
    encrypted = encrypt_aes(json_str, config.AES_KEY_ASCII)
    
    signature = hmac.new(
        api_key.encode('utf-8'),
        encrypted.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return encrypted, signature

def decrypt_xdata(encrypted_data: str) -> dict:
    """
    Decrypt x-data
    """
    decrypted = decrypt_aes(encrypted_data, config.AES_KEY_ASCII)
    return json.loads(decrypted)