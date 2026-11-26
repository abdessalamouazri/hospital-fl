"""Patient data as a QR code and back. The code carries a link to the client
page with the patient in the `p` query parameter (URL-safe base64 of compact
JSON), so a phone camera opens the page prefilled. The decoder accepts that
link, the bare token, or the raw JSON."""
import base64
import io
import json

import numpy as np
import segno
import zxingcpp
from PIL import Image

VERSION = 1


def payload(patient: dict, hospital: str) -> dict:
    return {"v": VERSION, "hospital": hospital, **{k: float(v) for k, v in patient.items()}}


def to_token(data: dict) -> str:
    raw = json.dumps(data, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def from_token(token: str) -> dict:
    padded = token + "=" * (-len(token) % 4)
    return json.loads(base64.urlsafe_b64decode(padded))


def link(data: dict, base_url: str) -> str:
    return f"{base_url}?p={to_token(data)}"


def _from_link(text: str) -> dict:
    query = text.split("?", 1)[1]
    params = dict(part.split("=", 1) for part in query.split("&") if "=" in part)
    return from_token(params["p"])


# (recogniser, parser) pairs, first match wins
PARSERS = [(lambda t: t.startswith("{"), json.loads),
           (lambda t: "?" in t and "p=" in t, _from_link),
           (lambda t: True, from_token)]


def parse(text: str) -> dict:
    """Decoded QR text -> payload dict (raises on anything that is not one)."""
    data = next(fn for test, fn in PARSERS if test(text.strip()))(text.strip())
    assert data.get("v") == VERSION and "hospital" in data, "not a hospital-fl patient code"
    return data


def png(text: str, scale: int = 8) -> bytes:
    buffer = io.BytesIO()
    segno.make(text, error="m").save(buffer, kind="png", scale=scale, border=2)
    return buffer.getvalue()


def decode(image_bytes: bytes) -> str | None:
    """First QR code found in an image (camera frame or uploaded photo), or None."""
    image = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
    results = zxingcpp.read_barcodes(image)
    return results[0].text if results else None


def split(data: dict) -> tuple[str, dict]:
    """Payload -> (hospital, patient dict without the envelope keys)."""
    return data["hospital"], {k: v for k, v in data.items() if k not in ("v", "hospital")}
