import logging
import re
from langchain_core.tools import tool

logger = logging.getLogger()


@tool
def calculator(expression: str) -> str:
    """计算数学表达式，输入格式：2+3*4"""
    try:
        logger.info("这里计算工具调用")
        # 简单的安全检查
        if any(word in expression for word in ['import', 'exec', 'eval', '__']):
            logger.info("gongju出错")
            raise ValueError("不安全的表达式，包含危险关键词")
        if not re.match(r'^[0-9+\-*/.() ]+$', expression.strip()):
            logger.info("gongju出错")
            raise ValueError("表达式包含不支持的字符，仅支持数字和基本运算符")
        result = eval(expression)
        return f"计算结果: {result}"
    except ZeroDivisionError:
        raise Exception("除零错误：不能除以零")
    except SyntaxError:
        raise Exception("语法错误：数学表达式格式不正确")
    except Exception as e:
        raise Exception(f"计算错误: {str(e)}")
