from datetime import datetime
from bson import ObjectId


class Notification:
    """Notification model for user notifications"""
    
    collection_name = 'notifications'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, user_id, data):
        """Create a new notification"""
        notification = {
            'user_id': ObjectId(user_id),
            'type': data.get('type', 'info'),  # info, success, warning, error, reminder
            'category': data.get('category', 'system'),  # system, invoice, project, client, event
            'title': data['title'],
            'message': data.get('message', ''),
            'data': data.get('data', {}),  # Additional data like entity_id, entity_type, etc.
            'link': data.get('link'),  # Optional link to navigate to
            'isRead': False,
            'readAt': None,
            'createdAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(notification)
        notification['_id'] = result.inserted_id
        return notification
    
    def find_by_id(self, notification_id, user_id=None):
        """Find notification by ID"""
        query = {'_id': ObjectId(notification_id)}
        if user_id:
            query['user_id'] = ObjectId(user_id)
        return self.collection.find_one(query)
    
    def find_by_user(self, user_id, filters=None, skip=0, limit=50, sort_by='createdAt', sort_order=-1):
        """Find all notifications for a user"""
        query = {'user_id': ObjectId(user_id)}
        
        if filters:
            if filters.get('type'):
                query['type'] = filters['type']
            if filters.get('category'):
                query['category'] = filters['category']
            if filters.get('isRead') is not None:
                query['isRead'] = filters['isRead']
        
        cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        return list(cursor)
    
    def count_unread(self, user_id):
        """Count unread notifications for a user"""
        return self.collection.count_documents({
            'user_id': ObjectId(user_id),
            'isRead': False
        })
    
    def count(self, user_id, filters=None):
        """Count notifications for a user"""
        query = {'user_id': ObjectId(user_id)}
        if filters:
            if filters.get('isRead') is not None:
                query['isRead'] = filters['isRead']
        return self.collection.count_documents(query)
    
    def mark_as_read(self, notification_id, user_id):
        """Mark a notification as read"""
        result = self.collection.update_one(
            {'_id': ObjectId(notification_id), 'user_id': ObjectId(user_id)},
            {'$set': {
                'isRead': True,
                'readAt': datetime.utcnow()
            }}
        )
        return result.modified_count > 0
    
    def mark_all_as_read(self, user_id, category=None):
        """Mark all notifications as read for a user"""
        query = {'user_id': ObjectId(user_id), 'isRead': False}
        if category:
            query['category'] = category
        
        result = self.collection.update_many(
            query,
            {'$set': {
                'isRead': True,
                'readAt': datetime.utcnow()
            }}
        )
        return result.modified_count
    
    def delete(self, notification_id, user_id):
        """Delete a notification"""
        result = self.collection.delete_one(
            {'_id': ObjectId(notification_id), 'user_id': ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    def delete_old(self, user_id, days=30):
        """Delete notifications older than specified days"""
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        result = self.collection.delete_many({
            'user_id': ObjectId(user_id),
            'createdAt': {'$lt': cutoff_date}
        })
        return result.deleted_count
    
    def delete_all_read(self, user_id):
        """Delete all read notifications for a user"""
        result = self.collection.delete_many({
            'user_id': ObjectId(user_id),
            'isRead': True
        })
        return result.deleted_count
    
    # Helper methods for creating specific notification types
    def create_invoice_notification(self, user_id, invoice, action):
        """Create invoice-related notification"""
        actions = {
            'created': f"Invoice {invoice.get('number', '')} has been created",
            'sent': f"Invoice {invoice.get('number', '')} has been sent",
            'paid': f"Invoice {invoice.get('number', '')} has been paid",
            'overdue': f"Invoice {invoice.get('number', '')} is now overdue"
        }
        
        return self.create(user_id, {
            'type': 'success' if action == 'paid' else 'warning' if action == 'overdue' else 'info',
            'category': 'invoice',
            'title': f"Invoice {action.title()}",
            'message': actions.get(action, f"Invoice {invoice.get('number', '')} update"),
            'data': {
                'invoice_id': str(invoice.get('_id', '')),
                'invoice_number': invoice.get('number', ''),
                'action': action
            },
            'link': f"/invoices/{str(invoice.get('_id', ''))}"
        })
    
    def create_project_notification(self, user_id, project, action):
        """Create project-related notification"""
        actions = {
            'deadline': f"Project '{project.get('name', '')}' deadline is approaching",
            'completed': f"Project '{project.get('name', '')}' has been completed",
            'updated': f"Project '{project.get('name', '')}' has been updated"
        }
        
        return self.create(user_id, {
            'type': 'warning' if action == 'deadline' else 'success' if action == 'completed' else 'info',
            'category': 'project',
            'title': f"Project {action.title()}",
            'message': actions.get(action, f"Project '{project.get('name', '')}' update"),
            'data': {
                'project_id': str(project.get('_id', '')),
                'project_name': project.get('name', ''),
                'action': action
            },
            'link': f"/projects/{str(project.get('_id', ''))}"
        })
    
    def create_event_notification(self, user_id, event, action):
        """Create event-related notification"""
        actions = {
            'reminder': f"Reminder: {event.get('title', '')} is coming up",
            'upcoming': f"Event '{event.get('title', '')}' is starting soon",
            'today': f"Event '{event.get('title', '')}' is scheduled for today"
        }
        
        return self.create(user_id, {
            'type': 'reminder',
            'category': 'event',
            'title': f"Event {action.title()}",
            'message': actions.get(action, f"Event '{event.get('title', '')}' reminder"),
            'data': {
                'event_id': str(event.get('_id', '')),
                'event_title': event.get('title', ''),
                'event_date': event.get('date', ''),
                'action': action
            },
            'link': f"/calendar?event={str(event.get('_id', ''))}"
        })
    
    def to_dict(self, notification):
        """Convert notification to dictionary"""
        if not notification:
            return None
        
        return {
            'id': str(notification['_id']),
            'type': notification.get('type', 'info'),
            'category': notification.get('category', 'system'),
            'title': notification.get('title', ''),
            'message': notification.get('message', ''),
            'data': notification.get('data', {}),
            'link': notification.get('link'),
            'isRead': notification.get('isRead', False),
            'readAt': notification.get('readAt').isoformat() if notification.get('readAt') else None,
            'createdAt': notification.get('createdAt', datetime.utcnow()).isoformat()
        }
