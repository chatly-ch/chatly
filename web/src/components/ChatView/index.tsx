import { useEffect, useState, useRef, useMemo, useCallback } from "react";
import { getUniqId, scrollToTop, ActionViewItemEnum, getSessionId } from "@/utils";
import querySSE from "@/utils/querySSE";
import Dialogue from "@/components/Dialogue";
import GeneralInput from "@/components/GeneralInput";
import ActionView from "@/components/ActionView";
import { RESULT_TYPES } from '@/utils/constants';
import { useMemoizedFn } from "ahooks";
import classNames from "classnames";
import Logo from "../Logo";

type Props = {
  inputInfo: CHAT.TInputInfo;
  product?: CHAT.Product;
};

// 提取纯函数到组件外
const combineCurrentChat = (
  inputInfo: CHAT.TInputInfo,
  sessionId: string,
  requestId: string
): CHAT.ChatItem => {
  return {
    query: inputInfo.message!,
    files: inputInfo.files!,
    responseType: "txt",
    sessionId,
    requestId,
    loading: true,
    forceStop: false,
    tasks: [],
    thought: "",
    response: "",
    taskStatus: 0,
    tip: "",
    multiAgent: { tasks: [] },
  };
};

const ChatView: AgentType.FC<Props> = (props) => {
  const { inputInfo: inputInfoProp, product } = props;

  const [chatTitle, setChatTitle] = useState("");
  const [taskList, setTaskList] = useState<MESSAGE.Task[]>([]);
  const [currentTasksList, setCurrentTasksList] = useState<any[]>([]);
  const [chatList, setChatList] = useState<CHAT.ChatItem[]>([]);
  const [activeTask, setActiveTask] = useState<CHAT.Task>();
  const [showAction, setShowAction] = useState(true);
  const [loading, setLoading] = useState(false);
  const chatRef = useRef<HTMLInputElement>(null);
  const sessionId = useMemo(() => getSessionId(), []);


  const changeActionStatus = useCallback((status: boolean) => {
    setShowAction(status);
  }, []);

  const openAction = useCallback((taskList: MESSAGE.Task[]) => {
    if (taskList.filter((t) => !RESULT_TYPES.includes(t.messageType)).length) {
      setShowAction(true);
    }
  }, []);

  const sendMessage = useMemoizedFn((inputInfo: CHAT.TInputInfo) => {
    const { message, mode, type } = inputInfo;
    const requestId = getUniqId();
    let currentChat = combineCurrentChat(inputInfo, sessionId, requestId);

    setChatList(prev => [...prev, currentChat]);

    if (!chatTitle) {
      setChatTitle(message!);
    }
    setLoading(true);

    const params = {
      sessionId,
      requestId,
      mode,
      query: message,
      type,
    };

    const tasksList: any[] = [];

    const handleMessage = (data: MESSAGE.Answer) => {
      const { type, content } = data;

      requestAnimationFrame(() => {
        if (data) {
          setTaskList([]);
          openAction([]);

          currentChat.response = content || "";
          currentChat.type = type || "";

          tasksList.push({ response: content || "", type: type || "" });
          currentChat.tasksList = tasksList;
          setCurrentTasksList([...tasksList]);

          setChatList(prev => {
            const newList = [...prev];
            newList[newList.length - 1] = currentChat;
            return newList;
          });

          if (type === "final_answer" || type === "final_report" || type === "error" || type === "interrupt") {
            currentChat.loading = false;
            setLoading(false);
            // setCurrentTasksList([]);
          }
        }
      });
      scrollToTop(chatRef.current!);
    };

    const handleError = (error: unknown) => {
      throw error;
    };

    const handleClose = () => {
      console.log('🚀 ~ close');
    };

    querySSE({
      body: params,
      handleMessage,
      handleError,
      handleClose,
    });
  });

  // 为 Dialogue 和 GeneralInput 创建稳定的 send 回调
  const handleSendMessage = useCallback((info: CHAT.TInputInfo) => {
    sendMessage({
      ...info,
    });
  }, [sendMessage]);

  useEffect(() => {
    if (inputInfoProp.message) {
      sendMessage(inputInfoProp);
    }
  }, [inputInfoProp]);

  return (
    <div className="h-full w-full flex justify-center bg-[#090e20]">
      <div
        className={classNames("p-24 flex flex-col flex-1 w-0", {
          "max-w-[1200px]": !showAction,
        })}
        id="chat-view"
      >
        <div className="w-full flex justify-between">
          <div className="w-full flex items-center pb-8">
            <Logo />
            <div className="overflow-hidden whitespace-nowrap text-ellipsis text-[16px] font-[500] text-[#acb1b8] mr-8">
              {chatTitle}
            </div>
          </div>
        </div>
        <div
          className="w-full flex-1 overflow-auto mb-[36px] overflow-y-auto h-full"
          ref={chatRef}
        >
          {chatList.map((chat) => (
            <div key={chat.requestId}>
              <Dialogue
                chat={chat}
                send={handleSendMessage}
              />
            </div>
          ))}
        </div>
        <GeneralInput
          placeholder={loading ? "任务进行中" : "希望 加佳自主智能体 为你做哪些任务呢？"}
          showBtn={false}
          size="medium"
          modeProps={inputInfoProp.mode}
          disabled={loading}
          product={product}
          send={handleSendMessage}
        />
      </div>
      <div
        className={classNames("transition-all w-0", {
          "opacity-0 overflow-hidden": !showAction,
          "flex-1": showAction,
        })}
      >
        <ActionView
          activeTask={activeTask}
          tasksList={currentTasksList}
          onClose={() => changeActionStatus(false)}
        />
      </div>
    </div>
  );
};

export default ChatView;
