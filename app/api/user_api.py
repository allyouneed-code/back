from flask import Blueprint, jsonify, request
from app.services.user_services import UserServices
from app.utils.response import ApiResponse

user_bp = Blueprint('user', __name__)


@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = UserServices.get_user_by_id(user_id)
    if user:
        return ApiResponse.success(user.to_dict())
    return ApiResponse.error({"msg": "User not found"})
