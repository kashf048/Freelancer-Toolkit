from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.user import User

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('', methods=['GET'])
@jwt_required()
def get_settings():
    """Get all user settings"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'profile': {
                'firstName': user.get('firstName', ''),
                'lastName': user.get('lastName', ''),
                'email': user.get('email', ''),
                'phone': user.get('phone', ''),
                'avatar': user.get('avatar'),
                'bio': user.get('bio', ''),
                'website': user.get('website', ''),
                'location': user.get('location', ''),
                'timezone': user.get('timezone', 'UTC'),
                'language': user.get('language', 'en')
            },
            'business': user.get('settings', {}).get('business', {}),
            'notifications': user.get('settings', {}).get('notifications', {}),
            'system': user.get('settings', {}).get('system', {})
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        user_model = User(db)
        
        # Update allowed profile fields
        allowed_fields = ['firstName', 'lastName', 'phone', 'avatar', 'bio', 
                         'website', 'location', 'timezone', 'language']
        
        update_data = {k: v for k, v in data.items() if k in allowed_fields}
        
        success = user_model.update(user_id, update_data)
        if not success:
            return jsonify({'error': 'Failed to update profile'}), 500
        
        user = user_model.find_by_id(user_id)
        
        return jsonify({
            'message': 'Profile updated successfully',
            'profile': {
                'firstName': user.get('firstName', ''),
                'lastName': user.get('lastName', ''),
                'email': user.get('email', ''),
                'phone': user.get('phone', ''),
                'avatar': user.get('avatar'),
                'bio': user.get('bio', ''),
                'website': user.get('website', ''),
                'location': user.get('location', ''),
                'timezone': user.get('timezone', 'UTC'),
                'language': user.get('language', 'en')
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/business', methods=['PUT'])
@jwt_required()
def update_business():
    """Update business settings"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Merge with existing settings
        current_settings = user.get('settings', {})
        current_settings['business'] = {
            **current_settings.get('business', {}),
            **data
        }
        
        success = user_model.update(user_id, {'settings': current_settings})
        if not success:
            return jsonify({'error': 'Failed to update business settings'}), 500
        
        return jsonify({
            'message': 'Business settings updated successfully',
            'business': current_settings['business']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/notifications', methods=['PUT'])
@jwt_required()
def update_notifications():
    """Update notification preferences"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Merge with existing settings
        current_settings = user.get('settings', {})
        current_settings['notifications'] = {
            **current_settings.get('notifications', {}),
            **data
        }
        
        success = user_model.update(user_id, {'settings': current_settings})
        if not success:
            return jsonify({'error': 'Failed to update notification preferences'}), 500
        
        return jsonify({
            'message': 'Notification preferences updated successfully',
            'notifications': current_settings['notifications']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/system', methods=['PUT'])
@jwt_required()
def update_system():
    """Update system preferences"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Merge with existing settings
        current_settings = user.get('settings', {})
        current_settings['system'] = {
            **current_settings.get('system', {}),
            **data
        }
        
        success = user_model.update(user_id, {'settings': current_settings})
        if not success:
            return jsonify({'error': 'Failed to update system preferences'}), 500
        
        return jsonify({
            'message': 'System preferences updated successfully',
            'system': current_settings['system']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('currentPassword') or not data.get('newPassword'):
            return jsonify({'error': 'Current and new passwords are required'}), 400
        
        if len(data['newPassword']) < 8:
            return jsonify({'error': 'New password must be at least 8 characters long'}), 400
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify current password
        if not user_model.verify_password(user, data['currentPassword']):
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Update password
        success = user_model.update_password(user_id, data['newPassword'])
        if not success:
            return jsonify({'error': 'Failed to update password'}), 500
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/security', methods=['PUT'])
@jwt_required()
def update_security():
    """Update security settings (2FA, etc.)"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Update security settings
        current_settings = user.get('settings', {})
        current_settings['security'] = {
            **current_settings.get('security', {}),
            **data
        }
        
        success = user_model.update(user_id, {'settings': current_settings})
        if not success:
            return jsonify({'error': 'Failed to update security settings'}), 500
        
        return jsonify({
            'message': 'Security settings updated successfully',
            'security': current_settings['security']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
