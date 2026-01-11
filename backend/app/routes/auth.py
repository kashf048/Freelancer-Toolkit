from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import get_db
from app.models.user import User
from email_validator import validate_email, EmailNotValidError
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Validate email format
        try:
            valid = validate_email(data['email'])
            data['email'] = valid.email
        except EmailNotValidError as e:
            return jsonify({'error': str(e)}), 400
        
        # Validate password length
        if len(data['password']) < 8:
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        db = get_db()
        user_model = User(db)
        
        # Check if user already exists
        existing_user = user_model.find_by_email(data['email'])
        if existing_user:
            return jsonify({'error': 'User with this email already exists'}), 409
        
        # Create user
        user = user_model.create(data)
        
        # Generate token
        access_token = create_access_token(
            identity=str(user['_id']),
            expires_delta=timedelta(days=1)
        )
        
        return jsonify({
            'message': 'User created successfully',
            'token': access_token,
            'user': user_model.to_dict(user)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        db = get_db()
        user_model = User(db)
        
        # Find user
        user = user_model.find_by_email(data['email'])
        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not user_model.verify_password(user, data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Check if user is active
        if not user.get('isActive', True):
            return jsonify({'error': 'Your account has been deactivated'}), 403
        
        # Generate token
        access_token = create_access_token(
            identity=str(user['_id']),
            expires_delta=timedelta(days=1)
        )
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'user': user_model.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current logged-in user"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': user_model.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset"""
    try:
        data = request.get_json()
        
        if not data.get('email'):
            return jsonify({'error': 'Email is required'}), 400
        
        db = get_db()
        user_model = User(db)
        
        user = user_model.find_by_email(data['email'])
        
        # Always return success to prevent email enumeration
        # In production, send actual reset email here
        
        return jsonify({
            'message': 'If an account exists with this email, a password reset link has been sent'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password with token"""
    try:
        data = request.get_json()
        
        if not data.get('token') or not data.get('password'):
            return jsonify({'error': 'Token and new password are required'}), 400
        
        if len(data['password']) < 8:
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        # In production, validate the reset token and update password
        # For now, return success
        
        return jsonify({
            'message': 'Password has been reset successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/register', methods=['POST'])
def register():
    """Alias for signup - for compatibility"""
    return signup()

@auth_bp.route('/google', methods=['POST'])
def google_login():
    """Login with Google OAuth"""
    try:
        data = request.get_json()
        token = data.get('token')
        
        if not token:
            return jsonify({'error': 'Token is required'}), 400
            
        # Verify token with Google
        import requests
        google_response = requests.get(
            'https://www.googleapis.com/oauth2/v3/userinfo',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        if google_response.status_code != 200:
            return jsonify({'error': 'Invalid Google token'}), 401
            
        google_data = google_response.json()
        email = google_data.get('email')
        
        if not email:
            return jsonify({'error': 'Could not retrieve email from Google'}), 400
            
        db = get_db()
        user_model = User(db)
        
        # Check if user exists
        user = user_model.find_by_email(email)
        
        if not user:
            # Create new user
            new_user_data = {
                'email': email,
                'firstName': google_data.get('given_name', ''),
                'lastName': google_data.get('family_name', ''),
                'password': 'GOOGLE_OAUTH_LOGIN_' + token[:10], # Dummy password, user should not log in with password unless they reset it
                'agreeToTerms': True,
                'provider': 'google'
            }
            user = user_model.create(new_user_data)
        
        # Check if user is active
        if not user.get('isActive', True):
            return jsonify({'error': 'Your account has been deactivated'}), 403
            
        # Generate token
        access_token = create_access_token(
            identity=str(user['_id']),
            expires_delta=timedelta(days=1)
        )
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'user': user_model.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
