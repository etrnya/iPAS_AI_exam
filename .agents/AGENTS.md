# iPAS AI應用規劃師檢定系統 - AI 助理開發與防坑指南

本文件定義 `iPAS_AI_exam` 專案特定的設計限制、資料同步地雷與純前端 API 安全防禦原則。

---

## 🛠️ 1. 技術棧與架構

- **前端介面**：HTML5, Vanilla CSS, Vanilla JS (GitHub Pages 部署)。
- **資料庫/後台**：Google Sheets (透過 Apps Script Web App API 進行讀寫) + 本地 `localStorage` 快取。
- **AI 解題助手**：Gemini API (使用者於前端輸入個人 API Key 並存於 `localStorage`)。
- **題目解析器**：Python 3.10+ (用於將 PDF 考古題與學習指引解析為 JSON / Markdown 資料結構)。

---

## 🚫 2. 專案專屬地雷 (AI 必須遵循的防線)

### A. 前端 API Key 安全防護 (禁止硬編碼)
* **地雷原因**：本系統為 GitHub Pages 部署之純前端網頁。若在 JS 代碼中直接寫入 Gemini API Key，一旦 Push 到 GitHub 儲存庫，金鑰將會立刻被掃描並失效，且造成安全風險。
* **開發規則**：
  1. 系統必須提供一個「API 金鑰設定」UI 彈窗或輸入框。
  2. 金鑰必須安全存放在瀏覽器的 `localStorage`（變數名：`gemini_api_key`）中。
  3. 發送請求時，動態讀取該金鑰；若未設定，提示使用者輸入。

### B. Google Sheets Apps Script CORS 與權限
* **地雷原因**：前端 JS 透過 `fetch()` 請求 GAS Web App 時，經常因為未處理跨來源資源共用 (CORS) 或 Google 重導向，導致 `Blocked by CORS policy` 錯誤。
* **開發規則**：
  1. GAS 端回傳資料時，必須使用 `ContentService.createTextOutput()` 並打包為 JSON。
  2. 部署 Web App 時必須設定存取權限為 `Anyone` (甚至包含 `Anonymous` 匿名存取)，執行身分為 `Me` (開發者本人)。
  3. 前端 fetch 時，需注意 Google 會將請求重導向 (Redirect)，JS `fetch` 會自動處理，但應避免使用 `no-cors` 模式（這會導致無法讀取 Response 內容）。

### C. 題目 PDF 解析規則 (Jaro-Winkler 與 Regex 穩定性)
* **地雷原因**：iPAS 考古題 PDF 的文字排版中，選項（如 `(A)` 或 `A.`）常會與題目文字夾雜，或跨行斷句，直接使用簡易的 `split` 極易錯漏。
* **開發規則**：
  1. 使用 Python 解析題目時，必須以 Regex 精確匹配 `^\d+\.`（題號）與 `\([A-D]\)` 或 `[A-D]\.`（選項）。
  2. 解析後產出的 JSON 格式需與 [GLOSSARY.md](file:///C:/Users/etrny/.gemini/antigravity/scratch/iPAS_AI_exam/GLOSSARY.md) 對齊。
  3. 產生的題庫 JSON 應上傳至 Google Sheet 或是直接作為靜態資源部署，以確保前端載入速度。

### D. 本地 LocalStorage 快取防禦
* **地雷原因**：當使用者清除瀏覽器快取時，`userAttempt` 作答紀錄會遺失。
* **開發規則**：
  1. 系統以 `localStorage` 作為即時作答與錯題快取。
  2. 必須實作「同步至雲端」按鈕，主動將最新的 `userAttempt` 與錯題本同步寫入 Google Sheet。

### E. API 費率黑天鵝防範與大批次任務防護
* **地雷原因**：在大批次呼叫（如 600 題考古題重點生成或詳解批量生成）時，若本地快取（Qdrant / JSON cache）失效，或 client 逾時設定過短導致 local cache 無法寫入，容易在無感重試中反覆向雲端發送高額 context 請求。更嚴重的是，如果 Base 級別 API 因擁堵失敗，級聯調度會自動降級到高達 20 倍費率的 Pro 模型（如 `vertex/gemini-2.5-pro`），引發帳單超支事故。
* **開發規則**：
  1. **禁止在批次任務中調用 Pro 級別模型**：所有大批量文字處理任務，必須在 payload 中明確限縮 `tier` 為 `base` 或 `low`。
  2. **Qdrant 活性斷呆**：在啟動任何批次呼叫腳本前，必須主動驗證 Qdrant 快取服務的可用性。若離線，應主動報錯並中斷任務，絕不可在無快取狀態下裸奔大批次請求。
  3. **逾時防禦匹配**：大批次任務的 HTTP timeout 設定必須大於 Server 處理時間（建議 180s~300s），並使用原子性寫入（暫存檔寫入後替換）來保護 local JSON 快取檔案的完整性。
