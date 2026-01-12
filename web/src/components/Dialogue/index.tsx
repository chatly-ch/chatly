import { FC, useMemo, useState, useEffect, useRef, memo } from "react";
import { Modal, Input } from "antd";
import AttachmentList from "@/components/AttachmentList";
import LoadingDot from "@/components/LoadingDot";
import { PanelItemType } from "../ActionPanel/type";
import MarkdownRenderer from "../ActionPanel/MarkdownRenderer";

type Props = {
  chat: CHAT.ChatItem;
  send?: (info: any) => void;
};


const ToolItem: FC<{
  tool: any;
}> = memo(({ tool }) => {
  return (
    <div className="rounded-[12px] border border-[#1c3665] px-12 py-8 mt-[8px]">
      <div className="text-[#acb1b8] text-[13px] leading-[20px] whitespace-pre-wrap">
        {tool.response}
      </div>
    </div>
  );
});

ToolItem.displayName = 'ToolItem';

// Memoized ThinkingGroup component to prevent unnecessary re-renders
const ThinkingGroup: FC<{
  tasks: CHAT.Task[];
  groupIndex: number;
}> = memo(({ tasks, groupIndex }) => {
  // Combine all thinking content into a single string to reduce DOM nodes
  // No need for useMemo here since the component itself is memoized
  const combinedContent = tasks.map(task => task?.response || '').join('');

  return (
    <div
      key={`thought-group-${groupIndex}`}
      className="task-group border-[#40ffaeb2]"
    >
      <div className="flex items-center mb-2">
        <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#40ffaeb2] text-white text-xs">
          <i className="fas fa-exclamation" />
        </span>
        <span className="text-[#40ffaeb2] dark:text-[#40ffaeb2] font-semibold">
          思考
        </span>
      </div>
      <div className="text-[#acb1b8] text-sm whitespace-pre-line my-2">
        {combinedContent}
      </div>
    </div>
  );
}, (prevProps, nextProps) => {
  // Return true if props are equal (no re-render), false if different (re-render)
  // For streaming content, we need to check if content actually changed
  if (prevProps.tasks.length !== nextProps.tasks.length) {
    return false; // Different length, need re-render
  }
  const prevLastTask = prevProps.tasks[prevProps.tasks.length - 1];
  const nextLastTask = nextProps.tasks[nextProps.tasks.length - 1];
  // Return true only if content is exactly the same (no re-render needed)
  return prevLastTask?.response === nextLastTask?.response;
});

ThinkingGroup.displayName = 'ThinkingGroup';

// Memoized FinalAnswerGroup component
const FinalAnswerGroup: FC<{
  tasks: CHAT.Task[];
  groupIndex: number;
}> = memo(({ tasks, groupIndex }) => {
  // No need for useMemo here since the component itself is memoized
  const combinedContent = tasks.map(task => task?.response || '').join('');

  return (
    <div
      key={`final-answer-group-${groupIndex}`}
      className="w-full mt-[8px] text-[#3986ea] text-justify line-break-anywhere break-all"
    >
      <div className="mt-[8px] whitespace-pre-line my-2">
        {combinedContent}
      </div>
    </div>
  );
}, (prevProps, nextProps) => {
  // Return true if props are equal (no re-render), false if different (re-render)
  if (prevProps.tasks.length !== nextProps.tasks.length) {
    return false; // Different length, need re-render
  }
  const prevLastTask = prevProps.tasks[prevProps.tasks.length - 1];
  const nextLastTask = nextProps.tasks[nextProps.tasks.length - 1];
  // Return true only if content is exactly the same (no re-render needed)
  return prevLastTask?.response === nextLastTask?.response;
});

FinalAnswerGroup.displayName = 'FinalAnswerGroup';


const MODAL_BG = '#1f1f1f';

const MODAL_STYLES = {
  header: {
    backgroundColor: MODAL_BG,
    color: '#ffffff',
  },
  body: {
    backgroundColor: MODAL_BG,
    color: '#acb1b8',
    height: '400px',
    overflowY: 'auto',
    display: 'flex',
    flexDirection: 'column'
  },
  footer: {
    backgroundColor: MODAL_BG,
  },
  content: {
    backgroundColor: MODAL_BG,
  },
  mask: {
    backgroundColor: 'rgba(0, 0, 0, 0.7)',
  }
} as const;

const InterruptModal: FC<{
  onClose: () => void;
  content: string;
  onSend?: (info: any) => void;
}> = ({ onClose, content, onSend }) => {
  const [isModalOpen, setIsModalOpen] = useState(true);
  const [inputValue, setInputValue] = useState("");
  const [countdown, setCountdown] = useState(60);
  const [timerKey, setTimerKey] = useState(0);
  const lastResetRef = useRef(Date.now());

  const resetCountdown = () => {
    const now = Date.now();
    // Throttle reset to avoid excessive re-renders on scroll
    if (now - lastResetRef.current > 200) {
      setCountdown(60);
      setTimerKey((prev) => prev + 1);
      lastResetRef.current = now;
    }
  };

  useEffect(() => {
    // 倒计时逻辑
    if (countdown > 0 && isModalOpen) {
      const timer = setTimeout(() => {
        setCountdown(countdown - 1);
      }, 1000);
      return () => clearTimeout(timer);
    } else if (countdown === 0 && isModalOpen) {
      // 倒计时结束，关闭对话框
      setIsModalOpen(false);
      handleCancel();
    }
  }, [countdown, isModalOpen, timerKey]);

  const handleOk = () => {
    onSend?.({
      message: inputValue,
      mode: "open_deep_research",
      type: "feedback"
    });
    setIsModalOpen(false);
    onClose();
  };

  const handleCancel = () => {
    onSend?.({
      message: '确认',
      mode: "open_deep_research",
      type: "feedback"
    });
    setIsModalOpen(false);
    onClose();
  };

  return (
    <Modal
      title={<span style={{ color: '#ffffff' }}>{`报告反馈 (${countdown}秒后关闭)`}</span>}
      open={isModalOpen}
      onOk={handleOk}
      onCancel={handleCancel}
      width="60%"
      okText="重新生成"
      cancelText="确认"
      maskClosable={false}
      okButtonProps={{ type: 'text', style: { color: '#1890ff' } }}
      cancelButtonProps={{ type: 'text', style: { color: '#ffffff' } }}
      styles={MODAL_STYLES}
    >
      <div
        className="flex-1 overflow-y-auto mb-[16px] whitespace-pre-wrap pr-[8px]"
        onScroll={resetCountdown}
      >
        {content}
      </div>
      <Input
        placeholder="请输入反馈意见"
        value={inputValue}
        onChange={(e) => {
          setInputValue(e.target.value);
          resetCountdown();
        }}
        style={{
          backgroundColor: '#2c2c2e',
          borderColor: '#3a3a3a',
          color: '#ffffff',
        }}
        className="placeholder:text-[#666666]"
      />
    </Modal>
  );
};


const Dialogue: FC<Props> = (props) => {
  const { chat, send } = props;

  let tasksList = chat.tasksList || [];
  const [showInterruptModal, setInterruptModal] = useState(false);
  const hasShownModal = useRef(false); // 跟踪是否已经显示过弹框
  const contentModal = useRef(''); // 跟踪是否已经显示过弹框

  // 检测是否有 interrupt 类型的任务，只弹一次框
  useEffect(() => {
    tasksList.map(task => {
      if (task.type === "interrupt") {
        setInterruptModal(true);
        hasShownModal.current = true; // 标记已经显示过
        contentModal.current = task.response;
        console.log(222, task.response);

      }
    })
  }, [tasksList.length]);

  // Create a stable reference for tasksList to optimize re-renders


  const taskGroups = useMemo(() => {
    if (!tasksList?.length) return [];

    let groupsArray = [];
    let currentGroup: PanelItemType[] = [];
    tasksList.forEach((task, index) => {
      const taskType = task.type || "default"; // 默认类型

      if (taskType === "thinking") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "thinking") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }

      } else if (taskType === "final_answer") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "final_answer") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }
      } else if (taskType === "final_report") {
        groupsArray.push({ type: taskType, content: task.response });
      }
    });
    return groupsArray;
  }, [tasksList?.length]);

  return (
    <div className="h-full w-full px-16 flex-1 h-0 my-8 overflow-y-auto text-[14px]  text-[#27272a]">
      {(chat.files || []).length ? (
        <div className="w-full mt-[24px] justify-end">
          <AttachmentList files={chat.files} preview={false} />
        </div>
      ) : null}
      {chat.query ? (
        <div className="w-full mt-[24px] mb-[10px] flex justify-end">
          <div className="max-w-[80%] bg-[#2c2c2e] text-[#fff] px-12 py-8 rounded-[12px] rounded-tr-[12px] rounded-br-[4px] rounded-bl-[12px] ">
            {chat.query}
          </div>
        </div>
      ) : null}
      {chat.tip ? (
        <div className="w-full rounded-[12px] mt-[24px]">{chat.tip}</div>
      ) : null}
      {taskGroups.map((group, groupIndex) => {
        // 1. 渲染 thought 组：使用优化的 ThinkingGroup 组件
        if (group.type === "thinking") {
          return (
            <ThinkingGroup
              key={`thought-group-${groupIndex}`}
              tasks={group.task}
              groupIndex={groupIndex}
            />
          );
        }
        // 2. 渲染 final_answer 组：使用优化的 FinalAnswerGroup 组件
        if (group.type === "final_answer") {
          return (
            <FinalAnswerGroup
              key={`final-answer-group-${groupIndex}`}
              tasks={group.task}
              groupIndex={groupIndex}
            />
          );
        }
        if (group.type === "final_report") {
          return (
            <div key={`final-report-${groupIndex}`} className="w-full mt-[8px]">
              <MarkdownRenderer markDownContent={group.content} darkMode={true} />
            </div>
          )
        }

        // 4. 渲染非 thought 任务（保持原有逻辑不变）
        if (group.type === "normal") {
          const normalTask = group.task;
          return (
            <div
              key={`normal-${groupIndex}`}
              className="w-full mt-[8px] text-[#3986ea]"
            >
              <ToolItem
                tool={normalTask}
              />
            </div>
          );
        }

        return null;
      })}
      {chat.loading ? <LoadingDot /> : null}
      {showInterruptModal && (
        <InterruptModal onClose={() => setInterruptModal(false)} content={contentModal.current} onSend={send} />
      )}
    </div>
  );
};

export default Dialogue;
