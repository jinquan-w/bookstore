from flask import Blueprint, request, jsonify
from app.models import User
from app.utils import require_role
from app import db
import hashlib

bp = Blueprint('users', __name__, url_prefix='/users')

def md5_hash(password):
    return hashlib.md5(password.encode('utf-8')).hexdigest()

@bp.route('/register', methods=['POST'])
def register():
    data = request.json
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': '用户名和密码不能为空'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 409

    user = User(
        username=data['username'],
        password=md5_hash(data['password']),
        role='admin',  # 默认普通管理员
        realname=data.get('realname', ''),
        gender=data.get('gender', ''),
        age=int(data.get('age', 0))
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': '注册成功'})

@bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['username']).first()
    if not user or user.password != md5_hash(data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401

    return jsonify({
        'message': '登录成功',
        'user': user.to_dict()
    })

@bp.route('/create_user', methods=['POST'])
@require_role('super')
def create_user():
    data = request.json

    username = data.get('username')
    password = data.get('password')
    realname = data.get('realname')
    gender = data.get('gender')
    age = data.get('age')

    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    # 检查用户名重复
    if User.query.filter_by(username=username).first():
        return jsonify({'error': '该用户名已存在'}), 409
    
    new_user = User(
        username=username,
        password=md5_hash(password),
        role='admin',  # 默认创建普通管理员
        realname=realname,
        gender=gender,
        age=age
    )
    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': f'普通管理员 {username} 创建成功'})

@bp.route('/update_me', methods=['PUT'])
def update_me():
    data = request.json
    username = data.get('username')  # 当前登录用户
    role = data.get('role')          # 当前角色（不作限制）
    update_fields = data.get('update')  # 包含更新内容

    if not username or not update_fields:
        return jsonify({'error': '缺少必要字段'}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': '用户不存在'}), 404

    # 只允许修改 realname / gender / age
    if 'realname' in update_fields:
        user.realname = update_fields['realname']
    if 'gender' in update_fields:
        user.gender = update_fields['gender']
    if 'age' in update_fields:
        user.age = update_fields['age']

    db.session.commit()
    return jsonify({'message': '用户信息已更新', 'user': user.to_dict()})

@bp.route('/list_all', methods=['GET'])
@require_role('super')
def list_all_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])