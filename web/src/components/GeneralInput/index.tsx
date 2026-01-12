import React, { useMemo, useRef, useState, useCallback, memo } from "react";
import { Input, Radio, RadioChangeEvent, Tooltip } from "antd";
import classNames from "classnames";
import { TextAreaRef } from "antd/es/input/TextArea";
import { getOS } from "@/utils";
import './RadioStyles.css';

const { TextArea } = Input;

const CURSOR_POSITION_DELAY = 20; // 设置光标位置的延迟时间

type Props = {
  placeholder: string;
  showBtn: boolean;
  disabled: boolean;
  size: string;
  modeProps?: string;
  product?: CHAT.Product;
  send: (p: CHAT.TInputInfo) => void;
};

const GeneralInput: AgentType.FC<Props> = memo((props) => {
  const { placeholder, showBtn, disabled, product, send, modeProps } = props;
  const [question, setQuestion] = useState<string>("");
  const [mode, setMode] = useState(modeProps || 'react');
  const textareaRef = useRef<TextAreaRef>(null);
  const tempData = useRef<{
    cmdPress?: boolean;
    compositing?: boolean;
  }>({});

  const questionChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setQuestion(e.target.value);
  }, []);

  const modeChange = useCallback((e: RadioChangeEvent) => {
    setMode(e.target.value);
  }, []);

  // 提取共用的发送逻辑
  const handleSend = useCallback(() => {
    if (!question || disabled) {
      return;
    }
    send({
      message: question,
      mode,
    });
    setQuestion("");
  }, [question, disabled, mode, send]);

  const pressEnter: React.KeyboardEventHandler<HTMLTextAreaElement> = useCallback(() => {
    if (tempData.current.compositing) {
      return;
    }
    // 按住command 回车换行逻辑
    if (tempData.current.cmdPress) {
      const textareaDom = textareaRef.current?.resizableTextArea?.textArea;
      if (!textareaDom) {
        return;
      }
      const { selectionStart, selectionEnd } = textareaDom;
      const newValue =
        question.substring(0, selectionStart) +
        '\n' +
        question.substring(selectionEnd);

      setQuestion(newValue);
      setTimeout(() => {
        textareaDom.selectionStart = selectionStart + 1;
        textareaDom.selectionEnd = selectionStart + 1;
        textareaDom.focus();
      }, CURSOR_POSITION_DELAY);
      return;
    }
    // 发送消息
    handleSend();
  }, [question, handleSend]);

  const handleKeyDown = useCallback((event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter') {
      event.preventDefault();
    }
    tempData.current.cmdPress = event.metaKey || event.ctrlKey;
  }, []);

  const handleKeyUp = useCallback(() => {
    tempData.current.cmdPress = false;
  }, []);

  const handleCompositionStart = useCallback(() => {
    tempData.current.compositing = true;
  }, []);

  const handleCompositionEnd = useCallback(() => {
    tempData.current.compositing = false;
  }, []);

  const enterTip = useMemo(() => {
    return `⏎发送，${getOS() === 'Mac' ? '⌘' : 'ctrl'} + ⏎ 换行`;
  }, []);

  return (
    <div className={showBtn ? "rounded-[12px] p-1" : ""}>
      <div className="rounded-[12px] border border-[#2c2c2e] overflow-hidden p-[12px] bg-[#2c2c2e]">
        <div className="relative">
          <TextArea
            ref={textareaRef}
            value={question}
            placeholder={placeholder}
            className={classNames(
              "h-62 no-border-textarea text-[#a7a7ae] border-0 resize-none p-[0px] focus:border-0 bg-[#2c2c2e]",
              showBtn && product ? "indent-0" : ""
            )}
            onChange={questionChange}
            onPressEnter={pressEnter}
            onKeyDown={handleKeyDown}
            onKeyUp={handleKeyUp}
            onCompositionStart={handleCompositionStart}
            onCompositionEnd={handleCompositionEnd}
          />
        </div>
        <div className="h-30 flex justify-between items-center mt-[6px]">
          <Radio.Group
            onChange={modeChange}
            value={mode}
            defaultValue='react'
            size="small"
            className="custom-radio-group text-[12px] text-gray-300 border-none bg-[#2c2c2e]"
          >
            <Radio.Button value="react" className={`border-none rounded-md bg-[#2c2c2e] ${mode === 'react' ? 'text-[#1e1e1e] font-bold' : 'bg-[#2c2c2e] text-[#ccc]'}`}>流态闪馈</Radio.Button>
            <Radio.Button value="plan" className={`border-none rounded-md bg-[#2c2c2e] ${mode === 'plan' ? 'text-[#1e1e1e] font-bold' : 'bg-[#2c2c2e] text-[#ccc]'}`}>航迹重校</Radio.Button>
            <Radio.Button value="open_deep_research" className={`border-none rounded-md bg-[#2c2c2e] ${mode === 'open_deep_research' ? 'text-[#1e1e1e] font-bold' : 'bg-[#2c2c2e] text-[#ccc]'}`}>深度探索</Radio.Button>
          </Radio.Group>
          <div className="flex items-center">
            <span className="text-[12px] text-gray-300 mr-8 flex items-center">
              {enterTip}
            </span>
            <Tooltip title="发送">
              <i
                className={`font_family icon-fasongtianchong ${!question || disabled
                  ? "cursor-not-allowed pointer-events-none"
                  : "cursor-pointer text-[#ccc]"
                  }`}
                onClick={handleSend}
              />
            </Tooltip>
          </div>
        </div>
      </div>
    </div>
  );
});

GeneralInput.displayName = 'GeneralInput';

export default GeneralInput;
