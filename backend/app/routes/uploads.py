from flask import Blueprint, request, jsonify, send_from_directory, current_app, redirect
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.file_upload import save_file, delete_file, get_file_info, get_mime_type
from app.utils.cloudinary_helper import upload_to_cloudinary, delete_from_cloudinary
import os

uploads_bp = Blueprint('uploads', __name__)

@uploads_bp.route('/image', methods=['POST'])
@jwt_required()
def upload_image():
    """Upload an image file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Cloudinary upload
        success, result = upload_to_cloudinary(file, 'images', 'image')
        
        if not success:
            return jsonify({'error': result}), 400
            
        return jsonify({
            'message': 'Image uploaded successfully',
            'filename': result.get('public_id'),
            'url': result.get('secure_url')
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@uploads_bp.route('/document', methods=['POST'])
@jwt_required()
def upload_document():
    """Upload a document file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Cloudinary upload (auto resource type for docs)
        success, result = upload_to_cloudinary(file, 'documents', 'auto')
        
        if not success:
            return jsonify({'error': result}), 400
        
        return jsonify({
            'message': 'Document uploaded successfully',
            'filename': result.get('public_id'),
            'url': result.get('secure_url')
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@uploads_bp.route('/avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    """Upload user avatar"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        user_id = get_jwt_identity()
        file = request.files['file']
        
        # Cloudinary upload
        success, result = upload_to_cloudinary(file, 'avatars', 'image')
        
        if not success:
            return jsonify({'error': result}), 400
        
        avatar_url = result.get('secure_url')
        
        # TODO: Update user avatar in DB if needed, though usually frontend sends a separate Profile Update request
        
        return jsonify({
            'message': 'Avatar uploaded successfully',
            'filename': result.get('public_id'),
            'url': avatar_url
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Legacy Support: Serve local files if they exist
@uploads_bp.route('/images/<filename>', methods=['GET'])
def serve_image(filename):
    """Serve uploaded image (Local fallback)"""
    upload_folder = os.path.join(current_app.root_path, 'uploads', 'images')
    return send_from_directory(upload_folder, filename)


@uploads_bp.route('/documents/<filename>', methods=['GET'])
@jwt_required()
def serve_document(filename):
    """Serve uploaded document (Local fallback)"""
    upload_folder = os.path.join(current_app.root_path, 'uploads', 'documents')
    return send_from_directory(upload_folder, filename)


@uploads_bp.route('/avatars/<filename>', methods=['GET'])
def serve_avatar(filename):
    """Serve avatar image (Local fallback)"""
    upload_folder = os.path.join(current_app.root_path, 'uploads', 'avatars')
    return send_from_directory(upload_folder, filename)


@uploads_bp.route('/<file_type>/<filename>', methods=['DELETE'])
@jwt_required()
def delete_uploaded_file(file_type, filename):
    """Delete an uploaded file (tries Cloudinary first, then local)"""
    try:
        if file_type not in ['images', 'documents', 'avatars']:
            return jsonify({'error': 'Invalid file type'}), 400
            
        # Try deleting from Cloudinary first
        # filename acts as public_id here if it came from Cloudinary
        if delete_from_cloudinary(filename, 'image' if file_type != 'documents' else 'raw'):
             return jsonify({'message': 'File deleted successfully'}), 200

        # Fallback to local delete
        upload_folder = os.path.join(current_app.root_path, 'uploads', file_type)
        if delete_file(filename, upload_folder):
            return jsonify({'message': 'File deleted successfully'}), 200
        else:
            return jsonify({'error': 'File not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@uploads_bp.route('/<file_type>/<filename>/info', methods=['GET'])
@jwt_required()
def get_uploaded_file_info(file_type, filename):
    """Get information about an uploaded file"""
    # This is tricky with Cloudinary if we don't store metadata. 
    # For now, we assume if it's not local, it's external.
    try:
        if file_type not in ['images', 'documents', 'avatars']:
            return jsonify({'error': 'Invalid file type'}), 400
        
        upload_folder = os.path.join(current_app.root_path, 'uploads', file_type)
        
        # Check local
        if os.path.exists(os.path.join(upload_folder, filename)):
            info = get_file_info(filename, upload_folder)
            if info:
                info['mimeType'] = get_mime_type(filename)
                info['url'] = f'/api/uploads/{file_type}/{filename}'
                return jsonify({'file': info}), 200
        
        # If not local, we assume it's Cloudinary, but we might not have info unless we query Cloudinary API
        # preventing 404 if we know it's a valid ID might be hard without DB lookup.
        # But this endpoint seems to be "Get info by filename".
        
        return jsonify({'error': 'File not found or is stored remotely'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
