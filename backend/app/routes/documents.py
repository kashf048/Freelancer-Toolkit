from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.document import Document

documents_bp = Blueprint('documents', __name__)

@documents_bp.route('', methods=['GET'])
@jwt_required()
def get_documents():
    """Get all documents for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        doc_type = request.args.get('type')
        status = request.args.get('status')
        client_id = request.args.get('client_id')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'createdAt')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1
        
        skip = (page - 1) * limit
        
        filters = {}
        if doc_type:
            filters['type'] = doc_type
        if status:
            filters['status'] = status
        if client_id:
            filters['client_id'] = client_id
        if search:
            filters['search'] = search
        
        db = get_db()
        document_model = Document(db)
        
        documents = document_model.find_by_user(
            user_id, 
            filters=filters, 
            skip=skip, 
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = document_model.count(user_id, filters)
        
        return jsonify({
            'documents': [document_model.to_dict(d) for d in documents],
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@documents_bp.route('/<document_id>', methods=['GET'])
@jwt_required()
def get_document(document_id):
    """Get a single document by ID"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        document_model = Document(db)
        
        document = document_model.find_by_id(document_id, user_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        return jsonify({'document': document_model.to_dict(document)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@documents_bp.route('', methods=['POST'])
@jwt_required()
def create_document():
    """Create a new document"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('title'):
            return jsonify({'error': 'Document title is required'}), 400
        
        db = get_db()
        document_model = Document(db)
        
        document = document_model.create(user_id, data)
        
        return jsonify({
            'message': 'Document created successfully',
            'document': document_model.to_dict(document)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@documents_bp.route('/<document_id>', methods=['PUT'])
@jwt_required()
def update_document(document_id):
    """Update a document"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        db = get_db()
        document_model = Document(db)
        
        # Check if document exists
        document = document_model.find_by_id(document_id, user_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Update document
        success = document_model.update(document_id, user_id, data)
        if not success:
            return jsonify({'error': 'Failed to update document'}), 500
        
        # Get updated document
        updated_document = document_model.find_by_id(document_id, user_id)
        
        return jsonify({
            'message': 'Document updated successfully',
            'document': document_model.to_dict(updated_document)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@documents_bp.route('/<document_id>', methods=['DELETE'])
@jwt_required()
def delete_document(document_id):
    """Delete a document"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        document_model = Document(db)
        
        # Check if document exists
        document = document_model.find_by_id(document_id, user_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Delete document
        success = document_model.delete(document_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to delete document'}), 500
        
        return jsonify({'message': 'Document deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@documents_bp.route('/<document_id>/generate-pdf', methods=['POST'])
@jwt_required()
def generate_pdf(document_id):
    """Generate PDF for a document"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        document_model = Document(db)
        
        # Check if document exists
        document = document_model.find_by_id(document_id, user_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # In production, generate actual PDF here
        # For now, return a mock URL
        pdf_url = f"/api/documents/{document_id}/pdf"
        
        # Update document with PDF URL
        document_model.update(document_id, user_id, {'pdfUrl': pdf_url})
        
        return jsonify({
            'message': 'PDF generated successfully',
            'pdfUrl': pdf_url
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@documents_bp.route('/<document_id>/send', methods=['POST'])
@jwt_required()
def send_document(document_id):
    """Send a document via email"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        document_model = Document(db)
        
        # Check if document exists
        document = document_model.find_by_id(document_id, user_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Mark as sent
        success = document_model.mark_sent(document_id, user_id)
        if not success:
            return jsonify({'error': 'Failed to send document'}), 500
        
        # In production, send actual email here
        
        # Get updated document
        updated_document = document_model.find_by_id(document_id, user_id)
        
        return jsonify({
            'message': 'Document sent successfully',
            'document': document_model.to_dict(updated_document)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
