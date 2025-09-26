import time
import random
import string
import threading

class Tools:
    _lock = threading.Lock()
    _counter = 0


    #自定义ID生成器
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

