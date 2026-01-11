from datetime import datetime
from bson import ObjectId
import bcrypt

class User:
    """User model for authentication and profile management"""
    
    collection_name = 'users'
    
    def __init__(self, db):
        self.collection = db[self.collection_name]
    
    def create(self, data):
        """Create a new user"""
        # Hash password
        password_hash = bcrypt.hashpw(
            data['password'].encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        user = {
            'email': data['email'].lower(),
            'password': password_hash,
            'firstName': data.get('firstName', ''),
            'lastName': data.get('lastName', ''),
            'phone': data.get('phone', ''),
            'avatar': data.get('avatar', None),
            'bio': data.get('bio', ''),
            'website': data.get('website', ''),
            'location': data.get('location', ''),
            'timezone': data.get('timezone', 'UTC'),
            'language': data.get('language', 'en'),
            'role': data.get('role', 'user'),  # user, admin
            'isActive': True,
            'isAdmin': data.get('isAdmin', False),
            'settings': {
                'business': {
                    'companyName': data.get('companyName', ''),
                    'companyEmail': data.get('companyEmail', ''),
                    'companyPhone': data.get('companyPhone', ''),
                    'companyAddress': data.get('companyAddress', ''),
                    'city': data.get('city', ''),
                    'state': data.get('state', ''),
                    'zipCode': data.get('zipCode', ''),
                    'country': data.get('country', ''),
                    'taxId': data.get('taxId', ''),
                    'currency': data.get('currency', 'USD'),
                    'logo': None,
                    'invoicePrefix': 'INV',
                    'invoiceFooter': 'Thank you for your business!'
                },
                'notifications': {
                    'email': {
                        'invoiceReminders': True,
                        'paymentReceived': True,
                        'projectDeadlines': True,
                        'clientMessages': True,
                        'systemUpdates': False,
                        'marketingEmails': False
                    },
                    'push': {
                        'enabled': True,
                        'invoiceReminders': True,
                        'paymentReceived': True,
                        'projectDeadlines': True,
                        'clientMessages': True
                    }
                },
                'system': {
                    'theme': 'light',
                    'language': 'en',
                    'currency': 'USD',
                    'dateFormat': 'MM/DD/YYYY',
                    'timeFormat': '12h',
                    'autoSave': True,
                    'animations': True
                }
            },
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = self.collection.insert_one(user)
        user['_id'] = result.inserted_id
        return user
    
    def find_by_email(self, email):
        """Find user by email"""
        return self.collection.find_one({'email': email.lower()})
    
    def find_by_id(self, user_id):
        """Find user by ID"""
        return self.collection.find_one({'_id': ObjectId(user_id)})
    
    def verify_password(self, user, password):
        """Verify user password"""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            user['password'].encode('utf-8')
        )
    
    def update(self, user_id, data):
        """Update user data"""
        data['updatedAt'] = datetime.utcnow()
        result = self.collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def update_password(self, user_id, new_password):
        """Update user password"""
        password_hash = bcrypt.hashpw(
            new_password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        return self.update(user_id, {'password': password_hash})
    
    def get_all(self, filters=None, skip=0, limit=100):
        """Get all users with optional filters"""
        query = filters or {}
        cursor = self.collection.find(query).skip(skip).limit(limit)
        return list(cursor)
    
    def count(self, filters=None):
        """Count users with optional filters"""
        query = filters or {}
        return self.collection.count_documents(query)
    
    def delete(self, user_id):
        """Delete a user"""
        result = self.collection.delete_one({'_id': ObjectId(user_id)})
        return result.deleted_count > 0
    
    def toggle_status(self, user_id):
        """Toggle user active status"""
        user = self.find_by_id(user_id)
        if user:
            new_status = not user.get('isActive', True)
            self.update(user_id, {'isActive': new_status})
            return new_status
        return None
    
    def toggle_admin(self, user_id):
        """Toggle user admin status"""
        user = self.find_by_id(user_id)
        if user:
            new_status = not user.get('isAdmin', False)
            self.update(user_id, {'isAdmin': new_status})
            return new_status
        return None
    
    def to_dict(self, user):
        """Convert user document to dictionary (without password)"""
        if not user:
            return None
        
        return {
            'id': str(user['_id']),
            'email': user['email'],
            'firstName': user.get('firstName', ''),
            'lastName': user.get('lastName', ''),
            'phone': user.get('phone', ''),
            'avatar': user.get('avatar'),
            'bio': user.get('bio', ''),
            'website': user.get('website', ''),
            'location': user.get('location', ''),
            'timezone': user.get('timezone', 'UTC'),
            'language': user.get('language', 'en'),
            'role': user.get('role', 'user'),
            'isActive': user.get('isActive', True),
            'isAdmin': user.get('isAdmin', False),
            'settings': user.get('settings', {}),
            'createdAt': user.get('createdAt', datetime.utcnow()).isoformat(),
            'updatedAt': user.get('updatedAt', datetime.utcnow()).isoformat()
        }
