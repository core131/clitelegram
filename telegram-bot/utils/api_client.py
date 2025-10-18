"""
API Client for ME-CLI - adapted from me-cli project
"""
import json
import uuid
import requests
from datetime import datetime, timezone, timedelta
from utils.encryption import (
    encryptsign_xdata,
    java_like_timestamp,
    ts_gmt7_without_colon,
    ax_api_signature,
    decrypt_xdata,
    ax_device_id,
    load_ax_fp
)
import config

class MEAPIClient:
    """Client for ME API"""
    
    def __init__(self):
        self.base_api_url = config.BASE_API_URL
        self.base_ciam_url = config.BASE_CIAM_URL
        self.basic_auth = config.BASIC_AUTH
        self.ax_device_id = ax_device_id()
        self.ax_fp = load_ax_fp()
        self.ua = config.UA
    
    def validate_contact(self, contact: str) -> bool:
        """Validate phone number format"""
        if not contact.startswith("628") or len(contact) > 14 or len(contact) < 10:
            return False
        return True
    
    def get_otp(self, contact: str) -> dict:
        """
        Request OTP for login
        Returns: {"success": bool, "subscriber_id": str, "message": str}
        """
        if not self.validate_contact(contact):
            return {"success": False, "message": "Nomor tidak valid. Harus diawali 628 dan panjang 10-14 digit"}
        
        url = f"{self.base_ciam_url}/realms/xl-ciam/auth/otp"
        
        querystring = {
            "contact": contact,
            "contactType": "SMS",
            "alternateContact": "false"
        }
        
        now = datetime.now(timezone(timedelta(hours=7)))
        ax_request_at = java_like_timestamp(now)
        ax_request_id = str(uuid.uuid4())
        
        headers = {
            "Accept-Encoding": "gzip, deflate, br",
            "Authorization": f"Basic {self.basic_auth}",
            "Ax-Device-Id": self.ax_device_id,
            "Ax-Fingerprint": self.ax_fp,
            "Ax-Request-At": ax_request_at,
            "Ax-Request-Device": "samsung",
            "Ax-Request-Device-Model": "SM-N935F",
            "Ax-Request-Id": ax_request_id,
            "Ax-Substype": "PREPAID",
            "Content-Type": "application/json",
            "Host": self.base_ciam_url.replace("https://", ""),
            "User-Agent": self.ua,
        }
        
        try:
            response = requests.get(url, headers=headers, params=querystring, timeout=30)
            json_body = response.json()
            
            if "subscriber_id" not in json_body:
                error_msg = json_body.get("error", "Gagal request OTP")
                return {"success": False, "message": error_msg}
            
            return {
                "success": True,
                "subscriber_id": json_body["subscriber_id"],
                "message": "OTP berhasil dikirim"
            }
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def submit_otp(self, api_key: str, contact: str, code: str) -> dict:
        """
        Submit OTP and get tokens
        Returns: {"success": bool, "tokens": dict, "message": str}
        """
        if not self.validate_contact(contact):
            return {"success": False, "message": "Nomor tidak valid"}
        
        if not code or len(code) != 6:
            return {"success": False, "message": "Kode OTP harus 6 digit"}
        
        url = f"{self.base_ciam_url}/realms/xl-ciam/protocol/openid-connect/token"
        
        now_gmt7 = datetime.now(timezone(timedelta(hours=7)))
        ts_for_sign = ts_gmt7_without_colon(now_gmt7)
        ts_header = ts_gmt7_without_colon(now_gmt7 - timedelta(minutes=5))
        signature = ax_api_signature(api_key, ts_for_sign, contact, code, "SMS")
        
        payload = {
            "grant_type": "otp",
            "otp": code,
            "contact": contact,
            "contact_type": "SMS"
        }
        
        headers = {
            "Accept-Encoding": "gzip, deflate, br",
            "Authorization": f"Basic {self.basic_auth}",
            "Ax-Api-Signature": signature,
            "Ax-Device-Id": self.ax_device_id,
            "Ax-Fingerprint": self.ax_fp,
            "Ax-Request-At": ts_header,
            "Ax-Request-Device": "samsung",
            "Ax-Request-Device-Model": "SM-N935F",
            "Ax-Request-Id": str(uuid.uuid4()),
            "Ax-Substype": "PREPAID",
            "Content-Type": "application/x-www-form-urlencoded",
            "Host": self.base_ciam_url.replace("https://", ""),
            "User-Agent": self.ua,
        }
        
        try:
            response = requests.post(url, data=payload, headers=headers, timeout=30)
            json_body = response.json()
            
            if "access_token" not in json_body:
                error_msg = json_body.get("error_description", "Gagal login")
                return {"success": False, "message": error_msg}
            
            tokens = {
                "access_token": json_body["access_token"],
                "refresh_token": json_body["refresh_token"],
                "id_token": json_body["id_token"]
            }
            
            return {
                "success": True,
                "tokens": tokens,
                "message": "Login berhasil"
            }
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def get_new_token(self, refresh_token: str) -> dict:
        """
        Refresh access token
        Returns: {"success": bool, "tokens": dict, "message": str}
        """
        url = f"{self.base_ciam_url}/realms/xl-ciam/protocol/openid-connect/token"
        
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        }
        
        headers = {
            "Authorization": f"Basic {self.basic_auth}",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": self.ua,
        }
        
        try:
            response = requests.post(url, data=payload, headers=headers, timeout=30)
            json_body = response.json()
            
            if "access_token" not in json_body:
                return {"success": False, "message": "Gagal refresh token"}
            
            tokens = {
                "access_token": json_body["access_token"],
                "refresh_token": json_body["refresh_token"],
                "id_token": json_body["id_token"]
            }
            
            return {"success": True, "tokens": tokens}
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def get_balance(self, api_key: str, id_token: str) -> dict:
        """
        Get user balance
        Returns: {"success": bool, "balance": dict, "message": str}
        """
        url = f"{self.base_api_url}/balance"
        
        now = datetime.now(timezone(timedelta(hours=7)))
        ax_request_at = java_like_timestamp(now)
        
        headers = {
            "Authorization": f"Bearer {id_token}",
            "Ax-Api-Key": api_key,
            "Ax-Device-Id": self.ax_device_id,
            "Ax-Fingerprint": self.ax_fp,
            "Ax-Request-At": ax_request_at,
            "Ax-Request-Id": str(uuid.uuid4()),
            "User-Agent": self.ua,
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            json_body = response.json()
            
            if "remaining" not in json_body:
                return {"success": False, "message": "Gagal mendapatkan saldo"}
            
            return {
                "success": True,
                "balance": {
                    "remaining": json_body["remaining"],
                    "expired_at": json_body["expired_at"]
                }
            }
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def get_profile(self, api_key: str, access_token: str, id_token: str) -> dict:
        """
        Get user profile
        Returns: {"success": bool, "profile": dict, "message": str}
        """
        url = f"{self.base_api_url}/profile"
        
        now = datetime.now(timezone(timedelta(hours=7)))
        ax_request_at = java_like_timestamp(now)
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Ax-Api-Key": api_key,
            "Ax-Device-Id": self.ax_device_id,
            "Ax-Fingerprint": self.ax_fp,
            "Ax-Request-At": ax_request_at,
            "Ax-Request-Id": str(uuid.uuid4()),
            "User-Agent": self.ua,
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            json_body = response.json()
            
            if "profile" not in json_body:
                return {"success": False, "message": "Gagal mendapatkan profil"}
            
            return {
                "success": True,
                "profile": json_body["profile"]
            }
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def get_packages(self, api_key: str, tokens: dict) -> dict:
        """
        Get available packages
        Returns: {"success": bool, "packages": list, "message": str}
        """
        url = f"{self.base_api_url}/packages"
        
        now = datetime.now(timezone(timedelta(hours=7)))
        ax_request_at = java_like_timestamp(now)
        
        headers = {
            "Authorization": f"Bearer {tokens['access_token']}",
            "Ax-Api-Key": api_key,
            "Ax-Device-Id": self.ax_device_id,
            "Ax-Fingerprint": self.ax_fp,
            "Ax-Request-At": ax_request_at,
            "Ax-Request-Id": str(uuid.uuid4()),
            "User-Agent": self.ua,
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            json_body = response.json()
            
            return {
                "success": True,
                "packages": json_body.get("packages", [])
            }
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}