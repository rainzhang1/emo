from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import User
from app_init import db
from functools import wraps

auth_bp = Blueprint('auth', __name__)

# 角色验证装饰器
def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if user.role != 'admin':
            return jsonify(message="Admin privileges required"), 403
        return fn(*args, **kwargs)
    return wrapper

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # 检查用户是否已存在
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify(message="Username already exists"), 400
        
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify(message="Email already exists"), 400
    
    # 创建新用户
    user = User(
        username=data.get('username'),
        email=data.get('email')
    )
    user.set_password(data.get('password'))
    
    # 第一个用户设为管理员
    if User.query.count() == 0:
        user.role = 'admin'
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify(message="User registered successfully"), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if user and user.check_password(data.get('password')):
        access_token = create_access_token(identity=user.id)
        return jsonify(access_token=access_token, role=user.role), 200
    
    return jsonify(message="Invalid credentials"), 401