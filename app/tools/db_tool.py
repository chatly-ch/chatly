import pymysql
import logging
import pandas as pd
import re

logger = logging.getLogger()

from app.common.config import MYSQL_CONFIG


class DataBaseQueryTool:

    def __init__(self):
        self.db_connection = None
        self.setup_database()

    def setup_database(self):
        """初始化数据库连接"""
        try:
            self.db_connection = pymysql.connect(
                host=MYSQL_CONFIG["host"],
                port=MYSQL_CONFIG["port"],
                database=MYSQL_CONFIG["database"],
                user=MYSQL_CONFIG["user"],
                password=MYSQL_CONFIG["password"],
            )
            if self.db_connection:
                logger.info(f"成功连接到数据库")
        except Exception as e:
            logger.info(f"数据库连接失败: {e}")

    def execute_query(self, query):
        """
        执行SQL查询并返回结果
        :param query: SQL查询语句
        :return: 查询结果字符串
        """
        try:
            # 安全验证：只允许SELECT查询
            if not self.is_safe_query(query):
                return "错误：只允许执行SELECT查询语句"

            # 执行查询
            df = pd.read_sql_query(query, self.db_connection)

            if df.empty:
                return "查询结果为空"

            # 格式化输出
            result = f"查询结果 ({len(df)} 行):\n"
            result += df.to_string(index=False)

            return result

        except Exception as e:
            return f"查询执行失败: {str(e)}"

    def is_safe_query(self, query):
        """检查SQL查询是否安全"""
        # 转换为小写并去除注释
        clean_query = re.sub(r'--.*?$', '', query.lower(), flags=re.MULTILINE)
        clean_query = re.sub(r'/\*.*?\*/', '', clean_query, flags=re.DOTALL)

        # 检查是否包含危险的SQL操作
        dangerous_keywords = ['insert', 'update', 'delete', 'drop', 'alter', 'truncate', 'grant', 'revoke']
        for keyword in dangerous_keywords:
            if keyword in clean_query:
                return False

        return 'select' in clean_query

    def close(self):
        """关闭数据库连接"""
        if self.db_connection:
            self.db_connection.close()


# 创建数据库工具实例
db_tool_instance = DataBaseQueryTool()
