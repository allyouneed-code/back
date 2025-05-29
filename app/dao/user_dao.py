import uuid
from datetime import datetime
from app.utils.tools import Tools
from app.models.user import User
from app.extensions import db
from app.exceptions.custom_exceptions import BusinessError
class UserDao:
    @staticmethod
    def get_user_by_id(user_id):
        return User.query.filter(User.user_id == user_id).first()

    @staticmethod
    def authenticate(loginName,password):
        user = User.query.filter_by(login_name=loginName).first()
        if user and user.verify_password(password):
            user.last_login = datetime.now()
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
                create_time=datetime.now(),
                update_time=datetime.now()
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