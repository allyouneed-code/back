from app.dao.user_dao import UserDao

class UserServices:

    @staticmethod
    def get_user_by_id(user_id):
        return UserDao.get_user_by_id(user_id)
    @staticmethod
    def authenticate(loginName, password):
        return UserDao.authenticate(loginName,password)
    @staticmethod
    def create_user(user):
        return UserDao.create_user(user)
