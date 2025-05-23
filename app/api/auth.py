from flask import Blueprint, request, jsonify
from app.models.user import User
from app.extensions import db
from app.utils.jwt_utils import generate_token
from app.exceptions import APIException

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not all(k in data for k in ('username', 'email', 'password')):
        raise APIException('缺少必要参数')
    
    if User.query.filter_by(username=data['username']).first():
        raise APIException('用户名已存在')
    
    if User.query.filter_by(email=data['email']).first():
        raise APIException('邮箱已被注册')
    
    user = User(
        username=data['username'],
        email=data['email']
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': '注册成功',
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not all(k in data for k in ('username', 'password')):
        raise APIException('缺少必要参数')
    
    user = User.query.filter_by(username=data['username']).first()
    
    if user is None or not user.check_password(data['password']):
        raise APIException('用户名或密码错误')
    
    token = generate_token(user.id)
    
    return jsonify({
        'message': '登录成功',
        'token': token,
        'user': user.to_dict()
    }) 