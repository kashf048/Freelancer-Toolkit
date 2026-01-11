"""
File upload utilities for handling file uploads
"""
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    'image': {'png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'},
    'document': {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'csv'},
    'all': {'png', 'jpg', 'jpeg', 'gif', 'webp', 'svg', 'pdf', 'doc', 'docx', 
            'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'csv', 'zip', 'rar'}
}

# Max file sizes (in bytes)
MAX_FILE_SIZES = {
    'image': 5 * 1024 * 1024,  # 5MB
    'document': 10 * 1024 * 1024,  # 10MB
    'default': 10 * 1024 * 1024  # 10MB
}


def allowed_file(filename, file_type='all'):
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS.get(file_type, ALLOWED_EXTENSIONS['all'])


def get_file_extension(filename):
    """Get file extension from filename"""
    if '.' in filename:
        return filename.rsplit('.', 1)[1].lower()
    return ''


def generate_unique_filename(original_filename):
    """Generate a unique filename while preserving extension"""
    ext = get_file_extension(original_filename)
    unique_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    if ext:
        return f"{timestamp}_{unique_id}.{ext}"
    return f"{timestamp}_{unique_id}"


def validate_file_size(file, file_type='default'):
    """Validate file size against max allowed size"""
    # Get file size
    file.seek(0, 2)  # Seek to end
    size = file.tell()
    file.seek(0)  # Reset to beginning
    
    max_size = MAX_FILE_SIZES.get(file_type, MAX_FILE_SIZES['default'])
    return size <= max_size


def save_file(file, upload_folder, file_type='all'):
    """
    Save uploaded file to disk
    Returns: (success, filename or error message)
    """
    if not file or file.filename == '':
        return False, 'No file selected'
    
    # Secure the filename
    original_filename = secure_filename(file.filename)
    
    # Check extension
    if not allowed_file(original_filename, file_type):
        return False, f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS.get(file_type, ALLOWED_EXTENSIONS["all"]))}'
    
    # Check file size
    if not validate_file_size(file, file_type):
        max_mb = MAX_FILE_SIZES.get(file_type, MAX_FILE_SIZES['default']) / (1024 * 1024)
        return False, f'File too large. Maximum size: {max_mb}MB'
    
    # Generate unique filename
    unique_filename = generate_unique_filename(original_filename)
    
    # Ensure upload folder exists
    os.makedirs(upload_folder, exist_ok=True)
    
    # Save file
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)
    
    return True, unique_filename


def delete_file(filename, upload_folder):
    """Delete a file from disk"""
    file_path = os.path.join(upload_folder, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False


def get_file_info(filename, upload_folder):
    """Get information about a file"""
    file_path = os.path.join(upload_folder, filename)
    if not os.path.exists(file_path):
        return None
    
    stat = os.stat(file_path)
    return {
        'filename': filename,
        'size': stat.st_size,
        'extension': get_file_extension(filename),
        'createdAt': datetime.fromtimestamp(stat.st_ctime).isoformat(),
        'modifiedAt': datetime.fromtimestamp(stat.st_mtime).isoformat()
    }


def get_mime_type(filename):
    """Get MIME type for a file"""
    ext = get_file_extension(filename)
    mime_types = {
        'png': 'image/png',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'gif': 'image/gif',
        'webp': 'image/webp',
        'svg': 'image/svg+xml',
        'pdf': 'application/pdf',
        'doc': 'application/msword',
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'xls': 'application/vnd.ms-excel',
        'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'ppt': 'application/vnd.ms-powerpoint',
        'pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'txt': 'text/plain',
        'csv': 'text/csv',
        'zip': 'application/zip',
        'rar': 'application/x-rar-compressed'
    }
    return mime_types.get(ext, 'application/octet-stream')
