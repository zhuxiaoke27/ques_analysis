from cryptography.fernet import Fernet
from .config import settings


class CryptoService:
    """加密服务（用于加密存储API Key）"""

    def __init__(self):
        if settings.FERNET_KEY:
            self.fernet = Fernet(settings.FERNET_KEY.encode())
        else:
            # 如果没有配置密钥，生成一个临时密钥（仅用于开发）
            self.fernet = Fernet(Fernet.generate_key())

    def encrypt(self, data: str) -> str:
        """加密字符串"""
        if not data:
            return ""
        encrypted = self.fernet.encrypt(data.encode())
        return encrypted.decode()

    def decrypt(self, encrypted_data: str) -> str:
        """解密字符串"""
        if not encrypted_data:
            return ""
        decrypted = self.fernet.decrypt(encrypted_data.encode())
        return decrypted.decode()


# 全局加密服务实例
crypto_service = CryptoService()
