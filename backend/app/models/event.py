from datetime import datetime
from bson import ObjectId

class Event:
    """Event model for calendar events"""
    
    collection_name = 'events'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new event"""
        event = {
            'user_id': ObjectId(user_id),
            'client_id': ObjectId(data['client_id']) if data.get('client_id') else None,
            'project_id': ObjectId(data['project_id']) if data.get('project_id') else None,
            'title': data['title'],
            'description': data.get('description', ''),
            'type': data.get('type', 'meeting'),  # meeting, deadline, milestone, reminder, task
            'date': data.get('date'),
            'startTime': data.get('startTime'),
            'endTime': data.get('endTime'),
            'duration': data.get('duration', 60),  # in minutes
            'location': data.get('location', ''),
            'isAllDay': data.get('isAllDay', False),
            'isRecurring': data.get('isRecurring', False),
            'recurrence': data.get('recurrence'),  # {frequency, interval, until, count}
            'reminder': data.get('reminder', 30),  # minutes before
            'status': data.get('status', 'scheduled'),  # scheduled, completed, cancelled
            'priority': data.get('priority', 'medium'),  # low, medium, high
            'attendees': data.get('attendees', []),
            'color': data.get('color', '#3b82f6'),
            'notes': data.get('notes', ''),
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(event)
        event['_id'] = result.inserted_id
        return event
    
    def find_by_id(self, event_id, user_id=None):
        """Find event by ID"""
        query = {'_id': ObjectId(event_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=100, sort_by='date', sort_order=1):
        """Find all events for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('type'):
                query['type'] = filters['type']
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('date_from'):
                query['date'] = {'$gte': filters['date_from']}
            if filters.get('date_to'):
                if 'date' not in query:
                    query['date'] = {}
                query['date']['$lte'] = filters['date_to']
            if filters.get('client_id'):
                query['client_id'] = ObjectId(filters['client_id'])
            if filters.get('project_id'):
                query['project_id'] = ObjectId(filters['project_id'])
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def find_by_date_range(self, user_id, start_date, end_date):
        """Find events within a date range"""
        query = {
            'user_id': ObjectId(user_id),
            'date': {
                '$gte': start_date,
                '$lte': end_date
            }
        }
        return list(self.collection.find(query).sort('date', 1))
    
    def count(self, user_id, filters=None):
        """Count events for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('type'):
                query['type'] = filters['type']
            if filters.get('status'):
                query['status'] = filters['status']
        return self.collection.count_documents(query)
    
    def update(self, event_id, user_id, data):
        """Update an event"""
        data['updatedAt'] = datetime.utcnow()
        
        # Convert IDs if present
        if 'client_id' in data and data['client_id']:
            data['client_id'] = ObjectId(data['client_id'])
        if 'project_id' in data and data['project_id']:
            data['project_id'] = ObjectId(data['project_id'])
        
        result = self.collection.update_one(
            {'_id': ObjectId(event_id), 'user_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, event_id, user_id):
        """Delete an event"""
        result = self.collection.delete_one(
            {'_id': ObjectId(event_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def mark_completed(self, event_id, user_id):
        """Mark an event as completed"""
        result = self.collection.update_one(
            {'_id': ObjectId(event_id), 'user_id': ObjectId(user_id)},
            {'$set': {
                'status': 'completed',
                'updatedAt': datetime.utcnow()
            }}
        )
        return result.modified_count > 0
    
    def to_dict(self, event):
        """Convert event to dictionary"""
        if not event:
            return None
        
        return {
            'id': str(event['_id']),
            'client_id': str(event['client_id']) if event.get('client_id') else None,
            'project_id': str(event['project_id']) if event.get('project_id') else None,
            'title': event.get('title', ''),
            'description': event.get('description', ''),
            'type': event.get('type', 'meeting'),
            'date': event.get('date'),
            'startTime': event.get('startTime'),
            'endTime': event.get('endTime'),
            'duration': event.get('duration', 60),
            'location': event.get('location', ''),
            'isAllDay': event.get('isAllDay', False),
            'isRecurring': event.get('isRecurring', False),
            'recurrence': event.get('recurrence'),
            'reminder': event.get('reminder', 30),
            'status': event.get('status', 'scheduled'),
            'priority': event.get('priority', 'medium'),
            'attendees': event.get('attendees', []),
            'color': event.get('color', '#3b82f6'),
            'notes': event.get('notes', ''),
            'createdAt': event.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': event.get('updatedAt', datetime.utcnow()).isoformat()
        }
