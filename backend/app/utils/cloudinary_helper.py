import cloudinary
import cloudinary.uploader
import cloudinary.api
from flask import current_app
import os

def init_cloudinary(app):
    """Initialize Cloudinary configuration"""
    cloudinary.config(
        cloud_name=app.config.get('CLOUDINARY_CLOUD_NAME') or os.getenv('CLOUDINARY_CLOUD_NAME'),
        api_key=app.config.get('CLOUDINARY_API_KEY') or os.getenv('CLOUDINARY_API_KEY'),
        api_secret=app.config.get('CLOUDINARY_API_SECRET') or os.getenv('CLOUDINARY_API_SECRET')
    )

def upload_to_cloudinary(file, folder, resource_type='auto'):
    """
    Upload a file to Cloudinary
    
    Args:
        file: File object from request.files
        folder: Folder name in Cloudinary (e.g., 'avatars', 'documents')
        resource_type: Type of resource ('image', 'raw', 'auto')
        
    Returns:
        dict: Result from Cloudinary upload
    """
    try:
        if not file:
            return None, "No file provided"

        # Upload file to Cloudinary
        result = cloudinary.uploader.upload(
            file,
            folder=f"freelancer_toolkit/{folder}",
            resource_type=resource_type
        )
        
        return True, result
    except Exception as e:
        return False, str(e)

def delete_from_cloudinary(public_id, resource_type='image'):
    """
    Delete a file from Cloudinary
    
    Args:
        public_id: Public ID of the file in Cloudinary
        resource_type: Type of resource
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        result = cloudinary.uploader.destroy(public_id, resource_type=resource_type)
        return result.get('result') == 'ok'
    except Exception as e:
        print(f"Error deleting from Cloudinary: {str(e)}")
        return False
