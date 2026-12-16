import hashlib
import hmac
from app.config import WEBHOOK_SECRET


def verify_signature(body: bytes, signature_header: str | None) -> bool:
    """Check that the request really came from GitHub."""
    if not WEBHOOK_SECRET or not signature_header:
        return False
    expected = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode(), body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)