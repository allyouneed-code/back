import re
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

class Validator:
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """验证手机号格式（中国大陆）"""
        pattern = r'^1[3-9]\d{9}$'
        return bool(re.match(pattern, phone))

    @staticmethod
    def is_valid_password(password: str) -> bool:
        """
        验证密码强度
        要求：
        - 至少8个字符
        - 至少包含一个大写字母
        - 至少包含一个小写字母
        - 至少包含一个数字
        - 至少包含一个特殊字符
        """
        if len(password) < 8:
            return False
        if not re.search(r'[A-Z]', password):
            return False
        if not re.search(r'[a-z]', password):
            return False
        if not re.search(r'\d', password):
            return False
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False
        return True

    @staticmethod
    def is_valid_date(date_str: str, format: str = '%Y-%m-%d') -> bool:
        """验证日期格式"""
        try:
            datetime.strptime(date_str, format)
            return True
        except ValueError:
            return False

    @staticmethod
    def is_valid_datetime(datetime_str: str, format: str = '%Y-%m-%d %H:%M:%S') -> bool:
        """验证日期时间格式"""
        try:
            datetime.strptime(datetime_str, format)
            return True
        except ValueError:
            return False

    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> Optional[str]:
        """
        验证必填字段
        返回: 如果有缺失字段，返回缺失字段名；否则返回None
        """
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == '':
                return field
        return None

    @staticmethod
    def validate_field_type(value: Any, expected_type: type) -> bool:
        """验证字段类型"""
        return isinstance(value, expected_type)

    @staticmethod
    def validate_string_length(value: str, min_length: int = 0, max_length: int = None) -> bool:
        """验证字符串长度"""
        if not isinstance(value, str):
            return False
        if len(value) < min_length:
            return False
        if max_length is not None and len(value) > max_length:
            return False
        return True

    @staticmethod
    def validate_number_range(value: Union[int, float], min_value: Union[int, float] = None, 
                            max_value: Union[int, float] = None) -> bool:
        """验证数字范围"""
        if not isinstance(value, (int, float)):
            return False
        if min_value is not None and value < min_value:
            return False
        if max_value is not None and value > max_value:
            return False
        return True

    @staticmethod
    def validate_enum(value: Any, allowed_values: List[Any]) -> bool:
        """验证枚举值"""
        return value in allowed_values

    @staticmethod
    def sanitize_string(value: str) -> str:
        """清理字符串（移除特殊字符）"""
        if not isinstance(value, str):
            return ''
        # 移除HTML标签
        value = re.sub(r'<[^>]+>', '', value)
        # 移除特殊字符
        value = re.sub(r'[^\w\s-]', '', value)
        return value.strip()

    @staticmethod
    def validate_json_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
        """
        验证JSON数据是否符合schema
        返回: 错误信息列表
        """
        errors = []
        for key, rules in schema.items():
            if key not in data:
                if rules.get('required', False):
                    errors.append(f"Missing required field: {key}")
                continue

            value = data[key]
            
            # 类型检查
            if 'type' in rules:
                if not isinstance(value, rules['type']):
                    errors.append(f"Invalid type for {key}: expected {rules['type'].__name__}")
                    continue

            # 字符串长度检查
            if isinstance(value, str) and 'length' in rules:
                min_len = rules['length'].get('min', 0)
                max_len = rules['length'].get('max')
                if not Validator.validate_string_length(value, min_len, max_len):
                    errors.append(f"Invalid length for {key}")

            # 数值范围检查
            if isinstance(value, (int, float)) and 'range' in rules:
                min_val = rules['range'].get('min')
                max_val = rules['range'].get('max')
                if not Validator.validate_number_range(value, min_val, max_val):
                    errors.append(f"Invalid range for {key}")

            # 枚举值检查
            if 'enum' in rules and value not in rules['enum']:
                errors.append(f"Invalid value for {key}: must be one of {rules['enum']}")

        return errors 