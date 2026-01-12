import redis
from common.config import REDIS_CONFIG
import logging

logger = logging.getLogger()

class RedisClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            try:
                cls._instance = redis.Redis(**REDIS_CONFIG)
                # 测试连接
                cls._instance.ping()
                logger.info("Redis连接成功")
            except Exception as e:
                logger.error(f"Redis连接失败: {str(e)}", exc_info=True)
                raise
        return cls._instance


redis_client = RedisClient()