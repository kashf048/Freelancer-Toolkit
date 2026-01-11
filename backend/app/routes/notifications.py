from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.notification import Notification

notifications_bp = Blueprint('notifications', __name__)


@notifications_bp.route('', methods=['GET'])
@jwt_required()
def get_notifications():
    """Get all notifications for the current user"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        is_read = request.args.get('isRead')
        category = request.args.get('category')
        
        skip = (page - 1) * limit
        filters = {}
        if is_read is not None:
            filters['isRead'] = is_read.lower() == 'true'
        if category:
            filters['category'] = category
        
        db = get_db()
        notification_model = Notification(db)
        
        notifications = notification_model.find_by_user(user_id, filters=filters, skip=skip, limit=limit)
        total = notification_model.count(user_id, filters)
        unread_count = notification_model.count_unread(user_id)
        
        return jsonify({
            'notifications': [notification_model.to_dict(n) for n in notifications],
            'total': total,
            'unreadCount': unread_count,
            'page': page,
            'limit': limit
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notifications_bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_count():
    try:
        user_id = get_jwt_identity()
        db = get_db()
        notification_model = Notification(db)
        count = notification_model.count_unread(user_id)
        return jsonify({'unreadCount': count}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notifications_bp.route('/<notification_id>/read', methods=['PUT'])
@jwt_required()
def mark_as_read(notification_id):
    try:
        user_id = get_jwt_identity()
        db = get_db()
        notification_model = Notification(db)
        
        success = notification_model.mark_as_read(notification_id, user_id)
        if not success:
            return jsonify({'error': 'Notification not found'}), 404
        
        notification = notification_model.find_by_id(notification_id, user_id)
        return jsonify({
            'message': 'Notification marked as read',
            'notification': notification_model.to_dict(notification)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notifications_bp.route('/read-all', methods=['PUT'])
@jwt_required()
def mark_all_as_read():
    try:
        user_id = get_jwt_identity()
        category = request.args.get('category')
        db = get_db()
        notification_model = Notification(db)
        count = notification_model.mark_all_as_read(user_id, category)
        return jsonify({'message': f'{count} notifications marked as read', 'count': count}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notifications_bp.route('/<notification_id>', methods=['DELETE'])
@jwt_required()
def delete_notification(notification_id):
    try:
        user_id = get_jwt_identity()
        db = get_db()
        notification_model = Notification(db)
        
        success = notification_model.delete(notification_id, user_id)
        if not success:
            return jsonify({'error': 'Notification not found'}), 404
        
        return jsonify({'message': 'Notification deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notifications_bp.route('/clear-read', methods=['DELETE'])
@jwt_required()
def clear_read_notifications():
    try:
        user_id = get_jwt_identity()
        db = get_db()
        notification_model = Notification(db)
        count = notification_model.delete_all_read(user_id)
        return jsonify({'message': f'{count} read notifications deleted', 'count': count}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
