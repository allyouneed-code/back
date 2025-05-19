from app.models.user import User

class UserDao:
    @staticmethod
    def get_user_by_id(user_id):
        return User.query.filter(User.user_id == user_id).first()