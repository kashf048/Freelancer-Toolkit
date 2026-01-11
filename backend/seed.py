"""
Seed script to populate the database with initial data
Run with: python seed.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from app import create_app, get_db
from app.models.user import User
from app.models.client import Client
from app.models.project import Project
from app.models.invoice import Invoice
from app.models.tool import Tool

def seed_database():
    """Seed the database with sample data"""
    app = create_app()
    
    with app.app_context():
        db = get_db()
        
        print("Starting database seed...")
        
        # Clear existing data (optional - comment out in production)
        # db.users.delete_many({})
        # db.clients.delete_many({})
        # db.projects.delete_many({})
        # db.invoices.delete_many({})
        # db.tools.delete_many({})
        
        user_model = User(db)
        client_model = Client(db)
        project_model = Project(db)
        tool_model = Tool(db)
        
        # Create admin user
        admin_email = 'admin@freelancertoolkit.com'
        existing_admin = user_model.find_by_email(admin_email)
        
        if not existing_admin:
            admin_user = user_model.create({
                'email': admin_email,
                'password': 'admin123',
                'firstName': 'Admin',
                'lastName': 'User',
                'isAdmin': True,
                'role': 'admin'
            })
            print(f"Created admin user: {admin_email}")
            admin_id = str(admin_user['_id'])
        else:
            print(f"Admin user already exists: {admin_email}")
            admin_id = str(existing_admin['_id'])
        
        # Create demo user
        demo_email = 'demo@freelancertoolkit.com'
        existing_demo = user_model.find_by_email(demo_email)
        
        if not existing_demo:
            demo_user = user_model.create({
                'email': demo_email,
                'password': 'demo1234',
                'firstName': 'John',
                'lastName': 'Doe',
                'phone': '+1 (555) 123-4567',
                'bio': 'Freelance web developer and designer with 5+ years of experience.',
                'website': 'https://johndoe.dev',
                'location': 'San Francisco, CA',
                'isAdmin': False,
                'role': 'user'
            })
            print(f"Created demo user: {demo_email}")
            user_id = str(demo_user['_id'])
        else:
            print(f"Demo user already exists: {demo_email}")
            user_id = str(existing_demo['_id'])
        
        # Create sample clients
        sample_clients = [
            {
                'name': 'TechStart Inc.',
                'email': 'contact@techstart.io',
                'phone': '+1 (555) 234-5678',
                'company': 'TechStart Inc.',
                'website': 'https://techstart.io',
                'address': '123 Innovation Way',
                'city': 'San Francisco',
                'state': 'CA',
                'zipCode': '94105',
                'country': 'United States',
                'status': 'Active'
            },
            {
                'name': 'Design Studio Pro',
                'email': 'hello@designstudiopro.com',
                'phone': '+1 (555) 345-6789',
                'company': 'Design Studio Pro',
                'website': 'https://designstudiopro.com',
                'address': '456 Creative Blvd',
                'city': 'New York',
                'state': 'NY',
                'zipCode': '10001',
                'country': 'United States',
                'status': 'Active'
            },
            {
                'name': 'Startup Ventures',
                'email': 'info@startupventures.co',
                'phone': '+1 (555) 456-7890',
                'company': 'Startup Ventures LLC',
                'website': 'https://startupventures.co',
                'address': '789 Enterprise St',
                'city': 'Austin',
                'state': 'TX',
                'zipCode': '78701',
                'country': 'United States',
                'status': 'Active'
            }
        ]
        
        client_ids = []
        for client_data in sample_clients:
            existing = db.clients.find_one({'email': client_data['email'], 'user_id': user_model.find_by_email(demo_email)['_id']})
            if not existing:
                client = client_model.create(user_id, client_data)
                client_ids.append(str(client['_id']))
                print(f"Created client: {client_data['name']}")
            else:
                client_ids.append(str(existing['_id']))
                print(f"Client already exists: {client_data['name']}")
        
        # Create sample projects
        if client_ids:
            sample_projects = [
                {
                    'name': 'E-commerce Website Redesign',
                    'description': 'Complete redesign of the e-commerce platform with modern UI/UX',
                    'client_id': client_ids[0],
                    'status': 'In Progress',
                    'priority': 'High',
                    'budget': 25000,
                    'progress': 65,
                    'startDate': (datetime.utcnow() - timedelta(days=30)).isoformat(),
                    'deadline': (datetime.utcnow() + timedelta(days=30)).isoformat()
                },
                {
                    'name': 'Brand Identity Package',
                    'description': 'Logo design, brand guidelines, and marketing materials',
                    'client_id': client_ids[1],
                    'status': 'Planning',
                    'priority': 'Medium',
                    'budget': 8000,
                    'progress': 20,
                    'startDate': datetime.utcnow().isoformat(),
                    'deadline': (datetime.utcnow() + timedelta(days=45)).isoformat()
                },
                {
                    'name': 'Mobile App Development',
                    'description': 'Cross-platform mobile application for inventory management',
                    'client_id': client_ids[2],
                    'status': 'In Progress',
                    'priority': 'High',
                    'budget': 45000,
                    'progress': 40,
                    'startDate': (datetime.utcnow() - timedelta(days=15)).isoformat(),
                    'deadline': (datetime.utcnow() + timedelta(days=60)).isoformat()
                }
            ]
            
            for project_data in sample_projects:
                existing = db.projects.find_one({'name': project_data['name'], 'user_id': user_model.find_by_email(demo_email)['_id']})
                if not existing:
                    project = project_model.create(user_id, project_data)
                    print(f"Created project: {project_data['name']}")
                else:
                    print(f"Project already exists: {project_data['name']}")
        
        # Create sample tools
        sample_tools = [
            {
                'name': 'AI Document Generator',
                'description': 'Generate professional proposals, contracts, and reports using AI',
                'category': 'productivity',
                'icon': 'file-text',
                'status': 'active',
                'isPremium': False
            },
            {
                'name': 'Invoice Creator',
                'description': 'Create and send professional invoices with payment tracking',
                'category': 'finance',
                'icon': 'receipt',
                'status': 'active',
                'isPremium': False
            },
            {
                'name': 'Project Time Tracker',
                'description': 'Track time spent on projects and generate reports',
                'category': 'productivity',
                'icon': 'clock',
                'status': 'active',
                'isPremium': True
            },
            {
                'name': 'Client Portal',
                'description': 'Share project updates and files with clients',
                'category': 'communication',
                'icon': 'users',
                'status': 'active',
                'isPremium': True
            },
            {
                'name': 'Calendar Integration',
                'description': 'Sync deadlines and meetings with Google Calendar',
                'category': 'integration',
                'icon': 'calendar',
                'status': 'active',
                'isPremium': False
            }
        ]
        
        for tool_data in sample_tools:
            existing = db.tools.find_one({'name': tool_data['name']})
            if not existing:
                tool = tool_model.create(tool_data)
                print(f"Created tool: {tool_data['name']}")
            else:
                print(f"Tool already exists: {tool_data['name']}")
        
        print("\nDatabase seeding completed!")
        print(f"\nLogin credentials:")
        print(f"  Admin: admin@freelancertoolkit.com / admin123")
        print(f"  Demo:  demo@freelancertoolkit.com / demo1234")


if __name__ == '__main__':
    seed_database()
