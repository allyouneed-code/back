import os
import uuid
import hashlib
import random
import string
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
import time
import random
import string
import threading

class Helper:
    @staticmethod
    def generate_uuid() -> str:
        """生成UUID"""
        return str(uuid.uuid4())

    @staticmethod
    def generate_random_string(length: int = 8) -> str:
        """生成随机字符串"""
        chars = string.ascii_letters + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

    @staticmethod
    def generate_hash(content: str, algorithm: str = 'sha256') -> str:
        """生成字符串的哈希值"""
        hash_func = getattr(hashlib, algorithm)
        return hash_func(content.encode()).hexdigest()

    @staticmethod
    def format_datetime(dt: datetime, format: str = '%Y-%m-%d %H:%M:%S') -> str:
        """格式化日期时间"""
        return dt.strftime(format)

    @staticmethod
    def parse_datetime(dt_str: str, format: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
        """解析日期时间字符串"""
        try:
            return datetime.strptime(dt_str, format)
        except ValueError:
            return None

    @staticmethod
    def get_date_range(start_date: datetime, end_date: datetime) -> List[datetime]:
        """获取日期范围内的所有日期"""
        dates = []
        current_date = start_date
        while current_date <= end_date:
            dates.append(current_date)
            current_date += timedelta(days=1)
        return dates

    @staticmethod
    def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
        """将列表分割成指定大小的块"""
        return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

    @staticmethod
    def flatten_list(lst: List[List[Any]]) -> List[Any]:
        """将嵌套列表展平"""
        return [item for sublist in lst for item in sublist]

    @staticmethod
    def safe_get(obj: Dict[str, Any], path: str, default: Any = None) -> Any:
        """安全地获取嵌套字典的值"""
        keys = path.split('.')
        current = obj
        for key in keys:
            if isinstance(current, dict):
                current = current.get(key, default)
            else:
                return default
        return current

    @staticmethod
    def deep_update(source: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
        """深度更新字典"""
        for key, value in updates.items():
            if isinstance(value, dict) and key in source and isinstance(source[key], dict):
                source[key] = Helper.deep_update(source[key], value)
            else:
                source[key] = value
        return source

    @staticmethod
    def remove_none_values(d: Dict[str, Any]) -> Dict[str, Any]:
        """移除字典中的None值"""
        return {k: v for k, v in d.items() if v is not None}

    @staticmethod
    def ensure_directory(directory: str) -> None:
        """确保目录存在，如果不存在则创建"""
        if not os.path.exists(directory):
            os.makedirs(directory)

    @staticmethod
    def get_file_extension(filename: str) -> str:
        """获取文件扩展名"""
        return os.path.splitext(filename)[1].lower()

    @staticmethod
    def is_valid_file_type(filename: str, allowed_extensions: List[str]) -> bool:
        """检查文件类型是否允许"""
        return Helper.get_file_extension(filename) in allowed_extensions

    @staticmethod
    def format_file_size(size_in_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_in_bytes < 1024.0:
                return f"{size_in_bytes:.2f} {unit}"
            size_in_bytes /= 1024.0
        return f"{size_in_bytes:.2f} PB"

    @staticmethod
    def mask_sensitive_data(data: str, start: int = 3, end: int = 3) -> str:
        """掩码敏感数据（如手机号、邮箱等）"""
        if not data:
            return data
        length = len(data)
        if length <= start + end:
            return '*' * length
        return data[:start] + '*' * (length - start - end) + data[-end:]

    _lock = threading.Lock()
    _counter = 0

    # 自定义ID生成器
    @classmethod
    def generate_id(cls, prefix, length=6):
        """
        生成一个自定义 ID，格式如：ID_20240318_ABC123_0001
        :param prefix: ID 前缀  材料:MA 依据：YJ 规则：
        :param length: 随机字符串长度
        :return: 生成的 ID 字符串
        """
        with cls._lock:
            cls._counter += 1
            counter_str = f"{cls._counter:04d}"  # 自增序列，保证唯一性

        timestamp = time.strftime("%Y%m%d%H%M%S")
        random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

        return f"{prefix}_{timestamp}_{random_str}_{counter_str}"