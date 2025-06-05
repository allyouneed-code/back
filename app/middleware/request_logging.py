import time
import logging
from flask import request, g
from ..utils.helpers import Helper

def log_request_info():
    """记录请求信息"""
    g.start_time = time.time()
    g.request_id = Helper.generate_uuid()

    # 记录请求信息
    logging.info(
        f"Request started - ID: {g.request_id} - "
        f"Method: {request.method} - "
        f"Path: {request.path} - "
        f"IP: {request.remote_addr}"
    )

    # 记录请求体（如果是POST/PUT请求）
    if request.method in ['POST', 'PUT'] and request.is_json:
        logging.debug(
            f"Request body - ID: {g.request_id} - "
            f"Data: {request.get_json()}"
        )

def log_response_info(response):
    """记录响应信息"""
    # 计算请求处理时间
    duration = time.time() - g.start_time

    # 记录响应信息
    logging.info(
        f"Request completed - ID: {g.request_id} - "
        f"Status: {response.status_code} - "
        f"Duration: {duration:.2f}s"
    )

    # 记录响应体（如果是错误响应）
    if response.status_code >= 400:
        logging.error(
            f"Error response - ID: {g.request_id} - "
            f"Status: {response.status_code} - "
            f"Data: {response.get_data(as_text=True)}"
        )

    return response

def log_exception(error):
    """记录异常信息"""
    logging.error(
        f"Exception occurred - ID: {g.request_id} - "
        f"Error: {str(error)}",
        exc_info=True
    )
    return error 