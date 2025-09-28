from filesystem_agent import FileSystemAgent
import os

def main():
    # 從環境變數讀取 OpenAI API 金鑰
    api_key = os.environ.get("api_key_0927")
    if not api_key:
        print("錯誤: 請在 .env 檔案中設定 api_key")
        return
    
    # 初始化 Agent
    agent = FileSystemAgent(api_key)
    
    print("檔案系統 Agent 範例使用")
    print("=" * 40)
    
    while True:
        print("\n請輸入指令 (或輸入 'exit' 退出):")
        instruction = input("> ")
        
        if instruction.lower() == 'exit':
            break
            
        try:
            # 執行指令
            result = agent.run(instruction)
            print(f"\n執行結果: {result}")
        except Exception as e:
            print(f"\n執行錯誤: {e}")

if __name__ == "__main__":
    main()