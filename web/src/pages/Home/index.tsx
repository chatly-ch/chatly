import { useState, useCallback, memo, useEffect } from "react";
import GeneralInput from "@/components/GeneralInput";
import Slogn from "@/components/Slogn";
import ChatView from "@/components/ChatView";
import { defaultProduct } from "@/utils/constants";
import { removeSession } from "@/utils";

const Home: AgentType.FC = memo(() => {
  const [inputInfo, setInputInfo] = useState<CHAT.TInputInfo>({
    message: "",
    mode: '',
  });
  const product = defaultProduct;

  useEffect(() => {
    removeSession('conversation_id')
  });

  const changeInputInfo = useCallback((info: CHAT.TInputInfo) => {
    setInputInfo(info);
  }, []);

  const renderContent = () => {
    if (inputInfo.message.length === 0) {
      return (
        <div className="pt-[120px] flex flex-col items-center">
          <Slogn />
          <div className="w-640 rounded-xl shadow-[0_18px_39px_0_rgba(198,202,240,0.1)]">
            <GeneralInput
              placeholder={product.placeholder}
              showBtn={true}
              size="big"
              disabled={false}
              product={product}
              send={changeInputInfo}
            />
          </div>
        </div>
      );
    }
    return <ChatView inputInfo={inputInfo} product={product} />;
  };

  return (
    <div className="h-full flex flex-col items-center bg-[#090e20]">
      {renderContent()}
    </div>
  );
});

Home.displayName = "Home";

export default Home;
