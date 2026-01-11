from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app import get_db
from app.models.user import User

def admin_required(fn):
    """Decorator to require admin privileges"""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        db = get_db()
        user_model = User(db)
        user = user_model.find_by_id(user_id)
        
        if not user or not user.get('isAdmin', False):
            return jsonify({'error': 'Admin privileges required'}), 403
        
        return fn(*args, **kwargs)
    return wrapper


def get_current_user():
    """Get the current authenticated user"""
    user_id = get_jwt_identity()
    if not user_id:
        return None
    
    db = get_db()
    user_model = User(db)
    return user_model.find_by_id(user_id)
