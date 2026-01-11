from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.time_entry import TimeEntry
from app.models.project import Project
from datetime import datetime

time_tracking_bp = Blueprint('time_tracking', __name__)


@time_tracking_bp.route('', methods=['GET'])
@jwt_required()
def get_time_entries():
    """Get all time entries for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        project_id = request.args.get('project_id')
        client_id = request.args.get('client_id')
        billable = request.args.get('billable')
        status = request.args.get('status')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        sort_by = request.args.get('sort_by', 'date')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1
        
        skip = (page - 1) * limit
        
        filters = {}
        if project_id:
            filters['project_id'] = project_id
        if client_id:
            filters['client_id'] = client_id
        if billable is not None:
            filters['billable'] = billable.lower() == 'true'
        if status:
            filters['status'] = status
        if date_from:
            filters['date_from'] = date_from
        if date_to:
            filters['date_to'] = date_to
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        entries = time_entry_model.find_by_user(
            user_id,
            filters=filters,
            skip=skip,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = time_entry_model.count(user_id, filters)
        
        return jsonify({
            'timeEntries': [time_entry_model.to_dict(e) for e in entries],
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/<entry_id>', methods=['GET'])
@jwt_required()
def get_time_entry(entry_id):
    """Get a single time entry by ID"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        entry = time_entry_model.find_by_id(entry_id, user_id)
        if not entry:
            return jsonify({'error': 'Time entry not found'}), 404
        
        return jsonify({'timeEntry': time_entry_model.to_dict(entry)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('', methods=['POST'])
@jwt_required()
def create_time_entry():
    """Create a new time entry"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('duration') and not (data.get('startTime') and data.get('endTime')):
            return jsonify({'error': 'Duration or start/end time is required'}), 400
        
        # Calculate duration from start/end time if not provided
        if not data.get('duration') and data.get('startTime') and data.get('endTime'):
            try:
                start = datetime.strptime(data['startTime'], '%H:%M')
                end = datetime.strptime(data['endTime'], '%H:%M')
                data['duration'] = int((end - start).total_seconds() / 60)
            except ValueError:
                pass
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        project_model = Project(db)
        
        # Get client_id from project if not provided
        if data.get('project_id') and not data.get('client_id'):
            project = project_model.find_by_id(data['project_id'], user_id)
            if project and project.get('client_id'):
                data['client_id'] = str(project['client_id'])
        
        entry = time_entry_model.create(user_id, data)
        
        return jsonify({
            'message': 'Time entry created successfully',
            'timeEntry': time_entry_model.to_dict(entry)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/<entry_id>', methods=['PUT'])
@jwt_required()
def update_time_entry(entry_id):
    """Update a time entry"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        # Check if entry exists
        entry = time_entry_model.find_by_id(entry_id, user_id)
        if not entry:
            return jsonify({'error': 'Time entry not found'}), 404
        
        # Recalculate duration if times changed
        if data.get('startTime') and data.get('endTime'):
            try:
                start = datetime.strptime(data['startTime'], '%H:%M')
                end = datetime.strptime(data['endTime'], '%H:%M')
                data['duration'] = int((end - start).total_seconds() / 60)
            except ValueError:
                pass
        
        # Update entry
        success = time_entry_model.update(entry_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to update time entry'}), 500
        
        # Get updated entry
        updated_entry = time_entry_model.find_by_id(entry_id, user_id)
        
        return jsonify({
            'message': 'Time entry updated successfully',
            'timeEntry': time_entry_model.to_dict(updated_entry)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/<entry_id>', methods=['DELETE'])
@jwt_required()
def delete_time_entry(entry_id):
    """Delete a time entry"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        # Check if entry exists
        entry = time_entry_model.find_by_id(entry_id, user_id)
        if not entry:
            return jsonify({'error': 'Time entry not found'}), 404
        
        # Delete entry
        success = time_entry_model.delete(entry_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to delete time entry'}), 500
        
        return jsonify({'message': 'Time entry deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/project/<project_id>', methods=['GET'])
@jwt_required()
def get_project_time_entries(project_id):
    """Get time entries for a specific project"""
    try:
        user_id = get_jwt_identity()
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        skip = (page - 1) * limit
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        entries = time_entry_model.find_by_project(project_id, user_id, skip, limit)
        
        return jsonify({
            'timeEntries': [time_entry_model.to_dict(e) for e in entries]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/project/<project_id>/summary', methods=['GET'])
@jwt_required()
def get_project_time_summary(project_id):
    """Get time tracking summary for a project"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        summary = time_entry_model.get_project_summary(project_id, user_id)
        
        return jsonify({'summary': summary}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/analytics', methods=['GET'])
@jwt_required()
def get_time_analytics():
    """Get time tracking analytics"""
    try:
        user_id = get_jwt_identity()
        date_range = request.args.get('range', 'month')
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        analytics = time_entry_model.get_analytics(user_id, date_range)
        
        return jsonify({'analytics': analytics}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/timer/start', methods=['POST'])
@jwt_required()
def start_timer():
    """Start a timer (creates an entry with start time)"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        # Create entry with current time as start
        now = datetime.utcnow()
        entry_data = {
            'project_id': data.get('project_id'),
            'client_id': data.get('client_id'),
            'task_id': data.get('task_id'),
            'description': data.get('description', ''),
            'date': now.strftime('%Y-%m-%d'),
            'startTime': now.strftime('%H:%M'),
            'duration': 0,
            'billable': data.get('billable', True),
            'hourlyRate': data.get('hourlyRate', 0),
            'status': 'running'  # Special status for active timers
        }
        
        entry = time_entry_model.create(user_id, entry_data)
        
        return jsonify({
            'message': 'Timer started',
            'timeEntry': time_entry_model.to_dict(entry)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/timer/<entry_id>/stop', methods=['POST'])
@jwt_required()
def stop_timer(entry_id):
    """Stop a running timer"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        # Get the running entry
        entry = time_entry_model.find_by_id(entry_id, user_id)
        if not entry:
            return jsonify({'error': 'Time entry not found'}), 404
        
        if entry.get('status') != 'running':
            return jsonify({'error': 'Timer is not running'}), 400
        
        # Calculate duration
        now = datetime.utcnow()
        start_time = entry.get('startTime')
        if start_time:
            try:
                start = datetime.strptime(start_time, '%H:%M')
                end_time = now.strftime('%H:%M')
                end = datetime.strptime(end_time, '%H:%M')
                duration = int((end - start).total_seconds() / 60)
                if duration < 0:  # Handle overnight timers
                    duration += 24 * 60
            except ValueError:
                duration = 0
        else:
            duration = 0
        
        # Update entry
        update_data = {
            'endTime': now.strftime('%H:%M'),
            'duration': duration,
            'status': 'logged'
        }
        
        time_entry_model.update(entry_id, user_id, update_data)
        updated_entry = time_entry_model.find_by_id(entry_id, user_id)
        
        return jsonify({
            'message': 'Timer stopped',
            'timeEntry': time_entry_model.to_dict(updated_entry)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@time_tracking_bp.route('/running', methods=['GET'])
@jwt_required()
def get_running_timers():
    """Get all running timers"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        time_entry_model = TimeEntry(db)
        
        entries = time_entry_model.find_by_user(
            user_id,
            filters={'status': 'running'}
        )
        
        return jsonify({
            'runningTimers': [time_entry_model.to_dict(e) for e in entries]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
