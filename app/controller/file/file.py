from fastapi.responses import FileResponse


async def download(filename: str):
    file_path = f"static/files/{filename}"
    # 设置强制下载的响应头
    headers = {"Content-Disposition": f'attachment; filename="{file_path}"'}

    return FileResponse(
        path=file_path,
        filename=file_path,  # 这也会影响 Content-Disposition
        media_type="application/octet-stream",  # 通用的二进制流类型，通常促使浏览器下载
        headers=headers
    )
