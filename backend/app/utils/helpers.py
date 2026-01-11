import uuid
from datetime import datetime

def format_currency(amount, currency='USD'):
    """Format amount as currency string"""
    symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£',
        'JPY': '¥',
        'CAD': 'CA$',
        'AUD': 'A$'
    }
    symbol = symbols.get(currency, '$')
    return f"{symbol}{amount:,.2f}"


def generate_id():
    """Generate a unique ID"""
    return str(uuid.uuid4())


def paginate(query_result, page, limit):
    """Create pagination response"""
    total = len(query_result)
    start = (page - 1) * limit
    end = start + limit
    
    return {
        'data': query_result[start:end],
        'total': total,
        'page': page,
        'limit': limit,
        'pages': (total + limit - 1) // limit,
        'hasNext': end < total,
        'hasPrev': page > 1
    }


def parse_date(date_str):
    """Parse date string to datetime object"""
    if not date_str:
        return None
    
    formats = [
        '%Y-%m-%d',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M:%S.%f',
        '%Y-%m-%dT%H:%M:%SZ',
        '%Y-%m-%dT%H:%M:%S.%fZ'
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    return None


def sanitize_query(query_string):
    """Sanitize query string for MongoDB regex searches"""
    if not query_string:
        return ''
    
    # Escape special regex characters
    special_chars = ['\\', '.', '*', '+', '?', '^', '$', '{', '}', '[', ']', '|', '(', ')']
    result = query_string
    
    for char in special_chars:
        result = result.replace(char, f'\\{char}')
    
    return result


def calculate_progress(completed, total):
    """Calculate progress percentage"""
    if total == 0:
        return 0
    return round((completed / total) * 100, 2)


def get_date_range(range_type='month'):
    """Get date range for analytics"""
    today = datetime.utcnow()
    
    if range_type == 'week':
        from datetime import timedelta
        start = today - timedelta(days=7)
    elif range_type == 'month':
        start = today.replace(day=1)
    elif range_type == 'year':
        start = today.replace(month=1, day=1)
    elif range_type == 'all':
        start = datetime(2000, 1, 1)
    else:
        start = today.replace(day=1)
    
    return {
        'start': start,
        'end': today
    }
