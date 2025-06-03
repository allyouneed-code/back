import uuid
from datetime import datetime,timezone
from app.utils.tools import Tools
from app.models.user import User
from app.extensions import db
from app.exceptions.custom_exceptions import BusinessError

class UserDao:
    @staticmethod
    def get_all_users():
        """获取所有用户"""
        return User.query.all()

    @staticmethod
    def get_user_by_id(user_id):
        """根据ID获取用户"""
        return User.query.filter_by(User.user_id==user_id).first()

    @staticmethod
    def get_user_by_login_name(login_name):
        """根据登录名获取用户"""
        return User.query.filter_by(login_name=login_name).first()

    @staticmethod
    def update_user(user_id, user_data):
        """更新用户信息"""
        user = User.query.filter_by(User.user_id==user_id).first()
        if not user:
            return None

        if 'userName' in user_data:
            user.user_name = user_data['userName']
        if 'password' in user_data:
            user.set_password(user_data['password'])
        
        user.update_time = datetime.utcnow()
        db.session.commit()
        return user

    @staticmethod
    def delete_user(user_id):
        """删除用户"""
        user =User.query.filter_by(User.user_id==user_id).first()
        if not user:
            return False
        
        db.session.delete(user)
        db.session.commit()
        return True

    @staticmethod
    def update_last_login(user_id):
        """更新最后登录时间"""
        user = User.query.filter_by(User.user_id==user_id).first()
        if user:
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
            return True
        return False

    @staticmethod
    def authenticate(loginName,password):
        user = User.query.filter_by(login_name=loginName).first()
        if user and user.verify_password(password):
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
            return user
        return None

    @staticmethod
    def create_user(user):
        """
        创建新用户
        :param user: dict类型，包含用户信息
        :return: User对象
        """
        try:
            new_user = User(
                id=str(uuid.uuid4()),
                user_id=Tools.generate_id('yh'),
                login_name=user.get('loginName'),
                user_name=user.get('userName'),
                create_time=datetime.now(timezone.utc),
                update_time=datetime.now(timezone.utc)
            )
            # 设置密码（加密）
            new_user.set_password(user.get('password'))
            db.session.add(new_user)
            db.session.commit()
            return new_user
        except Exception as e:
            db.session.rollback()
            # 这里可以根据实际情况抛出自定义异常或返回None
            raise BusinessError(f"创建用户失败: {str(e)}")