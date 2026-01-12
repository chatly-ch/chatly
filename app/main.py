import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from app.controller import knowledge_base
from common import logger, config as cf
from controller import chat, file

app = FastAPI(title="LangChain Agent SSE API")

app.include_router(chat.router, prefix="", tags=["chat"])
app.include_router(file.router, prefix="", tags=["file"])
# app.include_router(knowledge_base.router)

conf = cf.configer()

logFilePath = conf.getValueByKey('loger', 'logFilePath') + conf.getValueByKey('loger', 'logFileName')
logger = logger.Loger(logFilePath, conf.getValueByKey('loger', 'logLevel')).getLoger()

# 设置基础路径
BASE_DIR = Path(__file__).parent
STATIC_WEB_DIR = BASE_DIR / "static"

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory=STATIC_WEB_DIR), name="static")


# 兜底路由：捕获所有未被其他路由匹配的 GET 请求
@app.get("/", response_class=HTMLResponse)
@app.get("/{path:path}", response_class=HTMLResponse)
async def catch_all(path: str):
    # 构建可能的静态文件路径
    static_file_path = os.path.join("static/web", path)

    # 检查请求的路径是否对应一个实际存在的静态文件
    if '.' in path and os.path.isfile(static_file_path):
        # 如果文件存在，直接返回这个静态文件
        return FileResponse(static_file_path)
    else:
        # 如果文件不存在，假设这是前端路由的路径，返回前端应用的主页 index.html
        # 前端路由库（如 React Router, Vue Router）将根据 URL 处理渲染
        return FileResponse(STATIC_WEB_DIR / "web/index.html")


if __name__ == "__main__":
    import uvicorn

    logger.info("=== LangChain Agent SSE API Starting ===")
    uvicorn.run(app, host="0.0.0.0", port=8000)
