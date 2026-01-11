from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.event import Event

events_bp = Blueprint('events', __name__)

@events_bp.route('', methods=['GET'])
@jwt_required()
def get_events():
    """Get all events for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 100, type=int)
        event_type = request.args.get('type')
        status = request.args.get('status')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        client_id = request.args.get('client_id')
        project_id = request.args.get('project_id')
        sort_by = request.args.get('sort_by', 'date')
        sort_order = 1 if request.args.get('sort_order', 'asc') == 'asc' else -1
        
        skip = (page - 1) * limit
        
        filters = {}
        if event_type:
            filters['type'] = event_type
        if status:
            filters['status'] = status
        if date_from:
            filters['date_from'] = date_from
        if date_to:
            filters['date_to'] = date_to
        if client_id:
            filters['client_id'] = client_id
        if project_id:
            filters['project_id'] = project_id
        
        db = get_db()
        event_model = Event(db)
        
        events = event_model.find_by_user(
            user_id, 
            filters=filters, 
            skip=skip, 
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = event_model.count(user_id, filters)
        
        return jsonify({
            'events': [event_model.to_dict(e) for e in events],
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@events_bp.route('/<event_id>', methods=['GET'])
@jwt_required()
def get_event(event_id):
    """Get a single event by ID"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        event_model = Event(db)
        
        event = event_model.find_by_id(event_id, user_id)
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        return jsonify({'event': event_model.to_dict(event)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@events_bp.route('', methods=['POST'])
@jwt_required()
def create_event():
    """Create a new event"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('title'):
            return jsonify({'error': 'Event title is required'}), 400
        
        if not data.get('date'):
            return jsonify({'error': 'Event date is required'}), 400
        
        db = get_db()
        event_model = Event(db)
        
        event = event_model.create(user_id, data)
        
        return jsonify({
            'message': 'Event created successfully',
            'event': event_model.to_dict(event)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@events_bp.route('/<event_id>', methods=['PUT'])
@jwt_required()
def update_event(event_id):
    """Update an event"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        event_model = Event(db)
        
        # Check if event exists
        event = event_model.find_by_id(event_id, user_id)
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        # Update event
        success = event_model.update(event_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to update event'}), 500
        
        # Get updated event
        updated_event = event_model.find_by_id(event_id, user_id)
        
        return jsonify({
            'message': 'Event updated successfully',
            'event': event_model.to_dict(updated_event)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@events_bp.route('/<event_id>', methods=['DELETE'])
@jwt_required()
def delete_event(event_id):
    """Delete an event"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        event_model = Event(db)
        
        # Check if event exists
        event = event_model.find_by_id(event_id, user_id)
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        # Delete event
        success = event_model.delete(event_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to delete event'}), 500
        
        return jsonify({'message': 'Event deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@events_bp.route('/<event_id>/complete', methods=['POST'])
@jwt_required()
def complete_event(event_id):
    """Mark an event as completed"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        event_model = Event(db)
        
        # Check if event exists
        event = event_model.find_by_id(event_id, user_id)
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        # Mark as completed
        success = event_model.mark_completed(event_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to complete event'}), 500
        
        # Get updated event
        updated_event = event_model.find_by_id(event_id, user_id)
        
        return jsonify({
            'message': 'Event marked as completed',
            'event': event_model.to_dict(updated_event)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@events_bp.route('/range', methods=['GET'])
@jwt_required()
def get_events_by_range():
    """Get events within a date range"""
    try:
        user_id = get_jwt_identity()
        
        start_date = request.args.get('start')
        end_date = request.args.get('end')
        
        if not start_date or not end_date:
            return jsonify({'error': 'Start and end dates are required'}), 400
        
        db = get_db()
        event_model = Event(db)
        
        events = event_model.find_by_date_range(user_id, start_date, end_date)
        
        return jsonify({
            'events': [event_model.to_dict(e) for e in events]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
