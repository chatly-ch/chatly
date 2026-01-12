from langchain_community.utilities import TextRequestsWrapper
from langchain_text_splitters import RecursiveCharacterTextSplitter


def web_scraper(url):
    """
    爬取网页并提取内容
    :param url:
    :return:
    """
    print("\n" + "=" * 50)
    print("正在爬取网页...")
    try:
        response = TextRequestsWrapper().get(url)

        # 文本提取
        start = response.find("<body")
        end = response.find("</body>") + 7
        body_content = response[start: end] if start != -1 else response

        # 文本分块处理
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=200,
            length_function=len
        )
        chunks = splitter.split_text(body_content)
        return "\n\n".join([f"[CHUNK {i + 1}] {chunk}" for i, chunk in enumerate(chunks)])
    except Exception as e:
        return f"爬取失败: {str(e)}"
