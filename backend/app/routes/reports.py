from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import get_db
from bson import ObjectId
from datetime import datetime, timedelta

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/revenue', methods=['GET'])
@jwt_required()
def get_revenue_report():
    """Get revenue report for the user"""
    try:
        user_id = get_jwt_identity()
        date_range = request.args.get('range', 'year')
        group_by = request.args.get('groupBy', 'month')  # day, week, month
        
        db = get_db()
        today = datetime.utcnow()
        
        # Determine date range
        if date_range == 'week':
            start_date = today - timedelta(days=7)
        elif date_range == 'month':
            start_date = today - timedelta(days=30)
        elif date_range == 'quarter':
            start_date = today - timedelta(days=90)
        else:  # year
            start_date = today - timedelta(days=365)
        
        # Build grouping
        if group_by == 'day':
            group_id = {'year': {'$year': '$createdAt'}, 'month': {'$month': '$createdAt'}, 'day': {'$dayOfMonth': '$createdAt'}}
        elif group_by == 'week':
            group_id = {'year': {'$year': '$createdAt'}, 'week': {'$week': '$createdAt'}}
        else:  # month
            group_id = {'year': {'$year': '$createdAt'}, 'month': {'$month': '$createdAt'}}
        
        pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'status': 'Paid',
                'createdAt': {'$gte': start_date}
            }},
            {'$group': {
                '_id': group_id,
                'revenue': {'$sum': '$total'},
                'count': {'$sum': 1}
            }},
            {'$sort': {'_id': 1}}
        ]
        
        result = list(db.invoices.aggregate(pipeline))
        
        # Get totals
        totals_pipeline = [
            {'$match': {
                'user_id': ObjectId(user_id),
                'status': 'Paid',
                'createdAt': {'$gte': start_date}
            }},
            {'$group': {
                '_id': None,
                'totalRevenue': {'$sum': '$total'},
                'invoiceCount': {'$sum': 1},
                'avgInvoice': {'$avg': '$total'}
            }}
        ]
        totals = list(db.invoices.aggregate(totals_pipeline))
        
        return jsonify({
            'report': {
                'data': result,
                'totals': totals[0] if totals else {'totalRevenue': 0, 'invoiceCount': 0, 'avgInvoice': 0},
                'dateRange': date_range,
                'groupBy': group_by
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/clients', methods=['GET'])
@jwt_required()
def get_clients_report():
    """Get client analytics report"""
    try:
        user_id = get_jwt_identity()
        db = get_db()
        
        # Top clients by revenue
        top_clients_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$sort': {'totalRevenue': -1}},
            {'$limit': 10},
            {'$project': {'_id': 1, 'name': 1, 'email': 1, 'totalRevenue': 1, 'totalProjects': 1}}
        ]
        top_clients = list(db.clients.aggregate(top_clients_pipeline))
        
        # Client status distribution
        status_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {'_id': '$status', 'count': {'$sum': 1}}}
        ]
        status_dist = list(db.clients.aggregate(status_pipeline))
        
        # New clients by month (last 6 months)
        six_months_ago = datetime.utcnow() - timedelta(days=180)
        growth_pipeline = [
            {'$match': {'user_id': ObjectId(user_id), 'createdAt': {'$gte': six_months_ago}}},
            {'$group': {
                '_id': {'year': {'$year': '$createdAt'}, 'month': {'$month': '$createdAt'}},
                'count': {'$sum': 1}
            }},
            {'$sort': {'_id': 1}}
        ]
        client_growth = list(db.clients.aggregate(growth_pipeline))
        
        return jsonify({
            'report': {
                'topClients': [{'id': str(c['_id']), 'name': c['name'], 'email': c.get('email', ''), 
                              'revenue': c.get('totalRevenue', 0), 'projects': c.get('totalProjects', 0)} for c in top_clients],
                'statusDistribution': [{'status': s['_id'], 'count': s['count']} for s in status_dist],
                'clientGrowth': client_growth
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/projects', methods=['GET'])
@jwt_required()
def get_projects_report():
    """Get project analytics report"""
    try:
        user_id = get_jwt_identity()
        db = get_db()
        
        # Project status distribution
        status_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {'_id': '$status', 'count': {'$sum': 1}, 'totalBudget': {'$sum': '$budget'}}}
        ]
        status_dist = list(db.projects.aggregate(status_pipeline))
        
        # Priority distribution
        priority_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {'_id': '$priority', 'count': {'$sum': 1}}}
        ]
        priority_dist = list(db.projects.aggregate(priority_pipeline))
        
        # Budget utilization
        budget_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {
                '_id': None,
                'totalBudget': {'$sum': '$budget'},
                'totalSpent': {'$sum': '$spent'},
                'avgProgress': {'$avg': '$progress'}
            }}
        ]
        budget_stats = list(db.projects.aggregate(budget_pipeline))
        
        return jsonify({
            'report': {
                'statusDistribution': [{'status': s['_id'], 'count': s['count'], 'budget': s.get('totalBudget', 0)} for s in status_dist],
                'priorityDistribution': [{'priority': p['_id'], 'count': p['count']} for p in priority_dist],
                'budgetStats': budget_stats[0] if budget_stats else {'totalBudget': 0, 'totalSpent': 0, 'avgProgress': 0}
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/invoices', methods=['GET'])
@jwt_required()
def get_invoices_report():
    """Get invoice analytics report"""
    try:
        user_id = get_jwt_identity()
        db = get_db()
        
        # Invoice status distribution
        status_pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {'_id': '$status', 'count': {'$sum': 1}, 'total': {'$sum': '$total'}}}
        ]
        status_dist = list(db.invoices.aggregate(status_pipeline))
        
        # Monthly invoice summary (last 12 months)
        year_ago = datetime.utcnow() - timedelta(days=365)
        monthly_pipeline = [
            {'$match': {'user_id': ObjectId(user_id), 'createdAt': {'$gte': year_ago}}},
            {'$group': {
                '_id': {'year': {'$year': '$createdAt'}, 'month': {'$month': '$createdAt'}},
                'count': {'$sum': 1},
                'total': {'$sum': '$total'},
                'paid': {'$sum': {'$cond': [{'$eq': ['$status', 'Paid']}, '$total', 0]}}
            }},
            {'$sort': {'_id': 1}}
        ]
        monthly_summary = list(db.invoices.aggregate(monthly_pipeline))
        
        # Average payment time (simplified)
        return jsonify({
            'report': {
                'statusDistribution': [{'status': s['_id'], 'count': s['count'], 'amount': s.get('total', 0)} for s in status_dist],
                'monthlySummary': monthly_summary
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/export', methods=['POST'])
@jwt_required()
def export_report():
    """Export report data (returns JSON for now, can be extended for CSV/PDF)"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        report_type = data.get('type', 'revenue')
        format_type = data.get('format', 'json')
        
        db = get_db()
        
        # Get report data based on type
        if report_type == 'invoices':
            items = list(db.invoices.find({'user_id': ObjectId(user_id)}))
            export_data = [{
                'number': i.get('number', ''),
                'status': i.get('status', ''),
                'total': i.get('total', 0),
                'clientName': i.get('clientName', ''),
                'dueDate': i.get('dueDate', ''),
                'paidDate': i.get('paidDate', '')
            } for i in items]
        elif report_type == 'clients':
            items = list(db.clients.find({'user_id': ObjectId(user_id)}))
            export_data = [{
                'name': c.get('name', ''),
                'email': c.get('email', ''),
                'totalRevenue': c.get('totalRevenue', 0),
                'totalProjects': c.get('totalProjects', 0),
                'status': c.get('status', '')
            } for c in items]
        elif report_type == 'projects':
            items = list(db.projects.find({'user_id': ObjectId(user_id)}))
            export_data = [{
                'name': p.get('name', ''),
                'status': p.get('status', ''),
                'budget': p.get('budget', 0),
                'progress': p.get('progress', 0)
            } for p in items]
        else:
            export_data = []
        
        return jsonify({
            'export': {
                'type': report_type,
                'format': format_type,
                'data': export_data,
                'count': len(export_data),
                'exportedAt': datetime.utcnow().isoformat()
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
