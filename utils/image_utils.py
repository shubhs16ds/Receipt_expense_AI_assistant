import base64, io
from PIL import Image, UnidentifiedImageError
from config.settings import MAX_IMAGE_MB, SUPPORTED_IMAGE_TYPES

def validate_and_encode_image(file_bytes, filename, mime_type=None, max_mb=MAX_IMAGE_MB):
    if not file_bytes: raise ValueError("The uploaded image is empty.")
    if len(file_bytes) > max_mb * 1024 * 1024: raise ValueError(f"Image exceeds the {max_mb} MB size limit.")
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if suffix not in SUPPORTED_IMAGE_TYPES: raise ValueError("Upload PNG, JPG, JPEG or WEBP images only.")
    try:
        image = Image.open(io.BytesIO(file_bytes)); image.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc
    mime = {".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".webp":"image/webp"}[suffix]
    return base64.b64encode(file_bytes).decode("utf-8"), mime
