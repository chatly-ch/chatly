import os
from io import BytesIO
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter
import PyPDF2
import markdown

def parse_file(
    content: bytes,
    filename: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 100
) -> List[Dict]:
    """
    解析文件内容为分块的Document对象列表
    Args:
        content: 文件二进制内容
        filename: 文件名（用于识别格式）
        chunk_size: 分块大小
        chunk_overlap: 分块重叠度
    Returns:
        包含content和metadata的字典列表（符合Document格式）
    """
    # 1. 根据文件扩展名解析文本
    ext = os.path.splitext(filename)[1].lower()
    full_text = ""
    metadata_base = {"filename": filename}

    if ext == ".txt":
        full_text = content.decode("utf-8", errors="ignore")
    elif ext == ".pdf":
        pdf_file = BytesIO(content)  # 关键修改
        reader = PyPDF2.PdfReader(pdf_file)  # 使用包装后的对象
        full_text = "\n".join([page.extract_text() or "" for page in reader.pages])
    elif ext in [".md", ".markdown"]:
        # 解析Markdown（转为纯文本）
        html = markdown.markdown(content.decode("utf-8"))
        full_text = html  # 可进一步用BeautifulSoup提取纯文本
    else:
        raise ValueError(f"不支持的文件格式: {ext}")

    # 2. 文本分块
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_text(full_text)

    # 3. 构造Document对象列表（含元数据）
    documents = []
    for i, chunk in enumerate(chunks):
        # 每个分块添加元数据（文件名+分块索引）
        metadata = {** metadata_base, "chunk_index": i}
        documents.append({"content": chunk, "metadata": metadata})

    return documents