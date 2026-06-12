import hmac
import hashlib

def verify_signature(body:bytes,signature: str, secret:str) ->bool:
    expected_signature= hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    expected_signature = f"sha256={expected_signature}"

    return hmac.compare_digest(expected_signature,signature)