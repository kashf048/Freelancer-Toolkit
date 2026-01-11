from datetime import datetime, timedelta
from bson import ObjectId


class TimeEntry:
    """Time Entry model for tracking time spent on projects"""
    
    collection_name = 'time_entries'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new time entry"""
        time_entry = {
            'user_id': ObjectId(user_id),
            'project_id': ObjectId(data['project_id']) if data.get('project_id') else None,
            'client_id': ObjectId(data['client_id']) if data.get('client_id') else None,
            'task_id': data.get('task_id'),  # Optional task reference (string ID)
            'description': data.get('description', ''),
            'date': data.get('date', datetime.utcnow().strftime('%Y-%m-%d')),
            'startTime': data.get('startTime'),
            'endTime': data.get('endTime'),
            'duration': data.get('duration', 0),  # Duration in minutes
            'billable': data.get('billable', True),
            'hourlyRate': data.get('hourlyRate', 0),
            'tags': data.get('tags', []),
            'notes': data.get('notes', ''),
            'status': data.get('status', 'logged'),  # logged, invoiced
            'invoice_id': ObjectId(data['invoice_id']) if data.get('invoice_id') else None,
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(time_entry)
        time_entry['_id'] = result.inserted_id
        return time_entry
    
    def find_by_id(self, entry_id, user_id=None):
        """Find time entry by ID"""
        query = {'_id': ObjectId(entry_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='date', sort_order=-1):
        """Find all time entries for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('project_id'):
                query['project_id'] = ObjectId(filters['project_id'])
            if filters.get('client_id'):
                query['client_id'] = ObjectId(filters['client_id'])
            if filters.get('billable') is not None:
                query['billable'] = filters['billable']
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('date_from'):
                query['date'] = {'$gte': filters['date_from']}
            if filters.get('date_to'):
                if 'date' not in query:
                    query['date'] = {}
                query['date']['$lte'] = filters['date_to']
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def find_by_project(self, project_id, user_id=None, skip=0, limit=100):
        """Find time entries for a project"""
        query = {'project_id': ObjectId(project_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return list(self.collection.find(query).sort('date', -1).skip(skip).limit(limit))
    
    def find_by_date_range(self, user_id, start_date, end_date):
        """Find time entries within a date range"""
        query = {
            'user_id': ObjectId(user_id),
            'date': {
                '$gte': start_date,
                '$lte': end_date
            }
        }
        return list(self.collection.find(query).sort('date', 1))
    
    def count(self, user_id, filters=None):
        """Count time entries for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('project_id'):
                query['project_id'] = ObjectId(filters['project_id'])
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, entry_id, user_id, data):
        """Update a time entry"""
        data['updatedAt'] = datetime.utcnow()
        
        # Convert IDs if present
        if 'project_id' in data and data['project_id']:
            data['project_id'] = ObjectId(data['project_id'])
        if 'client_id' in data and data['client_id']:
            data['client_id'] = ObjectId(data['client_id'])
        if 'invoice_id' in data and data['invoice_id']:
            data['invoice_id'] = ObjectId(data['invoice_id'])
        
        result = self.collection.update_one(
            {'_id': ObjectId(entry_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, entry_id, user_id):
        """Delete a time entry"""
        result = self.collection.delete_one(
            {'_id': ObjectId(entry_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def get_project_summary(self, project_id, user_id=None):
        """Get time tracking summary for a project"""
        match_query = {'project_id': ObjectId(project_id)}
        if user_id:
            match_query['user_id'] = ObjectId(user_id)
        
        pipeline = [
            {'$match': match_query},
            {'$group': {
                '_id': None,
                'totalMinutes': {'$sum': '$duration'},
                'billableMinutes': {'$sum': {'$cond': [{'$eq': ['$billable', True]}, '$duration', 0]}},
                'nonBillableMinutes': {'$sum': {'$cond': [{'$eq': ['$billable', False]}, '$duration', 0]}},
                'totalEntries': {'$sum': 1},
                'totalAmount': {'$sum': {'$cond': [
                    {'$eq': ['$billable', True]},
                    {'$multiply': [{'$divide': ['$duration', 60]}, '$hourlyRate']},
                    0
                ]}}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        if result:
            return {
                'totalHours': result[0].get('totalMinutes', 0) / 60,
                'billableHours': result[0].get('billableMinutes', 0) / 60,
                'nonBillableHours': result[0].get('nonBillableMinutes', 0) / 60,
                'totalEntries': result[0].get('totalEntries', 0),
                'totalAmount': result[0].get('totalAmount', 0)
            }
        return {
            'totalHours': 0,
            'billableHours': 0,
            'nonBillableHours': 0,
            'totalEntries': 0,
            'totalAmount': 0
        }
    
    def get_analytics(self, user_id, date_range='month'):
        """Get time tracking analytics for a user"""
        today = datetime.utcnow()
        
        if date_range == 'week':
            start_date = (today - timedelta(days=7)).strftime('%Y-%m-%d')
        elif date_range == 'year':
            start_date = (today - timedelta(days=365)).strftime('%Y-%m-%d')
        else:  # month
            start_date = (today - timedelta(days=30)).strftime('%Y-%m-%d')
        
        end_date = today.strftime('%Y-%m-%d')
        
        pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'date': {'$gte': start_date, '$lte': end_date}
            }},
            {'$group': {
                '_id': None,
                'totalMinutes': {'$sum': '$duration'},
                'billableMinutes': {'$sum': {'$cond': [{'$eq': ['$billable', True]}, '$duration', 0]}},
                'totalAmount': {'$sum': {'$cond': [
                    {'$eq': ['$billable', True]},
                    {'$multiply': [{'$divide': ['$duration', 60]}, '$hourlyRate']},
                    0
                ]}},
                'totalEntries': {'$sum': 1}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        
        # Get daily breakdown
        daily_pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'date': {'$gte': start_date, '$lte': end_date}
            }},
            {'$group': {
                '_id': '$date',
                'minutes': {'$sum': '$duration'}
            }},
            {'$sort': {'_id': 1}}
        ]
        daily_data = list(self.collection.aggregate(daily_pipeline))
        
        # Get project breakdown
        project_pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'date': {'$gte': start_date, '$lte': end_date},
                'project_id': {'$ne': None}
            }},
            {'$group': {
                '_id': '$project_id',
                'minutes': {'$sum': '$duration'}
            }},
            {'$sort': {'minutes': -1}},
            {'$limit': 5}
        ]
        project_data = list(self.collection.aggregate(project_pipeline))
        
        if result:
            return {
                'totalHours': result[0].get('totalMinutes', 0) / 60,
                'billableHours': result[0].get('billableMinutes', 0) / 60,
                'totalAmount': result[0].get('totalAmount', 0),
                'totalEntries': result[0].get('totalEntries', 0),
                'dailyBreakdown': [{'date': d['_id'], 'hours': d['minutes'] / 60} for d in daily_data],
                'topProjects': [{'project_id': str(p['_id']), 'hours': p['minutes'] / 60} for p in project_data],
                'dateRange': date_range
            }
        
        return {
            'totalHours': 0,
            'billableHours': 0,
            'totalAmount': 0,
            'totalEntries': 0,
            'dailyBreakdown': [],
            'topProjects': [],
            'dateRange': date_range
        }
    
    def to_dict(self, entry):
        """Convert time entry to dictionary"""
        if not entry:
            return None
        
        return {
            'id': str(entry['_id']),
            'project_id': str(entry['project_id']) if entry.get('project_id') else None,
            'client_id': str(entry['client_id']) if entry.get('client_id') else None,
            'task_id': entry.get('task_id'),
            'description': entry.get('description', ''),
            'date': entry.get('date'),
            'startTime': entry.get('startTime'),
            'endTime': entry.get('endTime'),
            'duration': entry.get('duration', 0),
            'billable': entry.get('billable', True),
            'hourlyRate': entry.get('hourlyRate', 0),
            'tags': entry.get('tags', []),
            'notes': entry.get('notes', ''),
            'status': entry.get('status', 'logged'),
            'invoice_id': str(entry['invoice_id']) if entry.get('invoice_id') else None,
            'createdAt': entry.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': entry.get('updatedAt', datetime.utcnow()).isoformat()
        }

