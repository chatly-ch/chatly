import React, { forwardRef, useImperativeHandle, useRef, memo } from "react";
import classNames from "classnames";
import Title from "./Title";
import { GetProps } from "antd";
import { useSafeState } from "ahooks";
import { useConstants } from "@/hooks";
import FilePreview from "./FilePreview";
import { ActionViewItemEnum } from "@/utils";

import FileList from "./FileList";
import { PanelItemType } from "../ActionPanel";

type ActionViewRef = {
  /**
   * 显示文件
   * @param file 文件
   * @returns
   */
  setFilePreview: (file?: CHAT.TFile) => void;
  /**
   * 改变现实的面板
   */
  changeActionView: (item: ActionViewItemEnum) => void;
};

const useActionView = () => {
  const ref = useRef<ActionViewRef>(null);

  return ref;
};

type ActionViewProps = {
  className?: string;
  onClose?: () => void;
  title?: React.ReactNode;
  tasksList?: (PanelItemType)[];
  activeTask?: CHAT.Task;
  ref?: React.Ref<ActionViewRef>;
} & GetProps<typeof Title>;

const ActionViewComp = memo(forwardRef<ActionViewRef, ActionViewProps>((props, ref) => {
  const { className, onClose, title, activeTask, tasksList } = props;
  // console.log("tasksList", tasksList);
  const [curFileItem, setCurFileItem] = useSafeState<CHAT.TFile>();

  // const { defaultActiveActionView, actionViewOptions } = useConstants();
  const { defaultActiveActionView } = useConstants();

  const [activeActionView, setActiveActionView] = useSafeState(defaultActiveActionView);

  useImperativeHandle(ref, () => {
    return {
      setFilePreview: (file) => {
        setActiveActionView(ActionViewItemEnum.file);
        setCurFileItem(file);
      },
      changeActionView: setActiveActionView
    };
  });
  return (
    <div
      className={classNames(
        "p-24 pt-8 pb-24 w-full h-full flex flex-col",
        className
      )}
    >
      <Title onClose={onClose}>{title || "工作空间"}</Title>
      {/* <Tabs
        value={activeActionView}
        onChange={setActiveActionView}
        options={actionViewOptions}
      /> */}
      {/* 展示区域 */}
      <div className="mt-12 flex-1 h-0 flex flex-col">
        <FilePreview
          taskItem={activeTask}
          tasksList={tasksList}
          className={classNames({
            hidden: activeActionView !== ActionViewItemEnum.follow,
          })}
        />
        {activeActionView === ActionViewItemEnum.file && (
          <FileList
            activeFile={curFileItem}
            clearActiveFile={() => {
              setCurFileItem(undefined);
            }}
          />
        )}
      </div>
    </div>
  );
}));

// eslint-disable-next-line @typescript-eslint/ban-ts-comment
// @ts-expect-error
const ActionView: typeof ActionViewComp & {
  useActionView: typeof useActionView
} = ActionViewComp;
ActionView.useActionView = useActionView;

export default ActionView;