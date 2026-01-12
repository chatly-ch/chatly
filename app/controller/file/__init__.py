from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.controller.file import file

# 创建一个 APIRouter 实例
router = APIRouter()


@router.get("/download", response_class=FileResponse)
async def new_conversation(filename: str):
    return await file.download(filename)
