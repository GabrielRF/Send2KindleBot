import os
import unicodedata
from email import encoders
from email.mime.base import MIMEBase


def document_name(name):
    """Keep the Unicode basename without control characters or directories."""
    name = (name or "").replace("\\", "/").rsplit("/", 1)[-1]
    return "".join(c for c in name if unicodedata.category(c) != "Cc")


def make_attachment(path, original_name):
    # Use the sender's title but the actual extension after any conversion.
    stem = os.path.splitext(document_name(original_name))[0]
    filename = stem + os.path.splitext(path)[1] if stem else os.path.basename(path)
    part = MIMEBase("application", "octet-stream")
    with open(path, "rb") as f:
        part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=filename)
    return part
