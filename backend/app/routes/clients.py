from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.client import Client
from app.models.project import Project
from app.models.invoice import Invoice

clients_bp = Blueprint('clients', __name__)

@clients_bp.route('', methods=['GET'])
@jwt_required()
def get_clients():
    """Get all clients for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'createdAt')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1
        
        skip = (page - 1) * limit
        
        filters = {}
        if status:
            filters['status'] = status
        if search:
            filters['search'] = search
        
        db = get_db()
        client_model = Client(db)
        
        clients = client_model.find_by_user(
            user_id, 
            filters=filters, 
            skip=skip, 
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = client_model.count(user_id, filters)
        
        return jsonify({
            'clients': [client_model.to_dict(c) for c in clients],
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/<client_id>', methods=['GET'])
@jwt_required()
def get_client(client_id):
    """Get a single client by ID"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        client_model = Client(db)
        project_model = Project(db)
        invoice_model = Invoice(db)
        
        client = client_model.find_by_id(client_id, user_id)
        if not client:
            return jsonify({'error': 'Client not found'}), 404
        
        # Get related projects and invoices
        projects = project_model.find_by_client(client_id, user_id)
        invoices = invoice_model.find_by_client(client_id, user_id)
        
        client_data = client_model.to_dict(client)
        client_data['projects'] = [project_model.to_dict(p) for p in projects]
        client_data['invoices'] = [invoice_model.to_dict(i) for i in invoices]
        
        return jsonify({'client': client_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('', methods=['POST'])
@jwt_required()
def create_client():
    """Create a new client"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({'error': 'Client name is required'}), 400
        
        db = get_db()
        client_model = Client(db)
        
        client = client_model.create(user_id, data)
        
        return jsonify({
            'message': 'Client created successfully',
            'client': client_model.to_dict(client)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/<client_id>', methods=['PUT'])
@jwt_required()
def update_client(client_id):
    """Update a client"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        client_model = Client(db)
        
        # Check if client exists
        client = client_model.find_by_id(client_id, user_id)
        if not client:
            return jsonify({'error': 'Client not found'}), 404
        
        # Update client
        success = client_model.update(client_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to update client'}), 500
        
        # Get updated client
        updated_client = client_model.find_by_id(client_id, user_id)
        
        return jsonify({
            'message': 'Client updated successfully',
            'client': client_model.to_dict(updated_client)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/<client_id>', methods=['DELETE'])
@jwt_required()
def delete_client(client_id):
    """Delete a client"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        client_model = Client(db)
        
        # Check if client exists
        client = client_model.find_by_id(client_id, user_id)
        if not client:
            return jsonify({'error': 'Client not found'}), 404
        
        # Delete client
        success = client_model.delete(client_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to delete client'}), 500
        
        return jsonify({'message': 'Client deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_client_stats():
    """Get client statistics"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        client_model = Client(db)
        
        stats = client_model.get_stats(user_id)
        
        return jsonify({'stats': stats}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
