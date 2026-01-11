from datetime import datetime
from bson import ObjectId

class Tool:
    """Tool model for admin tool management"""
    
    collection_name = 'tools'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, data):
        """Create a new tool"""
        tool = {
            'name': data['name'],
            'description': data.get('description', ''),
            'category': data.get('category', 'general'),
            'icon': data.get('icon', 'tool'),
            'status': data.get('status', 'active'),  # active, inactive, beta
            'version': data.get('version', '1.0.0'),
            'isPremium': data.get('isPremium', False),
            'isNew': data.get('isNew', True),
            'settings': data.get('settings', {}),
            'usage': {
                'total': 0,
                'lastUsed': None
            },
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(tool)
        tool['_id'] = result.inserted_id
        return tool
    
    def find_by_id(self, tool_id):
        """Find tool by ID"""
        return self.collection.find_one({'_id': ObjectId(tool_id)})
    
    def find_all(self, filters=None, skip=0, limit=100, sort_by='name', sort_order=1):
        """Find all tools"""
        query = {}
        
        if filters:
            if filters.get('category'):
                query['category'] = filters['category']
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('search'):
                query['$or'] = [
                    {'name': {'$regex': filters['search'], '$options': 'i'}},
                    {'description': {'$regex': filters['search'], '$options': 'i'}}
                ]
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def count(self, filters=None):
        """Count tools"""
        query = {}
        if filters:
            if filters.get('category'):
                query['category'] = filters['category']
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, tool_id, data):
        """Update a tool"""
        data['updatedAt'] = datetime.utcnow()
        
        result = self.collection.update_one(
            {'_id': ObjectId(tool_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, tool_id):
        """Delete a tool"""
        result = self.collection.delete_one({'_id': ObjectId(tool_id)})
        return result.deleted_count > 0
    
    def toggle_status(self, tool_id):
        """Toggle tool active status"""
        tool = self.find_by_id(tool_id)
        if tool:
            new_status = 'inactive' if tool.get('status') == 'active' else 'active'
            self.update(tool_id, {'status': new_status})
            return new_status
        return None
    
    def increment_usage(self, tool_id):
        """Increment tool usage counter"""
        self.collection.update_one(
            {'_id': ObjectId(tool_id)},
            {
                '$inc': {'usage.total': 1},
                '$set': {'usage.lastUsed': datetime.utcnow()}
            }
        )
    
    def get_categories(self):
        """Get all unique categories"""
        return self.collection.distinct('category')
    
    def to_dict(self, tool):
        """Convert tool to dictionary"""
        if not tool:
            return None
        
        return {
            'id': str(tool['_id']),
            'name': tool.get('name', ''),
            'description': tool.get('description', ''),
            'category': tool.get('category', 'general'),
            'icon': tool.get('icon', 'tool'),
            'status': tool.get('status', 'active'),
            'version': tool.get('version', '1.0.0'),
            'isPremium': tool.get('isPremium', False),
            'isNew': tool.get('isNew', True),
            'settings': tool.get('settings', {}),
            'usage': tool.get('usage', {'total': 0, 'lastUsed': None}),
            'createdAt': tool.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': tool.get('updatedAt', datetime.utcnow()).isoformat()
        }
