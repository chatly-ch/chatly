import asyncio
import json
from typing import Optional

from langchain_core.tools import Tool, StructuredTool
from mcp import ClientSession
from mcp.client.sse import sse_client
from pydantic.v1 import Field, BaseModel

from app.common.config import AMAP_CONFIG

import logging

logger = logging.getLogger()


class MCPClient:
    def __init__(self):
        self._session_context = None
        self._streams_context = None
        self.session = None

    async def connect_to_sse_server(self, server_url: str):
        logger.info(f"正在连接到 SSE MCP 服务器：{server_url}")
        # 创建 SSE 客户端连接上下文管理器
        self._streams_context = sse_client(url=server_url)
        # 异步初始化 SSE 连接，获取数据流对象
        streams = await self._streams_context.__aenter__()
        # 使用数据流创建 MCP 客户端会话上下文
        self._session_context = ClientSession(*streams)
        # 初始化客户端会话对象
        self.session = await self._session_context.__aenter__()
        # 执行 MCP 协议初始化握手
        await self.session.initialize()
        # 列出可用的工具
        response = await self.session.list_tools()
        tools = response.tools
        logger.info(f"已连接到 SSE MCP 服务器：{server_url}，可用工具：{[tool.name for tool in tools]}")

    async def execute_process(self, tool, args):
        """处理查询请求"""
        if not self.session:
            raise RuntimeError("客户端会话未初始化")
        # 发送查询请求
        logger.info(f"正在调用{tool}...")
        response = await self.session.call_tool(tool, args)
        return response.content

    async def cleanup(self):
        """清理资源"""
        logger.info("正在清理资源...")
        if hasattr(self, '_session_context') and self._session_context:
            await self._session_context.__aexit__(None, None, None)
        if hasattr(self, '_streams_context') and self._streams_context:
            await self._streams_context.__aexit__(None, None, None)


# 定义具体的工具函数
async def maps_direction_bicycling(origin, destination):
    """
    骑行路径规划用于规划骑行通勤方案
    :param origin: 起点经纬度坐标
    :param destination: 终点经纬度坐标
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        # 连接到 SSE 服务器
        await client.connect_to_sse_server(url)
        tool = "maps_direction_bicycling"
        parameters = {
            "origin": origin,
            "destination": destination,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            text_content = response[0]
            json_data = json.loads(text_content.text)
            paths = json_data['paths'][0]
            return paths
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        # 清理资源
        await client.cleanup()


async def maps_direction_driving(origin, destination):
    """
    驾车路径规划可以根据用户起终点经纬度坐标规划以小客车、轿车通勤出行的方案
    :param origin: 起点经纬度坐标
    :param destination: 终点经纬度坐标
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_direction_driving"
        parameters = {
            "origin": origin,
            "destination": destination,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            text_content = response[0]
            json_data = json.loads(text_content.text)
            paths = json_data['paths'][0]
            return paths
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_direction_transit_integrated(origin, destination, city, cityd):
    """
    根据用户起终点经纬度坐标规划综合各类公共（火车、公交、地铁）交通方式的通勤方案
    :param origin: 起点经纬度坐标
    :param destination:  终点经纬度坐标
    :param city: 起点城市
    :param cityd: 终点城市
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_direction_transit_integrated"
        parameters = {
            "origin": origin,
            "destination": destination,
            "city": city,
            "cityd": cityd,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            text_content = response[0]
            json_data = json.loads(text_content.text)
            transits = json_data['transits'][0]
            return transits
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_direction_walking(origin, destination):
    """
    步行路径规划可以根据输入起点终点经纬度坐标规划100km 以内的步行通勤方案
    :param origin: 起点经纬度坐标
    :param destination: 终点经纬度坐标
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_direction_walking"
        parameters = {
            "origin": origin,
            "destination": destination,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            text_content = response[0]
            json_data = json.loads(text_content.text)
            paths = json_data['paths'][0]
            return paths
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_distance(origins, destination, dtype: int = 1):
    """
    测量两个经纬度坐标之间的距离,支持驾车、步行以及球面距离测量
    :param origins: 起点经纬度坐标
    :param destination: 终点经纬度坐标
    :param dtype: (可选，默认为"1")测量类型
    :return:
    """
    client = MCPClient()
    try:

        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_distance"
        parameters = {
            "origins": origins,
            "destination": destination,
        }
        if dtype:
            parameters["type"] = dtype
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            text_content = response[0]
            json_data = json.loads(text_content.text)
            results = json_data['results']
            return results
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_geo(address, city=None):
    """
    将详细的结构化地址转换为经纬度坐标
    :param address: 结构化地址
    :param city: (可选)指定查询的城市
    :return:
    """
    try:
        client = MCPClient()
        try:
            url = AMAP_CONFIG["url"]
            await client.connect_to_sse_server(url)
            tool = "maps_geo"
            parameters = {
                "address": address,
            }
            if city:
                parameters["city"] = city
            try:
                response = await client.execute_process(tool, parameters)
                logger.info(f"返回结果:{response}")
                text_content = response[0]
                json_data = json.loads(text_content.text)
                location = json_data['results'][0]['location']
                return location
            except Exception as e:
                logger.info(f"结果解析失败,e:{e}")
        finally:
            await client.cleanup()
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


async def maps_regeocode(location):
    """
    将一个高德经纬度坐标转换为行政区划地址信息
    :param location: 经纬度坐标
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_regeocode"
        parameters = {
            "location": location,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            result = response[0].text
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_ip_location(ip):
    """
    IP 定位根据用户输入的 IP 地址，定位 IP 的所在位置
    :param ip:IP地址
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_ip_location"
        parameters = {
            "ip": ip,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            result = response[0].text
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_around_search(location, keywords=None, radius: float = 1000):
    """
    周边搜，根据用户传入关键词以及坐标location，搜索出radius半径范围的POI。
    :param keywords: (可选)搜索关键词
    :param location: 中心点经纬度坐标
    :param radius: (可选，默认为"1000")搜索半径
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_around_search"
        parameters = {
            "location": location,
        }
        if keywords:
            parameters["keywords"] = keywords
        if radius:
            parameters["radius"] = radius
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            result = response[0].text
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_search_detail(search_id):
    """
    查询关键词搜或者周边搜获取到的POI ID的详细信息。
    :param search_id:  POI ID
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_search_detail"
        parameters = {
            "id": search_id,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            result = response[0].text
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_text_search(keywords, city=None, citylimit=False):
    """
    关键字搜索 API 根据用户输入的关键字进行 POI 搜索，并返回相关的信息
    :param keywords: 搜索关键词
    :param city: 查询城市
    :param citylimit: (可选，默认为"false")是否限制城市范围内搜索
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_text_search"
        parameters = {
            "keywords": keywords,
        }
        if city:
            parameters["city"] = city
        if citylimit:
            parameters["citylimit"] = citylimit
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            result = response[0].text
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


async def maps_weather(city):
    """
    根据城市名称或者标准adcode查询指定城市的天气
    :param city: 城市名称或者adcode
    :return:
    """
    client = MCPClient()
    try:
        url = AMAP_CONFIG["url"]
        await client.connect_to_sse_server(url)
        tool = "maps_weather"
        parameters = {
            "city": city,
        }
        try:
            response = await client.execute_process(tool, parameters)
            logger.info(f"返回结果:{response}")
            result = response[0].text
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.info(f"结果解析失败,e:{e}")
    finally:
        await client.cleanup()


# 创建Tools列表
AMAP_TOOLS = [
    Tool(
        name="maps_direction_bicycling",
        func=lambda input_str: asyncio.run(maps_direction_bicycling(*input_str.split("|"))),
        description="骑行路径规划用于规划骑行通勤方案，规划时会考虑天桥、单行线、封路等情况。最大支持 500km 的骑行路线规划。\
                    输入格式：'origin|destination'。"
    ),
    Tool(
        name="maps_direction_driving",
        func=lambda input_str: asyncio.run(maps_direction_driving(*input_str.split("|"))),
        description="驾车路径规划可以根据用户起终点经纬度坐标规划以驾车通勤出行的方案，并且返回通勤方案的数据。\
                    输入格式：'origin|destination'。"
    ),
    Tool(
        name="maps_direction_transit_integrated",
        func=lambda input_str: asyncio.run(maps_direction_transit_integrated(*input_str.split("|"))),
        description="根据用户起终点经纬度坐标规划综合各类公共（火车、公交、地铁）交通方式的通勤方案，并且返回通勤方案的数据，跨城场景下必须传起点城市与终点城市。\
                    输入格式：'origin|destination|city|cityd'。"
    ),
    Tool(
        name="maps_direction_walking",
        func=lambda input_str: asyncio.run(maps_direction_walking(*input_str.split("|"))),
        description="根据输入起点终点经纬度坐标规划100km 以内的步行通勤方案，并且返回通勤方案的数据。\
                    输入格式：'origin|destination'。"
    ),
    Tool(
        name="maps_distance",
        func=lambda input_str: asyncio.run(
            maps_distance(*(input_str.split("|") if "|" in input_str else [input_str]))),
        description="测量两个经纬度坐标之间的距离,支持驾车、步行以及球面距离测量。\
                    输入格式：'origins|destination'或'origins|destination|type'。"
    ),
    Tool(
        name="maps_geo",
        func=lambda input_str: asyncio.run(
            maps_geo(*(input_str.split("|") if "|" in input_str else [input_str]))),
        description="将详细的结构化地址转换为经纬度坐标。支持对地标性名胜景区、建筑物名称解析为经纬度坐标。\
                    输入格式：'address|city'或'address'"
    ),
    Tool(
        name="maps_regeocode",
        func=lambda input_str: asyncio.run(maps_regeocode(input_str)),
        description="将一个高德经纬度坐标转换为行政区划地址信息。\
                    输入格式：'location'。"
    ),
    Tool(
        name="maps_ip_location",
        func=lambda input_str: asyncio.run(maps_ip_location(input_str)),
        description="IP 定位根据用户输入的 IP 地址，定位 IP 的所在位置。\
                    输入格式：'ip'。"
    ),
    Tool(
        name="maps_around_search",
        func=lambda input_str: asyncio.run(
            maps_around_search(*(input_str.split("|") if "|" in input_str else [input_str]))),
        description="周边搜，根据用户传入关键词以及坐标location，搜索出radius半径范围的POI。\
                    输入格式：'location'或'location|keywords'或'location|radius'或'location|keywords|radius'。"
    ),
    Tool(
        name="maps_search_detail",
        func=lambda input_str: asyncio.run(maps_search_detail(input_str)),
        description="查询关键词搜或者周边搜获取到的POI ID的详细信息。\
                    输入格式：'id'。"
    ),
    Tool(
        name="maps_text_search",
        func=lambda input_str: asyncio.run(
            maps_text_search(*(input_str.split("|") if "|" in input_str else [input_str]))),
        description="关键字搜索 API 根据用户输入的关键字进行 POI 搜索，并返回相关的信息。\
                    输入格式：'keywords'或'keywords|city'或'keywords|citylimit'或'keywords|city|citylimit'"
    ),
    Tool(
        name="maps_weather",
        func=lambda input_str: asyncio.run(maps_weather(input_str)),
        description="根据城市名称或者标准adcode查询指定城市的天气。\
                    输入格式：'city'。"
    ),
]
