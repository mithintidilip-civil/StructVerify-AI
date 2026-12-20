"""Secure environment loader & Windows DPAPI vault for StructVerify AI.

Keeps API keys encrypted at rest in `.env.enc` using Windows Data Protection API
(CryptProtectData), bound to the current Windows user account so other users or
processes outside this user context cannot decrypt the secrets.
"""

import ctypes
import ctypes.wintypes as wt
import os
import sys
from typing import Dict


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi_protect(plaintext: bytes) -> bytes:
    if sys.platform != "win32":
        raise RuntimeError("DPAPI encryption is only supported on Windows.")
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    blob_in = _DATA_BLOB(len(plaintext), ctypes.create_string_buffer(plaintext, len(plaintext)))
    blob_out = _DATA_BLOB()
    if not crypt32.CryptProtectData(ctypes.byref(blob_in), "StructVerifyAI", None, None, None, 0, ctypes.byref(blob_out)):
        raise ctypes.WinError()
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        kernel32.LocalFree(blob_out.pbData)


def _dpapi_unprotect(ciphertext: bytes) -> bytes:
    if sys.platform != "win32":
        raise RuntimeError("DPAPI decryption is only supported on Windows.")
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    blob_in = _DATA_BLOB(len(ciphertext), ctypes.create_string_buffer(ciphertext, len(ciphertext)))
    blob_out = _DATA_BLOB()
    if not crypt32.CryptUnprotectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        raise ctypes.WinError()
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        kernel32.LocalFree(blob_out.pbData)


def _parse_env_text(text: str) -> Dict[str, str]:
    parsed: Dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        parsed[k.strip()] = v.strip().strip('"').strip("'")
    return parsed


def load_secure_env() -> Dict[str, str]:
    """Load configuration from OS environment, DPAPI-encrypted .env.enc, or .env."""
    values: Dict[str, str] = {}

    if os.path.exists(".env.enc") and sys.platform == "win32":
        try:
            with open(".env.enc", "rb") as f:
                raw_bytes = _dpapi_unprotect(f.read())
            values.update(_parse_env_text(raw_bytes.decode("utf-8")))
        except Exception:
            pass

    if not values and os.path.exists(".env"):
        try:
            with open(".env", "r", encoding="utf-8") as f:
                values.update(_parse_env_text(f.read()))
        except OSError:
            pass

    for key in ("GROQ_API_KEY", "OPENAI_API_KEY", "OPENAI_BASE_URL", "MODEL_NAME", "ALLOWED_ORIGIN"):
        env_val = os.getenv(key)
        if env_val:
            values[key] = env_val

    return values


def encrypt_env_file(src: str = ".env", dst: str = ".env.enc", remove_plaintext: bool = True) -> None:
    """Encrypt a plaintext .env file into a DPAPI-protected .env.enc vault."""
    with open(src, "rb") as f:
        plaintext = f.read()
    encrypted = _dpapi_protect(plaintext)
    with open(dst, "wb") as f:
        f.write(encrypted)
    if remove_plaintext and os.path.exists(src):
        # Overwrite before unlinking to avoid leaving plaintext blocks on disk
        with open(src, "wb") as f:
            f.write(b"\x00" * len(plaintext))
        os.remove(src)


if __name__ == "__main__":
    if "--lock" in sys.argv:
        if not os.path.exists(".env"):
            print("No plaintext .env found to encrypt.")
            sys.exit(0)
        encrypt_env_file(".env", ".env.enc", remove_plaintext=True)
        print("Encrypted .env -> .env.enc (Windows DPAPI) and removed plaintext .env.")

