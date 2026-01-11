from datetime import datetime
from bson import ObjectId

class Document:
    """Document model for managing generated documents"""
    
    collection_name = 'documents'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new document"""
        document = {
            'user_id': ObjectId(user_id),
            'client_id': ObjectId(data['client_id']) if data.get('client_id') else None,
            'project_id': ObjectId(data['project_id']) if data.get('project_id') else None,
            'title': data['title'],
            'type': data.get('type', 'proposal'),  # proposal, contract, quote, report, letter
            'content': data.get('content', ''),
            'status': data.get('status', 'Draft'),  # Draft, Final, Sent, Signed
            'clientName': data.get('clientName', ''),
            'clientEmail': data.get('clientEmail', ''),
            'tags': data.get('tags', []),
            'pdfUrl': data.get('pdfUrl'),
            'signedAt': None,
            'sentAt': None,
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(document)
        document['_id'] = result.inserted_id
        return document
    
    def find_by_id(self, document_id, user_id=None):
        """Find document by ID"""
        query = {'_id': ObjectId(document_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='createdAt', sort_order=-1):
        """Find all documents for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('type'):
                query['type'] = filters['type']
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('client_id'):
                query['client_id'] = ObjectId(filters['client_id'])
            if filters.get('search'):
                query['$or'] = [
                    {'title': {'$regex': filters['search'], '$options': 'i'}},
                    {'clientName': {'$regex': filters['search'], '$options': 'i'}}
                ]
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def count(self, user_id, filters=None):
        """Count documents for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('type'):
                query['type'] = filters['type']
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, document_id, user_id, data):
        """Update a document"""
        data['updatedAt'] = datetime.utcnow()
        
        # Convert IDs if present
        if 'client_id' in data and data['client_id']:
            data['client_id'] = ObjectId(data['client_id'])
        if 'project_id' in data and data['project_id']:
            data['project_id'] = ObjectId(data['project_id'])
        
        result = self.collection.update_one(
            {'_id': ObjectId(document_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, document_id, user_id):
        """Delete a document"""
        result = self.collection.delete_one(
            {'_id': ObjectId(document_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def mark_sent(self, document_id, user_id):
        """Mark a document as sent"""
        result = self.collection.update_one(
            {'_id': ObjectId(document_id), 'user_id': ObjectId(user_id)},
            {'$set': {
                'status': 'Sent',
                'sentAt': datetime.utcnow(),
                'updatedAt': datetime.utcnow()
            }}
        )
        return result.modified_count > 0
    
    def to_dict(self, document):
        """Convert document to dictionary"""
        if not document:
            return None
        
        return {
            'id': str(document['_id']),
            'client_id': str(document['client_id']) if document.get('client_id') else None,
            'project_id': str(document['project_id']) if document.get('project_id') else None,
            'title': document.get('title', ''),
            'type': document.get('type', 'proposal'),
            'content': document.get('content', ''),
            'status': document.get('status', 'Draft'),
            'clientName': document.get('clientName', ''),
            'clientEmail': document.get('clientEmail', ''),
            'tags': document.get('tags', []),
            'pdfUrl': document.get('pdfUrl'),
            'signedAt': document.get('signedAt').isoformat() if document.get('signedAt') else None,
            'sentAt': document.get('sentAt').isoformat() if document.get('sentAt') else None,
            'createdAt': document.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': document.get('updatedAt', datetime.utcnow()).isoformat()
        }
