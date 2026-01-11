from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from app.models.client import Client
from app.models.project import Project
from app.models.invoice import Invoice
from app.models.event import Event
from datetime import datetime, timedelta
from bson import ObjectId

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('', methods=['GET'])
@jwt_required()
def get_dashboard():
    """Get main dashboard statistics and overview"""
    try:
        user_id = get_jwt_identity()
        
        db = get_db()
        client_model = Client(db)
        project_model = Project(db)
        invoice_model = Invoice(db)
        event_model = Event(db)
        
        # Get client stats
        client_stats = client_model.get_stats(user_id)
        
        # Get project stats
        project_stats = project_model.get_stats(user_id)
        
        # Get invoice stats
        invoice_stats = invoice_model.get_stats(user_id)
        
        # Get upcoming events (next 7 days)
        today = datetime.utcnow()
        week_later = today + timedelta(days=7)
        upcoming_events = event_model.find_by_user(
            user_id, 
            filters={
                'date_from': today.isoformat(),
                'date_to': week_later.isoformat()
            },
            limit=5
        )
        
        # Get recent projects
        recent_projects = project_model.find_by_user(
            user_id, 
            limit=5, 
            sort_by='updatedAt', 
            sort_order=-1
        )
        
        # Get overdue invoices
        overdue_invoices = invoice_model.find_by_user(
            user_id,
            filters={'status': 'Overdue'},
            limit=5
        )
        
        # Get revenue data for chart (last 6 months)
        revenue_pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'status': 'Paid'
            }},
            {'$group': {
                '_id': {
                    'year': {'$year': '$createdAt'},
                    'month': {'$month': '$createdAt'}
                },
                'revenue': {'$sum': '$total'}
            }},
            {'$sort': {'_id.year': -1, '_id.month': -1}},
            {'$limit': 6}
        ]
        revenue_data = list(db.invoices.aggregate(revenue_pipeline))
        
        # Format revenue data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        revenue_chart = []
        for item in reversed(revenue_data):
            month_name = months[item['_id']['month'] - 1]
            revenue_chart.append({
                'month': month_name,
                'year': item['_id']['year'],
                'revenue': item['revenue']
            })
        
        # Get project completion data
        project_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {
                '_id': '$status',
                'count': {'$sum': 1}
            }}
        ]
        project_status_data = list(db.projects.aggregate(project_pipeline))
        project_chart = [{'status': item['_id'], 'count': item['count']} for item in project_status_data]
        
        return jsonify({
            'stats': {
                'clients': {
                    'total': client_stats.get('total', 0),
                    'active': client_stats.get('active', 0),
                    'totalRevenue': client_stats.get('totalRevenue', 0)
                },
                'projects': {
                    'total': project_stats.get('total', 0),
                    'inProgress': project_stats.get('inProgress', 0),
                    'completed': project_stats.get('completed', 0),
                    'totalBudget': project_stats.get('totalBudget', 0)
                },
                'invoices': {
                    'total': invoice_stats.get('total', 0),
                    'paid': invoice_stats.get('paid', 0),
                    'pending': invoice_stats.get('sent', 0) + invoice_stats.get('overdue', 0),
                    'overdue': invoice_stats.get('overdue', 0),
                    'totalAmount': invoice_stats.get('totalAmount', 0),
                    'paidAmount': invoice_stats.get('paidAmount', 0),
                    'pendingAmount': invoice_stats.get('pendingAmount', 0)
                }
            },
            'upcomingEvents': [event_model.to_dict(e) for e in upcoming_events],
            'recentProjects': [project_model.to_dict(p) for p in recent_projects],
            'overdueInvoices': [invoice_model.to_dict(i) for i in overdue_invoices],
            'revenueChart': revenue_chart,
            'projectChart': project_chart
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@dashboard_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    """Get quick summary statistics"""
    try:
        user_id = get_jwt_identity()
        date_range = request.args.get('range', 'month')  # week, month, year
        
        db = get_db()
        
        # Determine date range
        today = datetime.utcnow()
        if date_range == 'week':
            start_date = today - timedelta(days=7)
        elif date_range == 'year':
            start_date = today - timedelta(days=365)
        else:  # month
            start_date = today - timedelta(days=30)
        
        # Get revenue in period
        revenue_result = db.invoices.aggregate([
            {'$match': {
                'user_id': ObjectId(user_id),
                'status': 'Paid',
                'paidDate': {'$gte': start_date.isoformat()}
            }},
            {'$group': {
                '_id': None,
                'total': {'$sum': '$total'}
            }}
        ])
        revenue_list = list(revenue_result)
        period_revenue = revenue_list[0]['total'] if revenue_list else 0
        
        # Get projects started in period
        new_projects = db.projects.count_documents({
            'user_id': ObjectId(user_id),
            'createdAt': {'$gte': start_date}
        })
        
        # Get new clients in period
        new_clients = db.clients.count_documents({
            'user_id': ObjectId(user_id),
            'createdAt': {'$gte': start_date}
        })
        
        # Get completed projects in period
        completed_projects = db.projects.count_documents({
            'user_id': ObjectId(user_id),
            'status': 'Completed',
            'updatedAt': {'$gte': start_date}
        })
        
        return jsonify({
            'summary': {
                'revenue': period_revenue,
                'newProjects': new_projects,
                'newClients': new_clients,
                'completedProjects': completed_projects,
                'dateRange': date_range
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@dashboard_bp.route('/activity', methods=['GET'])
@jwt_required()
def get_recent_activity():
    """Get recent activity across all entities"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 10, type=int)
        
        db = get_db()
        
        activities = []
        
        # Get recent invoices
        recent_invoices = list(db.invoices.find(
            {'user_id': ObjectId(user_id)},
            {'_id': 1, 'number': 1, 'status': 1, 'total': 1, 'updatedAt': 1}
        ).sort('updatedAt', -1).limit(limit))
        
        for inv in recent_invoices:
            activities.append({
                'id': str(inv['_id']),
                'type': 'invoice',
                'title': f"Invoice {inv.get('number', '')}",
                'description': f"Status: {inv.get('status', '')} - ${inv.get('total', 0):,.2f}",
                'timestamp': inv.get('updatedAt', datetime.utcnow()).isoformat()
            })
        
        # Get recent projects
        recent_projects = list(db.projects.find(
            {'user_id': ObjectId(user_id)},
            {'_id': 1, 'name': 1, 'status': 1, 'progress': 1, 'updatedAt': 1}
        ).sort('updatedAt', -1).limit(limit))
        
        for proj in recent_projects:
            activities.append({
                'id': str(proj['_id']),
                'type': 'project',
                'title': proj.get('name', ''),
                'description': f"Status: {proj.get('status', '')} - {proj.get('progress', 0)}% complete",
                'timestamp': proj.get('updatedAt', datetime.utcnow()).isoformat()
            })
        
        # Get recent events
        recent_events = list(db.events.find(
            {'user_id': ObjectId(user_id)},
            {'_id': 1, 'title': 1, 'type': 1, 'date': 1, 'updatedAt': 1}
        ).sort('updatedAt', -1).limit(limit))
        
        for evt in recent_events:
            activities.append({
                'id': str(evt['_id']),
                'type': 'event',
                'title': evt.get('title', ''),
                'description': f"Type: {evt.get('type', '')} - {evt.get('date', '')}",
                'timestamp': evt.get('updatedAt', datetime.utcnow()).isoformat()
            })
        
        # Sort all activities by timestamp
        activities.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify({
            'activities': activities[:limit]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
