# LLM 整合開發環境

本專案提供多種大型語言模型(LLM)的整合開發環境，包含以下功能：
- 支援 OpenAI 和 Ollama 等 LLM API
- 整合 LangChain 框架
- 提供統一的對話接口

## 環境設定

### Windows 系統
```powershell
# 1. 建立虛擬環境
python3 -m venv .venv

# 2. 執行權限設定 (僅首次需要)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 3. 啟動虛擬環境
.venv\Scripts\Activate.ps1
```

### Linux/Mac 系統
```bash
# 1. 建立虛擬環境
python3 -m venv .venv

# 2. 啟動虛擬環境
source .venv/bin/activate
```

## 安裝依賴
```bash
pip install -r requirement.txt
```

## 使用說明

### 執行特定模組
```bash
python cubeAgent.py    # 立方體代理
python qwen.py         # 通義千問接口
python ollamaAPI.py    # Ollama API 接口
python langchainChatOpenAI.py  # LangChain + OpenAI 整合
```

## 依賴管理

### 設置 API 金鑰

在 `.env` 檔中設置 API 金鑰，例如：

```plaintext
api_key=your_api_key_here
```

確保 `.env` 檔存在項目根目錄中，並包含上述內容。
### 更新依賴清單
```bash
pip freeze > requirement.txt
```

### 退出虛擬環境
```bash
deactivate
```

## 專案結構
- `cubeAgent.py`: 立方體代理實現
- `langchainChatOpenAI.py`: LangChain 與 OpenAI 整合
- `ollamaAPI.py`: Ollama API 接口
- `qwen.py`: 通義千問模型接口
- `requirement.txt`: 依賴套件清單
