import { useMemo, useRef, FC, useState, useEffect } from "react";
import classNames from "classnames";
import { PanelItemType } from "./type";
import { PanelProvider } from ".";
import { useMemoizedFn } from "ahooks";
import MarkdownRenderer from "./MarkdownRenderer";

interface ActionPanelProps {
  taskItem?: PanelItemType;
  tasksList?: PanelItemType[];
  allowShowToolBar?: boolean;
  className?: string;
  noPadding?: boolean;
}

const ToolItem: FC<{
  tool: any;
}> = ({ tool }) => {
  const [displayedText, setDisplayedText] = useState("");
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    // 当 tool 或 tool.response 变化时重置状态
    setDisplayedText("");
    setCurrentIndex(0);
  }, [tool]);

  useEffect(() => {
    if (!tool.response || currentIndex >= tool.response.length) return;

    const timer = setTimeout(() => {
      setDisplayedText((prev) => prev + tool.response[currentIndex]);
      setCurrentIndex((prev) => prev + 1);
    }, 8); // 调整速度：数值越小输出越快

    return () => clearTimeout(timer);
  }, [currentIndex, tool.response]);

  const startComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#0e1527] rounded-md bg-[#0e1527]">
          {/* 警告内容和光标 */}
          <div className="text-[#3986ea] dark:text-red-200 text-sm">
            {displayedText}
          </div>
        </div>
      </div>
    );
  };
  const stepComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#e19a24] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#e19a24] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#e19a24] dark:text-[#e19a24] font-semibold">
              步骤
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] font-bold dark:text-red-200 text">
            {displayedText}
          </div>
        </div>
      </div>
    );
  };
  const thoughtComponent = () => {
    return (
      <div className="mt-[8px] inline-block">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#1c3665] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#3c82f6] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#3c82f6] dark:text-[#3c82f6] font-semibold">
              思考
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] dark:text-red-200 text-sm">
            {displayedText}
            {currentIndex < (tool.response?.length || 0) && (
              <span className="ml-1 inline-block w-0.5 h-4 bg-red-500 animate-pulse"></span>
            )}
          </div>
        </div>
      </div>
    );
  };
  const actionComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#11b47e] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#11b47e] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#11b47e] dark:text-[#11b47e] font-semibold">
              工具调用
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] dark:text-red-200 text-sm">
            {displayedText}
            {currentIndex < (tool.response?.length || 0) && (
              <span className="ml-1 inline-block w-0.5 h-4 bg-red-500 animate-pulse"></span>
            )}
          </div>
        </div>
      </div>
    );
  };
  const observationComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#11b47e] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#11b47e] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#11b47e] dark:text-[#11b47e] font-semibold">
              工具调用返回结果
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] dark:text-red-200 text-sm">
            {displayedText}
            {currentIndex < (tool.response?.length || 0) && (
              <span className="ml-1 inline-block w-0.5 h-4 bg-red-500 animate-pulse"></span>
            )}
          </div>
        </div>
      </div>
    );
  };
  const planComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#93b411] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#93b411] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#93b411] dark:text-[#93b411] font-semibold">
              计划
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] dark:text-red-200 text-sm">
            {displayedText}
            {currentIndex < (tool.response?.length || 0) && (
              <span className="ml-1 inline-block w-0.5 h-4 bg-red-500 animate-pulse"></span>
            )}
          </div>
        </div>
      </div>
    );
  };
  const sectionComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#e19a24] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#e19a24] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#e19a24] dark:text-[#e19a24] font-semibold">
              章节
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] font-bold dark:text-red-200 text">
            {displayedText}
          </div>
        </div>
      </div>
    );
  };
  const sectionContentComponent = () => {
    return (
      <div className="mt-[8px]">
        {/* 添加了边框和背景色的容器 */}
        <div className="mb-[8px] p-8 border border-[#96fbc4] rounded-md bg-[#0e1527] dark:bg-red-900/20">
          {/* 警告标题行 */}
          <div className="flex items-center mb-2">
            <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#96fbc4] text-white text-xs">
              <i className="fas fa-exclamation" />
            </span>
            <span className="text-[#96fbc4] dark:text-[#96fbc4] font-semibold">
              章节内容
            </span>
          </div>

          {/* 警告内容和光标 */}
          <div className="text-[#acb1b8] font-bold dark:text-red-200 text">
            <MarkdownRenderer markDownContent={tool.response} darkMode={true} />
          </div>
        </div>
      </div>
    );
  };
  switch (tool.type) {
    case "start":
    case "status":
    case "error":
      return startComponent();
    case "step":
      return stepComponent();
    // case "action":
    //   return actionComponent();
    // case "observation":
    //   return observationComponent();
    // case "plan":
    //   return planComponent();
    // case "thought":
    //   return thoughtComponent();
    case "section":
      return sectionComponent();
    case "section_content":
      return sectionContentComponent();
    default:
      return null;
  }
};

const ActionPanel: FC<ActionPanelProps> = (props) => {
  const { className, tasksList } = props;

  const ref = useRef<HTMLDivElement>(null);

  const scrollToBottom = useMemoizedFn(() => {
    setTimeout(() => {
      ref.current?.scrollTo({
        top: ref.current!.scrollHeight,
        behavior: "smooth",
      });
    }, 10);
  });

  // 添加自动滚动效果，当流式输出时自动滚动到底部
  useEffect(() => {
    const lastTask = tasksList?.[tasksList.length - 1];
    if (lastTask?.response || lastTask?.type) {
      scrollToBottom();
    }
  }, [
    tasksList?.length,
    tasksList?.[tasksList.length - 1]?.response,
    scrollToBottom,
  ]);

  const taskGroups = useMemo(() => {
    if (!tasksList?.length) return [];

    // const groupsMap: Record<string, PanelItemType[]> = {};
    const groupsArray = [];
    let currentGroup: PanelItemType[] = [];
    tasksList.forEach((task, index) => {
      const taskType = task.type || "default"; // 默认类型


      // if (!groupsMap[taskType]) {
      //   groupsMap[taskType] = [];
      // }
      if (taskType === "thought") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "thought") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }

      } else if (taskType === "plan") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "plan") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }
      } else if (taskType === "step_answer") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "step_answer") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }
      } else if (taskType === "action") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "action") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }
      } else if (taskType === "observation") {
        let type = task?.type || 'default'
        if (tasksList[index - 1]?.type !== "observation") {
          currentGroup = []
          groupsArray.push({ type, task: currentGroup });
          currentGroup.push(task);
        } else {
          // 不满足条件时，直接push
          currentGroup.push(task);
        }
      } else {
        let type = task?.type || 'default'
        // if (currentGroup.length > 0) {
        //   // handleTypeGroup(currentGroup, groupsMap, type)
        //   groupsArray.push({ type: tasksList[index - 1]?.type, tasks: currentGroup });
        //   currentGroup = []; // 重置组
        // }
        groupsArray.push({ type, task });
      }
    });

    // // 处理最后剩余的 thought 组
    // if (currentGroup.length > 0) {
    //   groupsMap[taskType].push({ type, tasks: currentGroup });
    // }


    return groupsArray;
  }, [tasksList?.length]); // 仅当 tasksList 变化时重新分组（适配 SSE 流式更新）
  return (
    <PanelProvider
      value={{
        wrapRef: ref,
        scrollToBottom,
      }}
    >
      <div className={classNames("w-full px-16", className)} ref={ref}>

        {/* 渲染分组后的任务：每个组都是完整标签结构 */}
        {(taskGroups.map((group, groupIndex) => {

          // 1. 渲染 thought 组：外层统一样式 + 内部逐个 thought
          if (group.type === "thought") {
            return (
              <div
                key={`thought-group-${groupIndex}`}
                // Thought 总体外层样式（完整容器，不再拆分标签）
                className="task-group border-[#3c82f6]"
              >
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#3c82f6] text-white text-xs">
                    <i className="fas fa-exclamation" />
                  </span>
                  <span className="text-[#3c82f6] dark:text-[#3c82f6] font-semibold">
                    规划
                  </span>
                </div>
                {group?.task?.map((thoughtTask, taskIndex) => (
                  <div
                    key={`thought-${groupIndex}-${taskIndex}`}
                    className="inline text-[#acb1b8] text-sm whitespace-pre-line my-2"
                  >
                    <span>{thoughtTask?.response}</span>
                  </div>
                ))}
              </div>
            );
          }

          // 2. 渲染 plan 组：外层统一样式 + 内部逐个 plan
          if (group.type === "plan") {
            return (
              <div
                key={`thought-group-${groupIndex}`}
                // Thought 总体外层样式（完整容器，不再拆分标签）
                className="task-group border-[#40fffdb2]"
              >
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#40fffdb2] text-white text-xs">
                    <i className="fas fa-exclamation" />
                  </span>
                  <span className="text-[#40fffdb2] dark:text-[#40fffdb2] font-semibold">
                    计划
                  </span>
                </div>
                {group?.task?.map((thoughtTask, taskIndex) => (
                  <div
                    key={`thought-${groupIndex}-${taskIndex}`}
                    className="inline text-[#acb1b8] text-sm whitespace-pre-line my-2"
                  >
                    <span>{thoughtTask?.response}</span>
                  </div>
                ))}
              </div>
            );
          }
          // 2. 渲染 action
          if (group.type === "action") {

            return (
              <div
                key={`thought-group-${groupIndex}`}
                // Thought 总体外层样式（完整容器，不再拆分标签）
                className="task-group border-[#40c4ff]"
              >
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#40c4ff] text-white text-xs">
                    <i className="fas fa-exclamation" />
                  </span>
                  <span className="text-[#40c4ff] dark:text-[#40c4ff] font-semibold">
                    工具调用
                  </span>
                </div>
                {group?.task?.map((thoughtTask, taskIndex) => (
                  <div
                    key={`thought-${groupIndex}-${taskIndex}`}
                    className="inline text-[#acb1b8] text-sm whitespace-pre-line my-2"
                  >
                    <span>{thoughtTask?.response}</span>
                  </div>
                ))}
              </div>
            );
          }
          // 2. 渲染 step_answer
          if (group.type === "step_answer") {

            return (
              <div
                key={`thought-group-${groupIndex}`}
                // Thought 总体外层样式（完整容器，不再拆分标签）
                className="task-group border-[#9fff40b2]"
              >
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#9fff40b2] text-white text-xs">
                    <i className="fas fa-exclamation" />
                  </span>
                  <span className="text-[#9fff40b2] dark:text-[#9fff40b2] font-semibold">
                    步骤回答
                  </span>
                </div>
                {group?.task?.map((thoughtTask, taskIndex) => (
                  <div
                    key={`thought-${groupIndex}-${taskIndex}`}
                    className="inline text-[#acb1b8] text-sm whitespace-pre-line my-2"
                  >
                    <span>{thoughtTask?.response}</span>
                  </div>
                ))}
              </div>
            );
          }
          // 2. 渲染 observation
          if (group.type === "observation") {

            return (
              <div
                key={`thought-group-${groupIndex}`}
                // Thought 总体外层样式（完整容器，不再拆分标签）
                className="task-group border-[#efff40b2]"
              >
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center w-5 h-5 mr-2 rounded-full bg-[#efff40b2] text-white text-xs">
                    <i className="fas fa-exclamation" />
                  </span>
                  <span className="text-[#efff40b2] dark:text-[#efff40b2] font-semibold">
                    工具调用返回结果
                  </span>
                </div>
                {group?.task?.map((thoughtTask, taskIndex) => (
                  <div
                    key={`thought-${groupIndex}-${taskIndex}`}
                    className="inline text-[#acb1b8] text-sm whitespace-pre-line my-2"
                  >
                    <span>{thoughtTask?.response}</span>
                  </div>
                ))}
              </div>
            );
          }

          // 2. 渲染非 start step
          if (group.type === "start" || group.type === "step") {
            const normalTask = group.task;
            return (
              <div
                key={`normal-${groupIndex}`}
                className="w-full mt-[8px]"
              >
                <ToolItem tool={normalTask} />
              </div>
            );
          }
          const normalTask = group.task;
          return (
            <div
              key={`normal-${groupIndex}`}
              className="w-full mt-[8px]"
            >
              <ToolItem tool={normalTask} />
            </div>
          );

        }))}

      </div>
    </PanelProvider>
  );
};

ActionPanel.displayName = "ActionPanel";

export default ActionPanel;
