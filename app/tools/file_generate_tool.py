import logging
import os
import re
from datetime import datetime

from app.common.config import FILE_URL

logger = logging.getLogger()


def save_to_file(content, file_type):
    """
    将agent运行结果输入到文本文件
    :param content:
    :param file_type:
    :return:
    """
    print("\n" + "=" * 50)
    print("正在保存进文档...")

    # 过滤内容
    safe_content = re.sub(r'[^\w\s.,:;!?()\-—\'"@#$%&*+=/\\]', '', content)

    # 创建输出目录
    output_dir = "static/files/"
    os.makedirs(output_dir, exist_ok=True)

    # 生成文件名
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"result_{timestamp}.{file_type}"
    filepath = os.path.join(output_dir, filename)

    try:
        if file_type == "txt":
            logger.info("正在保存为 txt 文档...")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(safe_content)
            return f"txt文档处理完成，文件已经保存，可以点击连接下载[{FILE_URL}?filename={filename}]"
        elif file_type == "md":
            logger.info("正在保存为 markdown 文档...")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(safe_content)
            return f"markdown文档处理完成，文件已经保存，可以点击连接下载[{FILE_URL}?filename={filename}]"
    except Exception as e:
        return f"文件保存失败: {str(e)}"
