from datetime import datetime
from bson import ObjectId

class Project:
    """Project model for managing freelancer projects"""
    
    collection_name = 'projects'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new project"""
        project = {
            'user_id': ObjectId(user_id),
            'client_id': ObjectId(data['client_id']) if data.get('client_id') else None,
            'name': data['name'],
            'description': data.get('description', ''),
            'status': data.get('status', 'Planning'),  # Planning, In Progress, On Hold, Completed, Cancelled
            'priority': data.get('priority', 'Medium'),  # Low, Medium, High
            'startDate': data.get('startDate'),
            'endDate': data.get('endDate'),
            'deadline': data.get('deadline'),
            'budget': data.get('budget', 0),
            'spent': data.get('spent', 0),
            'progress': data.get('progress', 0),
            'tags': data.get('tags', []),
            'milestones': data.get('milestones', []),
            'tasks': data.get('tasks', []),
            'files': data.get('files', []),
            'notes': data.get('notes', ''),
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(project)
        project['_id'] = result.inserted_id
        return project
    
    def find_by_id(self, project_id, user_id=None):
        """Find project by ID"""
        query = {'_id': ObjectId(project_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='createdAt', sort_order=-1):
        """Find all projects for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('priority'):
                query['priority'] = filters['priority']
            if filters.get('client_id'):
                query['client_id'] = ObjectId(filters['client_id'])
            if filters.get('search'):
                query['$or'] = [
                    {'name': {'$regex': filters['search'], '$options': 'i'}},
                    {'description': {'$regex': filters['search'], '$options': 'i'}}
                ]
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def find_by_client(self, client_id, user_id=None):
        """Find all projects for a client"""
        query = {'client_id': ObjectId(client_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return list(self.collection.find(query))
    
    def count(self, user_id, filters=None):
        """Count projects for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, project_id, user_id, data):
        """Update a project"""
        data['updatedAt'] = datetime.utcnow()
        
        # Convert client_id if present
        if 'client_id' in data and data['client_id']:
            data['client_id'] = ObjectId(data['client_id'])
        
        result = self.collection.update_one(
            {'_id': ObjectId(project_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, project_id, user_id):
        """Delete a project"""
        result = self.collection.delete_one(
            {'_id': ObjectId(project_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def add_milestone(self, project_id, user_id, milestone):
        """Add a milestone to a project"""
        milestone['id'] = str(ObjectId())
        milestone['createdAt'] = datetime.utcnow().isoformat()
        milestone['completed'] = False
        
        result = self.collection.update_one(
            {'_id': ObjectId(project_id), 'user_id': ObjectId(user_id)},
            {
                '$push': {'milestones': milestone},
                '$set': {'updatedAt': datetime.utcnow()}
            }
        )
        return result.modified_count > 0
    
    def add_task(self, project_id, user_id, task):
        """Add a task to a project"""
        task['id'] = str(ObjectId())
        task['createdAt'] = datetime.utcnow().isoformat()
        task['completed'] = False
        
        result = self.collection.update_one(
            {'_id': ObjectId(project_id), 'user_id': ObjectId(user_id)},
            {
                '$push': {'tasks': task},
                '$set': {'updatedAt': datetime.utcnow()}
            }
        )
        return result.modified_count > 0
    
    def get_stats(self, user_id):
        """Get project statistics for a user"""
        pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {
                '_id': None,
                'total': {'$sum': 1},
                'planning': {'$sum': {'$cond': [{'$eq': ['$status', 'Planning']}, 1, 0]}},
                'inProgress': {'$sum': {'$cond': [{'$eq': ['$status', 'In Progress']}, 1, 0]}},
                'onHold': {'$sum': {'$cond': [{'$eq': ['$status', 'On Hold']}, 1, 0]}},
                'completed': {'$sum': {'$cond': [{'$eq': ['$status', 'Completed']}, 1, 0]}},
                'cancelled': {'$sum': {'$cond': [{'$eq': ['$status', 'Cancelled']}, 1, 0]}},
                'totalBudget': {'$sum': '$budget'},
                'totalSpent': {'$sum': '$spent'}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        if result:
            return result[0]
        return {
            'total': 0, 'planning': 0, 'inProgress': 0, 'onHold': 0,
            'completed': 0, 'cancelled': 0, 'totalBudget': 0, 'totalSpent': 0
        }
    
    def to_dict(self, project, include_client=False):
        """Convert project document to dictionary"""
        if not project:
            return None
        
        result = {
            'id': str(project['_id']),
            'client_id': str(project['client_id']) if project.get('client_id') else None,
            'name': project.get('name', ''),
            'description': project.get('description', ''),
            'status': project.get('status', 'Planning'),
            'priority': project.get('priority', 'Medium'),
            'startDate': project.get('startDate'),
            'endDate': project.get('endDate'),
            'deadline': project.get('deadline'),
            'budget': project.get('budget', 0),
            'spent': project.get('spent', 0),
            'progress': project.get('progress', 0),
            'tags': project.get('tags', []),
            'milestones': project.get('milestones', []),
            'tasks': project.get('tasks', []),
            'files': project.get('files', []),
            'notes': project.get('notes', ''),
            'createdAt': project.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': project.get('updatedAt', datetime.utcnow()).isoformat()
        }
        
        return result
