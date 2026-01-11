from datetime import datetime
from bson import ObjectId

class Payment:
    """Payment model for tracking payments"""
    
    collection_name = 'payments'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new payment record"""
        payment = {
            'user_id': ObjectId(user_id),
            'invoice_id': ObjectId(data['invoice_id']) if data.get('invoice_id') else None,
            'client_id': ObjectId(data['client_id']) if data.get('client_id') else None,
            'amount': data.get('amount', 0),
            'currency': data.get('currency', 'USD'),
            'method': data.get('method', 'card'),  # card, bank_transfer, paypal, cash, other
            'status': data.get('status', 'pending'),  # pending, completed, failed, refunded
            'stripePaymentIntentId': data.get('stripePaymentIntentId'),
            'stripeChargeId': data.get('stripeChargeId'),
            'transactionId': data.get('transactionId'),
            'description': data.get('description', ''),
            'notes': data.get('notes', ''),
            'metadata': data.get('metadata', {}),
            'paidAt': data.get('paidAt'),
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(payment)
        payment['_id'] = result.inserted_id
        return payment
    
    def find_by_id(self, payment_id, user_id=None):
        """Find payment by ID"""
        query = {'_id': ObjectId(payment_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_invoice(self, invoice_id, user_id=None):
        """Find payments for an invoice"""
        query = {'invoice_id': ObjectId(invoice_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return list(self.collection.find(query))
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='createdAt', sort_order=-1):
        """Find all payments for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('method'):
                query['method'] = filters['method']
            if filters.get('client_id'):
                query['client_id'] = ObjectId(filters['client_id'])
            if filters.get('date_from'):
                query['paidAt'] = {'$gte': filters['date_from']}
            if filters.get('date_to'):
                if 'paidAt' not in query:
                    query['paidAt'] = {}
                query['paidAt']['$lte'] = filters['date_to']
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def count(self, user_id, filters=None):
        """Count payments for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, payment_id, user_id, data):
        """Update a payment record"""
        data['updatedAt'] = datetime.utcnow()
        
        result = self.collection.update_one(
            {'_id': ObjectId(payment_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def mark_completed(self, payment_id, user_id):
        """Mark a payment as completed"""
        result = self.collection.update_one(
            {'_id': ObjectId(payment_id), 'user_id': ObjectId(user_id)},
            {'$set': {
                'status': 'completed',
                'paidAt': datetime.utcnow(),
                'updatedAt': datetime.utcnow()
            }}
        )
        return result.modified_count > 0
    
    def get_analytics(self, user_id, date_range='month'):
        """Get payment analytics for a user"""
        pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'status': 'completed'
            }},
            {'$group': {
                '_id': None,
                'totalRevenue': {'$sum': '$amount'},
                'totalPayments': {'$sum': 1},
                'avgPayment': {'$avg': '$amount'}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        
        # Get payments by method
        method_pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'status': 'completed'
            }},
            {'$group': {
                '_id': '$method',
                'count': {'$sum': 1},
                'total': {'$sum': '$amount'}
            }}
        ]
        
        methods_result = list(self.collection.aggregate(method_pipeline))
        methods = {item['_id']: {'count': item['count'], 'total': item['total']} for item in methods_result}
        
        if result:
            return {
                'totalRevenue': result[0].get('totalRevenue', 0),
                'totalPayments': result[0].get('totalPayments', 0),
                'avgPayment': result[0].get('avgPayment', 0),
                'byMethod': methods
            }
        
        return {
            'totalRevenue': 0,
            'totalPayments': 0,
            'avgPayment': 0,
            'byMethod': {}
        }
    
    def to_dict(self, payment):
        """Convert payment to dictionary"""
        if not payment:
            return None
        
        return {
            'id': str(payment['_id']),
            'invoice_id': str(payment['invoice_id']) if payment.get('invoice_id') else None,
            'client_id': str(payment['client_id']) if payment.get('client_id') else None,
            'amount': payment.get('amount', 0),
            'currency': payment.get('currency', 'USD'),
            'method': payment.get('method', 'card'),
            'status': payment.get('status', 'pending'),
            'stripePaymentIntentId': payment.get('stripePaymentIntentId'),
            'transactionId': payment.get('transactionId'),
            'description': payment.get('description', ''),
            'notes': payment.get('notes', ''),
            'paidAt': payment.get('paidAt').isoformat() if payment.get('paidAt') else None,
            'createdAt': payment.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': payment.get('updatedAt', datetime.utcnow()).isoformat()
        }
