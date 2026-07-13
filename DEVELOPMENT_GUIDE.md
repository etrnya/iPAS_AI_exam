# 🛠️ iPAS AI應用規劃師檢定系統 - 開發與配置指南

本專案旨在提供一個輕量、美觀且具備 AI 輔助的檢定系統，協助使用者在 11 月 7 日前高效準備 iPAS AI應用規劃師（初階/中階）能力鑑定。

---

## 📅 專案 Roadmap 與開發進度

```mermaid
gantt
    title iPAS AI應用規劃師檢定系統開發時程
    dateFormat  YYYY-MM-DD
    section Phase 1: 基礎建設
    建立術語與開發規範      :active, 2026-07-13, 1d
    題庫 PDF 解析與轉檔腳本 : 2026-07-14, 2d
    Google Sheets & GAS 設定: 2026-07-16, 2d
    section Phase 2: UI 與核心功能
    作答介面與 Bento 作答卡  : 2026-07-18, 3d
    模擬考與計時機制        : 2026-07-21, 2d
    錯題本與考點熱度統計    : 2026-07-23, 3d
    section Phase 3: AI 與部署
    Gemini API 解題助手     : 2026-07-26, 2d
    GitHub Pages 部署與測試 : 2026-07-28, 2d
```

---

## ⚙️ 1. 環境配置與依賴安裝

### Python 題目解析環境 (本機執行)
本專案使用 Python 解析 `iPAS/` 底下的考古題 PDF 與學習指引：

1. **建立並啟動虛擬環境**：
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. **安裝 PDF 處理與 MarkItDown 依賴**：
   ```bash
   pip install pypdf pdfplumber pydantic google-generativeai
   ```

---

## 📊 2. Google Sheets 資料庫配置

請在您的 Google 雲端硬碟建立一個試算表，包含以下分頁：

### A. 題庫頁 (`questionPool`)
| 欄位名稱 | 變數對照 | 說明 |
| :--- | :--- | :--- |
| `id` | `questionId` | 唯一識別碼 (例如: `AI_FUND_115_1_01`) |
| `subject` | `subject` | 科目：`Subject_AI_Fundamentals` 或 `Subject_Generative_AI` |
| `source` | `source` | 考卷來源 (例如: `115年第一次初級`) |
| `questionNo` | `questionNo` | 題號 |
| `questionText` | `questionText` | 題目描述 |
| `optionA` | `optionA` | 選項 A |
| `optionB` | `optionB` | 選項 B |
| `optionC` | `optionC` | 選項 C |
| `optionD` | `optionD` | 選項 D |
| `correctAnswer` | `correctAnswer` | 正確答案 (`A` / `B` / `C` / `D`) |
| `tags` | `tags` | 考點標籤 (以逗號分隔，例如: `LLM, Transformer`) |
| `explanation` | `explanation` | AI 或官方提供之解析 |

### B. 答題紀錄頁 (`userAttempt`)
| 欄位名稱 | 變數對照 | 說明 |
| :--- | :--- | :--- |
| `attemptId` | `attemptId` | 唯一紀錄 ID |
| `questionId` | `questionId` | 題目對應 ID |
| `selectedAnswer` | `selectedAnswer` | 使用者選的答案 |
| `status` | `status` | 正答 (`correct`) / 誤答 (`incorrect`) |
| `attemptTime` | `attemptTime` | 時間戳記 |

---

## 🌐 3. Google Apps Script (GAS) 部署步驟

1. 在試算表中點選 `擴充功能` ➔ `Apps Script`。
2. 貼入本專案 `gas/Code.js` 之原始碼。
3. 點選 `部署` ➔ `新增部署`：
   - 類型選擇：`網頁應用程式` (Web App)。
   - 執行身分：`我` (您的 Google 帳戶)。
   - 誰有存取權：`所有人` (Anyone)。
4. 部署後複製 **網頁應用程式 URL** (Web App URL)，並將其填入本系統網頁的前端「API 同步設定」中。

---

## 🚀 4. GitHub Pages 部署

1. 將本專案推送到您的 GitHub 儲存庫。
2. 前往儲存庫 `Settings` ➔ `Pages`。
3. 在 `Build and deployment` 的 `Source` 選擇 `Deploy from a branch`。
4. 選擇 `main` 分支與 `/` 根目錄，存檔。
5. 稍等數分鐘即可透過 `https://<username>.github.io/<repo-name>/` 存取您的專案。

---

## 🔄 5. 新增考題自動化 Pipeline (未來更新題庫步驟)

當未來經濟部發布了新的考古題（例如 115 年第三次、116 年第一次等），您只需透過以下 4 個步驟，即可自動將題目整理、分類、並上架至線上刷題網頁與雲端試算表：

### 步驟一：準備 PDF 檔與命名
將新下載的考古題 PDF 檔案放入專案根目錄的 `iPAS/` 資料夾下。
> 💡 **命名建議**：如 `115年第二次初級AI應用規劃師_第一科_人工智慧基礎概論_公告試題_20260604212644.pdf`。

### 步驟二：執行 PDF 文字轉檔
在虛擬環境啟用狀態下，執行以下腳本，將 `iPAS/` 底下的 PDF 自動提取為 `.md` 文字檔：
```bash
python scripts/extract_pdf_text.py
```
轉換後的文字檔將會生成於 `iPAS_md/` 資料夾。

### 步驟三：執行結構化題目解析
執行解析器腳本，將轉好的文字題目結構化（自動切分題幹、選項 A/B/C/D、正確答案），並追加寫入 `questions.json`：
```bash
python scripts/parse_questions.py
```
> 💡 *本解析器會自動處理常見的全半形字元轉換（如全形 `Ｃ 4.` 修正），保證資料正確性。*

### 步驟四：執行考點自動分類打標籤
執行以下腳本，它會根據題目的關鍵字（如 `One-hot`、`基本法`、`RAG`），自動為新題目分類並打上 5 大考點標籤，用以支持網頁上的「考點專題分類練習」：
```bash
python scripts/auto_tag_questions.py
```

### 步驟五：一鍵同步至 Google Sheets 與 GitHub Pages
1.  **同步試算表**：確保本機的 `config.json` 內有設定好您的 GAS Web App URL，然後執行：
    ```bash
    python scripts/upload_to_gas.py
    ```
    這會把最新的題目數據一鍵上傳覆蓋至您的雲端 `questionPool` 工作表。
2.  **上傳 GitHub**：
    ```bash
    git add .
    git commit -m "feat: 新增 OOO 年第 O 次考古題題庫與考點自動分類"
    git push
    ```
    上傳後，GitHub Pages 的刷題網頁將在 1 分鐘內完成熱更新，即可在線上做最新的題目！
