from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.user import User
from app.models.client import Client
from app.models.project import Project
from app.models.invoice import Invoice
from app.models.tool import Tool
from functools import wraps

admin_bp = Blueprint('admin', __name__)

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


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard():
    """Get admin dashboard statistics"""
    try:
        db = get_db()
        user_model = User(db)
        client_model = Client(db)
        project_model = Project(db)
        invoice_model = Invoice(db)
        tool_model = Tool(db)
        
        # Get counts
        total_users = user_model.count()
        active_users = user_model.count({'isActive': True})
        total_clients = db.clients.count_documents({})
        total_projects = db.projects.count_documents({})
        total_invoices = db.invoices.count_documents({})
        total_tools = tool_model.count()
        
        # Get revenue stats
        revenue_pipeline = [
            {'$match': {'status': 'Paid'}},
            {'$group': {
                '_id': None,
                'totalRevenue': {'$sum': '$total'}
            }}
        ]
        revenue_result = list(db.invoices.aggregate(revenue_pipeline))
        total_revenue = revenue_result[0]['totalRevenue'] if revenue_result else 0
        
        return jsonify({
            'stats': {
                'totalUsers': total_users,
                'activeUsers': active_users,
                'totalClients': total_clients,
                'totalProjects': total_projects,
                'totalInvoices': total_invoices,
                'totalTools': total_tools,
                'totalRevenue': total_revenue
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """Get all users"""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        role = request.args.get('role')
        search = request.args.get('search')
        
        skip = (page - 1) * limit
        
        db = get_db()
        user_model = User(db)
        
        # Build query
        query = {}
        if status == 'active':
            query['isActive'] = True
        elif status == 'inactive':
            query['isActive'] = False
        if role == 'admin':
            query['isAdmin'] = True
        elif role == 'user':
            query['isAdmin'] = False
        
        users = user_model.get_all(query, skip, limit)
        total = user_model.count(query)
        
        return jsonify({
            'users': [user_model.to_dict(u) for u in users],
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """Delete a user"""
    try:
        db = get_db()
        user_model = User(db)
        
        # Prevent self-deletion
        current_user_id = get_jwt_identity()
        if user_id == current_user_id:
            return jsonify({'error': 'Cannot delete your own account'}), 400
        
        success = user_model.delete(user_id)
        if not success:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<user_id>/role', methods=['PUT'])
@admin_required
def update_user_role(user_id):
    """Update user role"""
    try:
        data = request.get_json()
        
        if not data.get('role'):
            return jsonify({'error': 'Role is required'}), 400
        
        db = get_db()
        user_model = User(db)
        
        success = user_model.update(user_id, {'role': data['role']})
        if not success:
            return jsonify({'error': 'User not found'}), 404
        
        user = user_model.find_by_id(user_id)
        
        return jsonify({
            'message': 'User role updated successfully',
            'user': user_model.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<user_id>/toggle-status', methods=['PUT'])
@admin_required
def toggle_user_status(user_id):
    """Toggle user active status"""
    try:
        db = get_db()
        user_model = User(db)
        
        # Prevent self-deactivation
        current_user_id = get_jwt_identity()
        if user_id == current_user_id:
            return jsonify({'error': 'Cannot deactivate your own account'}), 400
        
        new_status = user_model.toggle_status(user_id)
        if new_status is None:
            return jsonify({'error': 'User not found'}), 404
        
        user = user_model.find_by_id(user_id)
        
        return jsonify({
            'message': f"User {'activated' if new_status else 'deactivated'} successfully",
            'user': user_model.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<user_id>/toggle-admin', methods=['PUT'])
@admin_required
def toggle_user_admin(user_id):
    """Toggle user admin status"""
    try:
        db = get_db()
        user_model = User(db)
        
        # Prevent self-demotion
        current_user_id = get_jwt_identity()
        if user_id == current_user_id:
            return jsonify({'error': 'Cannot remove your own admin privileges'}), 400
        
        new_status = user_model.toggle_admin(user_id)
        if new_status is None:
            return jsonify({'error': 'User not found'}), 404
        
        user = user_model.find_by_id(user_id)
        
        return jsonify({
            'message': f"Admin privileges {'granted' if new_status else 'revoked'} successfully",
            'user': user_model.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/tools', methods=['GET'])
@admin_required
def get_tools():
    """Get all tools"""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        category = request.args.get('category')
        status = request.args.get('status')
        search = request.args.get('search')
        
        skip = (page - 1) * limit
        
        filters = {}
        if category:
            filters['category'] = category
        if status:
            filters['status'] = status
        if search:
            filters['search'] = search
        
        db = get_db()
        tool_model = Tool(db)
        
        tools = tool_model.find_all(filters, skip, limit)
        total = tool_model.count(filters)
        categories = tool_model.get_categories()
        
        return jsonify({
            'tools': [tool_model.to_dict(t) for t in tools],
            'categories': categories,
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/tools', methods=['POST'])
@admin_required
def create_tool():
    """Create a new tool"""
    try:
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({'error': 'Tool name is required'}), 400
        
        db = get_db()
        tool_model = Tool(db)
        
        tool = tool_model.create(data)
        
        return jsonify({
            'message': 'Tool created successfully',
            'tool': tool_model.to_dict(tool)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/tools/<tool_id>', methods=['PUT'])
@admin_required
def update_tool(tool_id):
    """Update a tool"""
    try:
        data = request.get_json()
        
        db = get_db()
        tool_model = Tool(db)
        
        success = tool_model.update(tool_id, data)
        if not success:
            return jsonify({'error': 'Tool not found'}), 404
        
        tool = tool_model.find_by_id(tool_id)
        
        return jsonify({
            'message': 'Tool updated successfully',
            'tool': tool_model.to_dict(tool)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/tools/<tool_id>', methods=['DELETE'])
@admin_required
def delete_tool(tool_id):
    """Delete a tool"""
    try:
        db = get_db()
        tool_model = Tool(db)
        
        success = tool_model.delete(tool_id)
        if not success:
            return jsonify({'error': 'Tool not found'}), 404
        
        return jsonify({'message': 'Tool deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/tools/<tool_id>/toggle-status', methods=['PUT'])
@admin_required
def toggle_tool_status(tool_id):
    """Toggle tool active status"""
    try:
        db = get_db()
        tool_model = Tool(db)
        
        new_status = tool_model.toggle_status(tool_id)
        if new_status is None:
            return jsonify({'error': 'Tool not found'}), 404
        
        tool = tool_model.find_by_id(tool_id)
        
        return jsonify({
            'message': f"Tool {'activated' if new_status == 'active' else 'deactivated'} successfully",
            'tool': tool_model.to_dict(tool)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/analytics', methods=['GET'])
@admin_required
def get_analytics():
    """Get admin analytics"""
    try:
        db = get_db()
        
        # User growth over time
        user_pipeline = [
            {'$group': {
                '_id': {
                    'year': {'$year': '$createdAt'},
                    'month': {'$month': '$createdAt'}
                },
                'count': {'$sum': 1}
            }},
            {'$sort': {'_id.year': 1, '_id.month': 1}},
            {'$limit': 12}
        ]
        user_growth = list(db.users.aggregate(user_pipeline))
        
        # Revenue by month
        revenue_pipeline = [
            {'$match': {'status': 'Paid'}},
            {'$group': {
                '_id': {
                    'year': {'$year': '$paidDate'},
                    'month': {'$month': '$paidDate'}
                },
                'revenue': {'$sum': '$total'}
            }},
            {'$sort': {'_id.year': 1, '_id.month': 1}},
            {'$limit': 12}
        ]
        # Note: paidDate might be string, adjust if needed
        
        # Project status distribution
        project_pipeline = [
            {'$group': {
                '_id': '$status',
                'count': {'$sum': 1}
            }}
        ]
        project_stats = list(db.projects.aggregate(project_pipeline))
        
        return jsonify({
            'analytics': {
                'userGrowth': user_growth,
                'projectStats': project_stats
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/settings', methods=['GET'])
@admin_required
def get_system_settings():
    """Get system settings"""
    try:
        db = get_db()
        
        settings = db.system_settings.find_one({'_id': 'global'})
        
        if not settings:
            # Default settings
            settings = {
                'siteName': 'Freelancer Toolkit',
                'siteDescription': 'Professional toolkit for freelancers',
                'allowRegistration': True,
                'requireEmailVerification': False,
                'defaultCurrency': 'USD',
                'maintenanceMode': False,
                'smtpSettings': {
                    'host': '',
                    'port': 587,
                    'username': '',
                    'password': ''
                }
            }
        
        # Remove MongoDB _id
        if '_id' in settings:
            del settings['_id']
        
        return jsonify({'settings': settings}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/settings', methods=['PUT'])
@admin_required
def update_system_settings():
    """Update system settings"""
    try:
        data = request.get_json()
        
        db = get_db()
        
        db.system_settings.update_one(
            {'_id': 'global'},
            {'$set': data},
            upsert=True
        )
        
        return jsonify({
            'message': 'System settings updated successfully',
            'settings': data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
