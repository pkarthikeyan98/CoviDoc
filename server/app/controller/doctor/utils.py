import os
from flask import current_app
from app.extensions import bcrypt

LOCAL_UPLOADS_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "..", "uploads")

def allowed_file(filename:str):
    ALLOWED_EXTENSIONS = {'heic', 'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extractExtension(filename:str) -> str:
    return filename.rsplit('.', 1)[1].lower()

def hashPassword(password:str) -> bytes:
	return bcrypt.generate_password_hash(password)

def uploadToGoogleCloud(bucketName, destinationBlobName, sourceFile, contentType="image/jpeg"):
    """Save the file to local disk (GCS bypass for demo). Returns a localhost URL."""
    abs_path = os.path.abspath(os.path.join(LOCAL_UPLOADS_ROOT, destinationBlobName))
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    if hasattr(sourceFile, "read"):
        sourceFile.seek(0)
        with open(abs_path, "wb") as f:
            f.write(sourceFile.read())
    else:
        with open(abs_path, "wb") as f:
            f.write(sourceFile)
    server_url = current_app.config.get("SERVER_URL", "http://localhost:5000")
    return f"{server_url}/api/uploads/{destinationBlobName}"

def deleteFromGoogleCloud(bucketName, destinationBlobName):
    """Delete a file from local disk (GCS bypass)."""
    extensions = ["heic", "png", "jpg", "jpeg", "gif"]
    for ext in extensions:
        p = os.path.abspath(os.path.join(LOCAL_UPLOADS_ROOT, f"{destinationBlobName}.{ext}"))
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass
    return True