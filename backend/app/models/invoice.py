from datetime import datetime
from bson import ObjectId

class Invoice:
    """Invoice model for managing freelancer invoices"""
    
    collection_name = 'invoices'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
        self.counter_collection = db['counters']
    
    def _get_next_invoice_number(self, user_id, prefix='INV'):
        """Generate next invoice number"""
        counter = self.counter_collection.find_one_and_update(
            {'_id': f'invoice_{user_id}'},
            {'$inc': {'seq': 1}},
            upsert=True,
            return_document=True
        )
        
        year = datetime.utcnow().year
        seq = counter.get('seq', 1)
        return f"{prefix}-{year}-{seq:04d}"
    
    def create(self, user_id, data):
        """Create a new invoice"""
        # Generate invoice number
        number = self._get_next_invoice_number(user_id, data.get('prefix', 'INV'))
        
        invoice = {
            'user_id': ObjectId(user_id),
            'client_id': ObjectId(data['client_id']) if data.get('client_id') else None,
            'project_id': ObjectId(data['project_id']) if data.get('project_id') else None,
            'number': number,
            'status': data.get('status', 'Draft'),  # Draft, Sent, Paid, Overdue, Cancelled
            'issueDate': data.get('issueDate', datetime.utcnow().isoformat()),
            'dueDate': data.get('dueDate'),
            'paidDate': data.get('paidDate'),
            'items': data.get('items', []),
            'subtotal': data.get('subtotal', 0),
            'tax': data.get('tax', 0),
            'taxRate': data.get('taxRate', 0),
            'discount': data.get('discount', 0),
            'total': data.get('total', 0),
            'amountPaid': data.get('amountPaid', 0),
            'notes': data.get('notes', ''),
            'terms': data.get('terms', ''),
            'footer': data.get('footer', ''),
            'paymentLink': data.get('paymentLink'),
            'stripePaymentIntentId': data.get('stripePaymentIntentId'),
            'clientName': data.get('clientName', ''),
            'clientEmail': data.get('clientEmail', ''),
            'clientAddress': data.get('clientAddress', ''),
            'sentAt': None,
            'viewedAt': None,
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(invoice)
        invoice['_id'] = result.inserted_id
        return invoice
    
    def find_by_id(self, invoice_id, user_id=None):
        """Find invoice by ID"""
        query = {'_id': ObjectId(invoice_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_number(self, number, user_id=None):
        """Find invoice by number"""
        query = {'number': number}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='createdAt', sort_order=-1):
        """Find all invoices for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('client_id'):
                query['client_id'] = ObjectId(filters['client_id'])
            if filters.get('project_id'):
                query['project_id'] = ObjectId(filters['project_id'])
            if filters.get('search'):
                query['$or'] = [
                    {'number': {'$regex': filters['search'], '$options': 'i'}},
                    {'clientName': {'$regex': filters['search'], '$options': 'i'}}
                ]
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def find_by_client(self, client_id, user_id=None):
        """Find all invoices for a client"""
        query = {'client_id': ObjectId(client_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return list(self.collection.find(query))
    
    def count(self, user_id, filters=None):
        """Count invoices for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, invoice_id, user_id, data):
        """Update an invoice"""
        data['updatedAt'] = datetime.utcnow()
        
        # Convert IDs if present
        if 'client_id' in data and data['client_id']:
            data['client_id'] = ObjectId(data['client_id'])
        if 'project_id' in data and data['project_id']:
            data['project_id'] = ObjectId(data['project_id'])
        
        result = self.collection.update_one(
            {'_id': ObjectId(invoice_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, invoice_id, user_id):
        """Delete an invoice"""
        result = self.collection.delete_one(
            {'_id': ObjectId(invoice_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def mark_paid(self, invoice_id, user_id, payment_data=None):
        """Mark an invoice as paid"""
        update_data = {
            'status': 'Paid',
            'paidDate': datetime.utcnow().isoformat(),
            'updatedAt': datetime.utcnow()
        }
        
        if payment_data:
            if payment_data.get('amountPaid'):
                update_data['amountPaid'] = payment_data['amountPaid']
            if payment_data.get('paymentMethod'):
                update_data['paymentMethod'] = payment_data['paymentMethod']
        
        result = self.collection.update_one(
            {'_id': ObjectId(invoice_id), 'user_id': ObjectId(user_id)},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    def mark_sent(self, invoice_id, user_id):
        """Mark an invoice as sent"""
        result = self.collection.update_one(
            {'_id': ObjectId(invoice_id), 'user_id': ObjectId(user_id)},
            {'$set': {
                'status': 'Sent',
                'sentAt': datetime.utcnow(),
                'updatedAt': datetime.utcnow()
            }}
        )
        return result.modified_count > 0
    
    def get_stats(self, user_id):
        """Get invoice statistics for a user"""
        pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {
                '_id': None,
                'total': {'$sum': 1},
                'draft': {'$sum': {'$cond': [{'$eq': ['$status', 'Draft']}, 1, 0]}},
                'sent': {'$sum': {'$cond': [{'$eq': ['$status', 'Sent']}, 1, 0]}},
                'paid': {'$sum': {'$cond': [{'$eq': ['$status', 'Paid']}, 1, 0]}},
                'overdue': {'$sum': {'$cond': [{'$eq': ['$status', 'Overdue']}, 1, 0]}},
                'cancelled': {'$sum': {'$cond': [{'$eq': ['$status', 'Cancelled']}, 1, 0]}},
                'totalAmount': {'$sum': '$total'},
                'paidAmount': {'$sum': {'$cond': [{'$eq': ['$status', 'Paid']}, '$total', 0]}},
                'pendingAmount': {'$sum': {'$cond': [{'$in': ['$status', ['Sent', 'Overdue']]}, '$total', 0]}}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        if result:
            return result[0]
        return {
            'total': 0, 'draft': 0, 'sent': 0, 'paid': 0, 'overdue': 0, 'cancelled': 0,
            'totalAmount': 0, 'paidAmount': 0, 'pendingAmount': 0
        }
    
    def to_dict(self, invoice):
        """Convert invoice document to dictionary"""
        if not invoice:
            return None
        
        return {
            'id': str(invoice['_id']),
            'client_id': str(invoice['client_id']) if invoice.get('client_id') else None,
            'project_id': str(invoice['project_id']) if invoice.get('project_id') else None,
            'number': invoice.get('number', ''),
            'status': invoice.get('status', 'Draft'),
            'issueDate': invoice.get('issueDate'),
            'dueDate': invoice.get('dueDate'),
            'paidDate': invoice.get('paidDate'),
            'items': invoice.get('items', []),
            'subtotal': invoice.get('subtotal', 0),
            'tax': invoice.get('tax', 0),
            'taxRate': invoice.get('taxRate', 0),
            'discount': invoice.get('discount', 0),
            'total': invoice.get('total', 0),
            'amountPaid': invoice.get('amountPaid', 0),
            'notes': invoice.get('notes', ''),
            'terms': invoice.get('terms', ''),
            'footer': invoice.get('footer', ''),
            'paymentLink': invoice.get('paymentLink'),
            'clientName': invoice.get('clientName', ''),
            'clientEmail': invoice.get('clientEmail', ''),
            'clientAddress': invoice.get('clientAddress', ''),
            'sentAt': invoice.get('sentAt').isoformat() if invoice.get('sentAt') else None,
            'viewedAt': invoice.get('viewedAt').isoformat() if invoice.get('viewedAt') else None,
            'createdAt': invoice.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': invoice.get('updatedAt', datetime.utcnow()).isoformat()
        }
