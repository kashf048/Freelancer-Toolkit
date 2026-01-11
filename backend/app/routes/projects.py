from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.project import Project
from app.models.client import Client

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('', methods=['GET'])
@jwt_required()
def get_projects():
    """Get all projects for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        priority = request.args.get('priority')
        client_id = request.args.get('client_id')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'createdAt')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1
        
        skip = (page - 1) * limit
        
        filters = {}
        if status:
            filters['status'] = status
        if priority:
            filters['priority'] = priority
        if client_id:
            filters['client_id'] = client_id
        if search:
            filters['search'] = search
        
        db = get_db()
        project_model = Project(db)
        client_model = Client(db)
        
        projects = project_model.find_by_user(
            user_id, 
            filters=filters, 
            skip=skip, 
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = project_model.count(user_id, filters)
        
        # Add client info to projects
        projects_with_clients = []
        for project in projects:
            project_dict = project_model.to_dict(project)
            if project.get('client_id'):
                client = client_model.find_by_id(str(project['client_id']))
                if client:
                    project_dict['client'] = client_model.to_dict(client)
            projects_with_clients.append(project_dict)
        
        return jsonify({
            'projects': projects_with_clients,
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('/<project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    """Get a single project by ID"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        project_model = Project(db)
        client_model = Client(db)
        
        project = project_model.find_by_id(project_id, user_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        project_data = project_model.to_dict(project)
        
        # Add client info
        if project.get('client_id'):
            client = client_model.find_by_id(str(project['client_id']))
            if client:
                project_data['client'] = client_model.to_dict(client)
        
        return jsonify({'project': project_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('', methods=['POST'])
@jwt_required()
def create_project():
    """Create a new project"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({'error': 'Project name is required'}), 400
        
        db = get_db()
        project_model = Project(db)
        client_model = Client(db)
        
        project = project_model.create(user_id, data)
        
        # Update client project count
        if data.get('client_id'):
            client_model.update_stats(data['client_id'], project_change=1)
        
        return jsonify({
            'message': 'Project created successfully',
            'project': project_model.to_dict(project)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('/<project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    """Update a project"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        project_model = Project(db)
        
        # Check if project exists
        project = project_model.find_by_id(project_id, user_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Update project
        success = project_model.update(project_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to update project'}), 500
        
        # Get updated project
        updated_project = project_model.find_by_id(project_id, user_id)
        
        return jsonify({
            'message': 'Project updated successfully',
            'project': project_model.to_dict(updated_project)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('/<project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    """Delete a project"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        project_model = Project(db)
        client_model = Client(db)
        
        # Check if project exists
        project = project_model.find_by_id(project_id, user_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Update client project count
        if project.get('client_id'):
            client_model.update_stats(str(project['client_id']), project_change=-1)
        
        # Delete project
        success = project_model.delete(project_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to delete project'}), 500
        
        return jsonify({'message': 'Project deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('/<project_id>/milestones', methods=['POST'])
@jwt_required()
def add_milestone(project_id):
    """Add a milestone to a project"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('title'):
            return jsonify({'error': 'Milestone title is required'}), 400
        
        db = get_db()
        project_model = Project(db)
        
        success = project_model.add_milestone(project_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to add milestone'}), 500
        
        project = project_model.find_by_id(project_id, user_id)
        
        return jsonify({
            'message': 'Milestone added successfully',
            'project': project_model.to_dict(project)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('/<project_id>/tasks', methods=['POST'])
@jwt_required()
def add_task(project_id):
    """Add a task to a project"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('title'):
            return jsonify({'error': 'Task title is required'}), 400
        
        db = get_db()
        project_model = Project(db)
        
        success = project_model.add_task(project_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to add task'}), 500
        
        project = project_model.find_by_id(project_id, user_id)
        
        return jsonify({
            'message': 'Task added successfully',
            'project': project_model.to_dict(project)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@projects_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_project_stats():
    """Get project statistics"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        project_model = Project(db)
        
        stats = project_model.get_stats(user_id)
        
        return jsonify({'stats': stats}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
