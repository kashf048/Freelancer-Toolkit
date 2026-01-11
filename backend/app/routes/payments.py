from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.payment import Payment
from app.models.invoice import Invoice

payments_bp = Blueprint('payments', __name__)

@payments_bp.route('', methods=['GET'])
@jwt_required()
def get_payments():
    """Get all payments for the current user"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        method = request.args.get('method')
        client_id = request.args.get('client_id')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        sort_by = request.args.get('sort_by', 'createdAt')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1
        
        skip = (page - 1) * limit
        
        filters = {}
        if status:
            filters['status'] = status
        if method:
            filters['method'] = method
        if client_id:
            filters['client_id'] = client_id
        if date_from:
            filters['date_from'] = date_from
        if date_to:
            filters['date_to'] = date_to
        
        db = get_db()
        payment_model = Payment(db)
        
        payments = payment_model.find_by_user(
            user_id, 
            filters=filters, 
            skip=skip, 
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total = payment_model.count(user_id, filters)
        
        return jsonify({
            'payments': [payment_model.to_dict(p) for p in payments],
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@payments_bp.route('/create-intent', methods=['POST'])
@jwt_required()
def create_payment_intent():
    """Create a payment intent for Stripe"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('invoice_id'):
            return jsonify({'error': 'Invoice ID is required'}), 400
        
        db = get_db()
        invoice_model = Invoice(db)
        payment_model = Payment(db)
        
        # Get invoice
        invoice = invoice_model.find_by_id(data['invoice_id'], user_id)
        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404
        
        # In production, create actual Stripe payment intent here
        # For now, return mock data
        payment_intent = {
            'id': f"pi_{invoice['_id']}",
            'client_secret': f"pi_{invoice['_id']}_secret",
            'amount': invoice.get('total', 0) * 100,  # Convert to cents
            'currency': 'usd',
            'status': 'requires_payment_method'
        }
        
        # Create payment record
        payment_data = {
            'invoice_id': data['invoice_id'],
            'client_id': str(invoice.get('client_id')) if invoice.get('client_id') else None,
            'amount': invoice.get('total', 0),
            'stripePaymentIntentId': payment_intent['id'],
            'status': 'pending'
        }
        payment = payment_model.create(user_id, payment_data)
        
        return jsonify({
            'paymentIntent': payment_intent,
            'payment': payment_model.to_dict(payment)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@payments_bp.route('/confirm', methods=['POST'])
@jwt_required()
def confirm_payment():
    """Confirm a payment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('payment_id'):
            return jsonify({'error': 'Payment ID is required'}), 400
        
        db = get_db()
        payment_model = Payment(db)
        invoice_model = Invoice(db)
        
        # Get payment
        payment = payment_model.find_by_id(data['payment_id'], user_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        # Mark payment as completed
        payment_model.mark_completed(data['payment_id'], user_id)
        
        # Mark invoice as paid
        if payment.get('invoice_id'):
            invoice_model.mark_paid(str(payment['invoice_id']), user_id, {
                'amountPaid': payment.get('amount', 0),
                'paymentMethod': payment.get('method', 'card')
            })
        
        # Get updated payment
        updated_payment = payment_model.find_by_id(data['payment_id'], user_id)
        
        return jsonify({
            'message': 'Payment confirmed successfully',
            'payment': payment_model.to_dict(updated_payment)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@payments_bp.route('/webhook', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhooks"""
    try:
        payload = request.get_data()
        sig_header = request.headers.get('Stripe-Signature')
        
        # In production, verify the webhook signature and process events
        # For now, return success
        
        return jsonify({'received': True}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@payments_bp.route('/analytics', methods=['GET'])
@jwt_required()
def get_payment_analytics():
    """Get payment analytics"""
    try:
        user_id = get_jwt_identity()
        date_range = request.args.get('range', 'month')
        
        db = get_db()
        payment_model = Payment(db)
        
        analytics = payment_model.get_analytics(user_id, date_range)
        
        return jsonify({'analytics': analytics}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@payments_bp.route('/record', methods=['POST'])
@jwt_required()
def record_payment():
    """Manually record a payment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('amount'):
            return jsonify({'error': 'Amount is required'}), 400
        
        db = get_db()
        payment_model = Payment(db)
        invoice_model = Invoice(db)
        
        # Create payment record
        payment = payment_model.create(user_id, {
            **data,
            'status': 'completed'
        })
        
        # Mark invoice as paid if invoice_id provided
        if data.get('invoice_id'):
            invoice_model.mark_paid(data['invoice_id'], user_id, {
                'amountPaid': data['amount'],
                'paymentMethod': data.get('method', 'other')
            })
        
        return jsonify({
            'message': 'Payment recorded successfully',
            'payment': payment_model.to_dict(payment)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
