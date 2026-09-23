# 🧠 iPAS AI應用規劃師能力鑑定（初階/中級）衝刺平台

iPAS AI應用規劃師能力鑑定衝刺平台是一套為準備經濟部 **iPAS AI應用規劃師（初階/中級）** 鑑定所設計的智慧化複習系統。整合了歷屆 700 題完整考古題（初階 400 題 + 中級 300 題）、自動化弱點考點統計、錯題本機制，以及**受李宏毅老師學理思維啟發**的 AI 詳解助手，助您高分通過考試！

👉 **GitHub 儲存庫**：[https://github.com/etrnya/iPAS_AI_exam](https://github.com/etrnya/iPAS_AI_exam)

---

## 🌟 核心功能特色

*   🎯 **歷屆試題練習**：全量收錄 700 題完整公告試題（初階 400 題：114年第四梯次、115年第一/二/三次；中級 300 題：114年第二梯次、115年第一次），支援雙級別切換與即時正誤回饋。
*   ⏱️ **50題計時模擬考**：模擬真實考試，從科目一、科目二隨機抽取 50 題，限制 60 分鐘答題並自動計算分數與交卷。
*   📕 **個人錯題本**：答錯的題目會自動記錄，答對後自動移出，方便考生針對薄弱環節重複演練。
*   🔥 **考點弱點熱度圖 (Tag Heatmap)**：系統根據題目自動匹配 5 大核心考點，統計您的錯題分布，當某考點錯超過 3 次將觸發紅色高頻警告，精準指出您的學習盲區。
*   🤖 **AI 詳解助手 (Gemini API 整合)**：在練習或看錯題時，可點擊「AI 詳解」，呼叫 Gemini 進行一鍵解析。
*   🔄 **雲端備份同步 (Google Sheets & GAS)**：不需搭建複雜後端，直接串接 Google 試算表，實現作答紀錄的雲端備份與多裝置同步。

---

## 🤖 AI 詳解助手與著作權聲明 (Attribution)

本系統的「AI 詳解助手」解題 Prompt 架構與教學思考邏輯，深度受益於開源社群專案：
*   **啟發專案**：**[李宏毅.skill (voidful/hung-yi-lee-skill)](https://github.com/voidful/hung-yi-lee-skill)**
*   **Fork 倉庫**：[etrnya/hung-yi-lee-skill](https://github.com/etrnya/hung-yi-lee-skill)

### 著作權引用與說明：
1.  **知識框架蒸餾**：解題 Prompt 採用了上述開源專案中整理的「李宏毅教學 DNA」——即 **「直覺先行與概念拆解」**（不生硬拋出公式，而是用日常比喻如寶可夢拆解黑話，以「其實就是…而已」來還原原理）以及 **「引導思維 Genealogy」**（pose 問題、展示極限、再帶出解法）。
2.  **開源授權聲明**：本專案完全開源並僅作為非營利之個人學習用途。特此向原始專案作者 [voidful](https://github.com/voidful) 及其社群貢獻者，以及李宏毅老師本人表示最誠摯的謝意。

---

## 📂 專案目錄結構

```text
iPAS_AI_exam/
├── .agents/
│   └── AGENTS.md          # AI 助理開發與防防坑安全指南
├── docs/
│   ├── StudyGuide_Subject1.md  # 科目一：人工智慧基礎概論 衝刺筆記
│   └── StudyGuide_Subject2.md  # 科目二：生成式AI應用與規劃 衝刺筆記
├── gas/
│   └── Code.js            # Google Apps Script 試算表後端連線 API
├── iPAS/                  # 原始教材與試卷 PDF 檔 (法規、指引、考題)
├── iPAS_md/               # PDF 經轉換後的 Markdown 檔案
├── scripts/
│   ├── extract_pdf_text.py # PDF 轉 Markdown 提取工具
│   ├── parse_questions.py  # Markdown 考古題轉 JSON 結構化解析器
│   └── upload_to_gas.py    # 一鍵同步 700 題至 Google Sheets 腳本
├── GLOSSARY.md            # 專案術語字典定義
├── DEVELOPMENT_GUIDE.md   # 人類開發與配置指南
├── questions.json         # 700 題結構化（初階/中級）考古題數據庫
├── index.html             # 衝刺平台前端主頁
├── style.css              # 暗黑毛玻璃霓虹風格樣式表
├── app.js                 # 核心控制與 API 串接邏輯
└── README.md              # 本文件
```

---

## ⚙️ 快速開始與部署說明

### 1. 本地啟動
在專案根目錄下啟動一個簡易本機伺服器，即可開始使用衝刺平台：
```bash
python -m http.server 8000
```
於瀏覽器打開 `http://localhost:8000` 即可使用。

### 2. 前端 API 設定
打開網頁後，點選右上角的 **⚙️ 設定**：
-   **Gemini API Key**：填入您的 Gemini 金鑰（儲存於您的 LocalStorage，不經過任何第三方伺服器，保證安全）。
-   **Google Sheets GAS Web App URL**：依照 [DEVELOPMENT_GUIDE.md](file:///C:/Users/etrny/.gemini/antigravity/scratch/iPAS_AI_exam/DEVELOPMENT_GUIDE.md) 手冊部署好 Apps Script 後，填入連線 URL，即可開通雲端備份同步。

### 3. GitHub Pages 部署
1.  將本儲存庫推送到您的 GitHub：
    ```bash
    git init
    git remote add origin https://github.com/etrnya/iPAS_AI_exam.git
    git add .
    git commit -m "feat: 初始化 iPAS AI 應用規劃師衝刺平台與完整 300 題庫"
    git branch -M main
    git push -u origin main
    ```
2.  在 GitHub 儲存庫點選 `Settings` -> `Pages`，在 `Build and deployment` 的 `Source` 選擇 `Deploy from a branch` (選擇 `main` 分支與根目錄 `/`)，存檔。
3.  稍等 1-2 分鐘即可透過 `https://etrnya.github.io/iPAS_AI_exam/` 隨時隨地開啟您的刷題衝刺之旅！
