import base64
import os
from datetime import datetime
from uuid import uuid4

from cryptography.fernet import Fernet


class SecretsVault:
    def __init__(self) -> None:
        env_key = os.getenv("VAULT_KEY", "")
        if env_key:
            self._fernet = Fernet(env_key.encode("utf-8"))
        else:
            # Development fallback; production must inject VAULT_KEY.
            generated = base64.urlsafe_b64encode(os.urandom(32))
            self._fernet = Fernet(generated)

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        return self._fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")

    @staticmethod
    def make_ref(user_id: str, key_name: str) -> str:
        return f"vault://{user_id}/{key_name}/{uuid4()}"

    @staticmethod
    def metadata(ref: str) -> dict:
        return {"ref": ref, "created_at": datetime.utcnow().isoformat()}


secrets_vault = SecretsVault()
