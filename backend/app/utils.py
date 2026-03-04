from functools import wraps
from flask import request, jsonify

def require_role(role_required):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            role = None
            # 支持从 JSON 或 GET 参数中获取角色
            if request.method == 'GET':
                role = request.args.get('role')
            else:
                data = request.get_json()
                role = data.get('role') if data else None

            if role != role_required:
                return jsonify({'error': f'权限不足，需要 {role_required} 权限'}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator
