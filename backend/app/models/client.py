from datetime import datetime
from bson import ObjectId

class Client:
    """Client model for managing freelancer clients"""
    
    collection_name = 'clients'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new client"""
        client = {
            'user_id': ObjectId(user_id),
            'name': data['name'],
            'email': data.get('email', ''),
            'phone': data.get('phone', ''),
            'company': data.get('company', ''),
            'website': data.get('website', ''),
            'address': data.get('address', ''),
            'city': data.get('city', ''),
            'state': data.get('state', ''),
            'zipCode': data.get('zipCode', ''),
            'country': data.get('country', ''),
            'notes': data.get('notes', ''),
            'status': data.get('status', 'Active'),  # Active, Inactive
            'tags': data.get('tags', []),
            'avatar': data.get('avatar', None),
            'totalRevenue': 0,
            'totalProjects': 0,
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(client)
        client['_id'] = result.inserted_id
        return client
    
    def find_by_id(self, client_id, user_id=None):
        """Find client by ID"""
        query = {'_id': ObjectId(client_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='createdAt', sort_order=-1):
        """Find all clients for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('search'):
                query['$or'] = [
                    {'name': {'$regex': filters['search'], '$options': 'i'}},
                    {'email': {'$regex': filters['search'], '$options': 'i'}},
                    {'company': {'$regex': filters['search'], '$options': 'i'}}
                ]
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def count(self, user_id, filters=None):
        """Count clients for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, client_id, user_id, data):
        """Update a client"""
        data['updatedAt'] = datetime.utcnow()
        result = self.collection.update_one(
            {'_id': ObjectId(client_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, client_id, user_id):
        """Delete a client"""
        result = self.collection.delete_one(
            {'_id': ObjectId(client_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def update_stats(self, client_id, revenue_change=0, project_change=0):
        """Update client statistics"""
        self.collection.update_one(
            {'_id': ObjectId(client_id)},
            {
                '$inc': {
                    'totalRevenue': revenue_change,
                    'totalProjects': project_change
                },
                '$set': {'updatedAt': datetime.utcnow()}
            }
        )
    
    def get_stats(self, user_id):
        """Get client statistics for a user"""
        pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {
                '_id': None,
                'total': {'$sum': 1},
                'active': {'$sum': {'$cond': [{'$eq': ['$status', 'Active']}, 1, 0]}},
                'inactive': {'$sum': {'$cond': [{'$eq': ['$status', 'Inactive']}, 1, 0]}},
                'totalRevenue': {'$sum': '$totalRevenue'}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        if result:
            return result[0]
        return {'total': 0, 'active': 0, 'inactive': 0, 'totalRevenue': 0}
    
    def to_dict(self, client):
        """Convert client document to dictionary"""
        if not client:
            return None
        
        return {
            'id': str(client['_id']),
            'name': client.get('name', ''),
            'email': client.get('email', ''),
            'phone': client.get('phone', ''),
            'company': client.get('company', ''),
            'website': client.get('website', ''),
            'address': client.get('address', ''),
            'city': client.get('city', ''),
            'state': client.get('state', ''),
            'zipCode': client.get('zipCode', ''),
            'country': client.get('country', ''),
            'notes': client.get('notes', ''),
            'status': client.get('status', 'Active'),
            'tags': client.get('tags', []),
            'avatar': client.get('avatar'),
            'totalRevenue': client.get('totalRevenue', 0),
            'totalProjects': client.get('totalProjects', 0),
            'createdAt': client.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': client.get('updatedAt', datetime.utcnow()).isoformat()
        }
