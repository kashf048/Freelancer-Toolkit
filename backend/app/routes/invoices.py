from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.invoice import Invoice
from app.models.client import Client
from app.models.project import Project

invoices_bp = Blueprint('invoices', __name__)

@invoices_bp.route('', methods=['GET'])
@jwt_required()
def get_invoices():
    """Get all invoices for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        client_id = request.args.get('client_id')
        project_id = request.args.get('project_id')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'createdAt')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1
        
        skip = (page - 1) * limit
        
        filters = {}
        if status:
            filters['status'] = status
        if client_id:
            filters['client_id'] = client_id
        if project_id:
            filters['project_id'] = project_id
        if search:
            filters['search'] = search
        
        db = get_db()
        invoice_model = Invoice(db)
        client_model = Client(db)
        
        invoices = invoice_model.find_by_user(
            user_id, 
            filters=filters, 
            skip=skip, 
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = invoice_model.count(user_id, filters)
        
        # Add client info to invoices
        invoices_with_clients = []
        for invoice in invoices:
            invoice_dict = invoice_model.to_dict(invoice)
            if invoice.get('client_id'):
                client = client_model.find_by_id(str(invoice['client_id']))
                if client:
                    invoice_dict['client'] = client_model.to_dict(client)
            invoices_with_clients.append(invoice_dict)
        
        return jsonify({
            'invoices': invoices_with_clients,
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('/<invoice_id>', methods=['GET'])
@jwt_required()
def get_invoice(invoice_id):
    """Get a single invoice by ID"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        invoice_model = Invoice(db)
        client_model = Client(db)
        project_model = Project(db)
        
        invoice = invoice_model.find_by_id(invoice_id, user_id)
        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404
        
        invoice_data = invoice_model.to_dict(invoice)
        
        # Add client info
        if invoice.get('client_id'):
            client = client_model.find_by_id(str(invoice['client_id']))
            if client:
                invoice_data['client'] = client_model.to_dict(client)
        
        # Add project info
        if invoice.get('project_id'):
            project = project_model.find_by_id(str(invoice['project_id']))
            if project:
                invoice_data['project'] = project_model.to_dict(project)
        
        return jsonify({'invoice': invoice_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('', methods=['POST'])
@jwt_required()
def create_invoice():
    """Create a new invoice"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        invoice_model = Invoice(db)
        client_model = Client(db)
        
        # Get client info if client_id provided
        if data.get('client_id'):
            client = client_model.find_by_id(data['client_id'], user_id)
            if client:
                data['clientName'] = client.get('name', '')
                data['clientEmail'] = client.get('email', '')
                addr_parts = [
                    client.get('address', ''),
                    client.get('city', ''),
                    client.get('state', ''),
                    client.get('zipCode', '')
                ]
                data['clientAddress'] = ', '.join([p for p in addr_parts if p])
        
        invoice = invoice_model.create(user_id, data)
        
        return jsonify({
            'message': 'Invoice created successfully',
            'invoice': invoice_model.to_dict(invoice)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('/<invoice_id>', methods=['PUT'])
@jwt_required()
def update_invoice(invoice_id):
    """Update an invoice"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        invoice_model = Invoice(db)
        
        # Check if invoice exists
        invoice = invoice_model.find_by_id(invoice_id, user_id)
        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404
        
        # Update invoice
        success = invoice_model.update(invoice_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to update invoice'}), 500
        
        # Get updated invoice
        updated_invoice = invoice_model.find_by_id(invoice_id, user_id)
        
        return jsonify({
            'message': 'Invoice updated successfully',
            'invoice': invoice_model.to_dict(updated_invoice)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('/<invoice_id>', methods=['DELETE'])
@jwt_required()
def delete_invoice(invoice_id):
    """Delete an invoice"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        invoice_model = Invoice(db)
        
        # Check if invoice exists
        invoice = invoice_model.find_by_id(invoice_id, user_id)
        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404
        
        # Delete invoice
        success = invoice_model.delete(invoice_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to delete invoice'}), 500
        
        return jsonify({'message': 'Invoice deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('/<invoice_id>/mark-paid', methods=['POST'])
@jwt_required()
def mark_invoice_paid(invoice_id):
    """Mark an invoice as paid"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        db = get_db()
        invoice_model = Invoice(db)
        client_model = Client(db)
        
        # Check if invoice exists
        invoice = invoice_model.find_by_id(invoice_id, user_id)
        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404
        
        # Mark as paid
        success = invoice_model.mark_paid(invoice_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to mark invoice as paid'}), 500
        
        # Update client revenue
        if invoice.get('client_id'):
            client_model.update_stats(
                str(invoice['client_id']), 
                revenue_change=invoice.get('total', 0)
            )
        
        # Get updated invoice
        updated_invoice = invoice_model.find_by_id(invoice_id, user_id)
        
        return jsonify({
            'message': 'Invoice marked as paid',
            'invoice': invoice_model.to_dict(updated_invoice)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('/<invoice_id>/send', methods=['POST'])
@jwt_required()
def send_invoice(invoice_id):
    """Send an invoice via email"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        invoice_model = Invoice(db)
        
        # Check if invoice exists
        invoice = invoice_model.find_by_id(invoice_id, user_id)
        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404
        
        # Mark as sent
        success = invoice_model.mark_sent(invoice_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to send invoice'}), 500
        
        # In production, send actual email here
        
        # Get updated invoice
        updated_invoice = invoice_model.find_by_id(invoice_id, user_id)
        
        return jsonify({
            'message': 'Invoice sent successfully',
            'invoice': invoice_model.to_dict(updated_invoice)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoices_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_invoice_stats():
    """Get invoice statistics"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        invoice_model = Invoice(db)
        
        stats = invoice_model.get_stats(user_id)
        
        return jsonify({'stats': stats}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
