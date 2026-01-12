# 使用官方 Python 基础镜像
FROM python:3.11.11-slim

# 设置工作目录
WORKDIR /workspace

# 创建必要的目录结构（即使后续挂载也需要基础目录）
# 安装系统依赖（按需添加）
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     your-dependencies \
#     && rm -rf /var/lib/apt/lists/*

ARG env=prod
ENV BUILD_ENV=--${env}
RUN echo "BUILD_ENV: ${BUILD_ENV}"

# 复制项目文件（排除不需要的文件）
COPY . .
RUN rm -rf /workspace/app/static/web

# 4. 将 /app/web/dist 的内容复制到 /app/static/web
RUN mkdir -p /workspace/app/static && mv /workspace/web/dist /workspace/app/static/web

RUN rm -rf /workspace/web

 # 清理本地虚拟环境和配置文件
RUN rm -rf .git,.gitignore

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt \
    && rm -rf ~/.cache/pip \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# 环境变量配置
# ENV ENV=prod \
#     PYTHONUNBUFFERED=1 \
#     PYTHONPATH=/app

# 入口脚本（用于处理配置文件）
# COPY docker-entrypoint.sh /usr/local/bin/
# RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# 定义入口点
# ENTRYPOINT ["docker-entrypoint.sh"]
WORKDIR /workspace/app

ENV PYTHONPATH="/workspace:$PYTHONPATH"

# 默认运行命令
CMD python main.py ${BUILD_ENV}