import { fetchEventSource, EventSourceMessage } from '@microsoft/fetch-event-source';
import { getSession, setSession } from "@/utils";

// const customHost = SERVICE_BASE_URL || '';
const DEFAULT_SSE_URL = '/chat';
const DEFAULT_URL = '/conversation_id';

const SSE_HEADERS = {
  'Content-Type': 'application/json',
  'Cache-Control': 'no-cache',
  'Connection': 'keep-alive',
  'Accept': 'text/event-stream',
};

interface SSEConfig {
  body: any;
  handleMessage: (data: any) => void;
  handleError: (error: Error) => void;
  handleClose: () => void;
}

/**
 * 创建服务器发送事件（SSE）连接
 * @param config SSE 配置
 * @param url 可选的自定义 URL
 */
export default async (config: SSEConfig, url: string = DEFAULT_SSE_URL): void => {
  const { body = null, handleMessage, handleError, handleClose } = config;

  try {
    let conversation_id = '';
    if (!getSession('conversation_id')) {
      // 1. 先获取UUID
      const uuidResponse = await fetch(DEFAULT_URL, {
        method: 'GET',
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
        },
      });

      if (!uuidResponse.ok) {
        throw new Error(`获取UUID失败: ${uuidResponse.status} ${uuidResponse.statusText}`);
      }

      const uuidData = await uuidResponse.json();
      conversation_id = uuidData.conversation_id; // 假设响应格式为 { "uuid": "xxx-xxx-xxx" }
      setSession('conversation_id', conversation_id);
      if (!conversation_id) {
        throw new Error('获取的UUID为空');
      }
    }

  conversation_id = getSession('conversation_id');
  fetchEventSource(url, {
    method: 'POST',
    credentials: 'include',
    headers: SSE_HEADERS,
    body: JSON.stringify({ ...body, conversation_id }),
    openWhenHidden: true,
    onmessage(event: EventSourceMessage) {
      if (event.data) {
        try {
          const parsedData = JSON.parse(event.data);
          handleMessage(parsedData);
        } catch (error) {
          console.error('Error parsing SSE message:', error);
          handleError(new Error('Failed to parse SSE message'));
        }
      }
    },
    onerror(error: Error) {
      console.error('SSE error:', error);
      handleError(error);
    },
    onclose() {
      console.log('SSE connection closed');
      handleClose();
    }
  });
    
  } catch (error) {
    console.error('获取UUID过程出错:', error);
  }
};
