# 📖 iPAS AI應用規劃師檢定系統術語字典 (Glossary)

本文件定義 `iPAS_AI_exam` 專案所使用的核心術語，以確保資料結構、變數名稱與 UI 設計具有一致的對齊標準。

---

## 🗂️ 1. 考試科目定義 (Subjects)

| 術語 (中文) | 術語 (英文) | 變數代碼 | 說明 |
| :--- | :--- | :--- | :--- |
| 人工智慧基礎概論 | Artificial Intelligence Fundamentals | `Subject_AI_Fundamentals` | 科目一，初階考科。 |
| 生成式AI應用與規劃 | Generative AI Application and Planning | `Subject_Generative_AI` | 科目二，初階考科。 |
| 人工智慧技術應用與規劃 | Artificial Intelligence Technology Application and Planning | `Subject_AI_Tech_App` | 科目一，中階考科。 |
| 大數據處理分析與應用 | Big Data Processing, Analysis and Application | `Subject_BigData_Analysis` | 科目二，中階考科。 |
| 機器學習技術與應用 | Machine Learning Technology and Application | `Subject_MachineLearning_App` | 科目三，中階考科。 |

---

## 📄 2. 題目與試題模型 (Question Model)

| 術語 (中文) | 術語 (英文) | 變數代碼 | 說明 |
| :--- | :--- | :--- | :--- |
| 題庫 / 試題集 | Question Pool | `questionPool` | 系統內含的所有題目集合。 |
| 試題 | Question | `question` | 單一選擇題物件。 |
| 題號 | Question Number | `questionNo` | 該科目的試題序號。 |
| 題目描述 | Question Text | `questionText` | 題目主體文字。 |
| 選項 | Options / Choices | `options` | 該題目的所有選擇答案（通常為 A, B, C, D）。 |
| 正確答案 | Correct Answer | `correctAnswer` | 該題的標準答案（A, B, C, D）。 |
| 解析 | Explanation | `explanation` | 題目詳細說明與答題思路。 |
| 考點標籤 | Concept Tag | `tags` | 用於標記題目所屬的子知識點（例如：機率、神經網路、Prompt 語意）。 |
| 來源卷期 | Question Source | `source` | 該題目出自哪一年哪一梯次的考試（例如：`115-1`）。 |

---

## 👥 3. 學習與答題紀錄 (User Progress & Stats)

| 術語 (中文) | 術語 (英文) | 變數代碼 | 說明 |
| :--- | :--- | :--- | :--- |
| 使用者答題紀錄 | User Attempt | `userAttempt` | 記錄使用者對單一題目的作答歷史。 |
| 使用者選擇答案 | Selected Answer | `selectedAnswer` | 使用者作答時選擇的答案（A, B, C, D）。 |
| 作答時間 | Attempt Time | `attemptTime` | 使用者回答此題目的時間戳記。 |
| 答題狀態 | Attempt Status | `status` | 答題結果，可為「正答 (`correct`)」或「誤答 (`incorrect`)」。 |
| 答對率 | Accuracy Rate | `accuracyRate` | 使用者在該考科、考點或特定考卷的答對百分比。 |
| 錯題本 | Error Book | `errorBook` | 專門收集使用者答錯題目，供重複溫習的模組。 |
| 模擬考 | Mock Exam | `mockExam` | 模擬正式考卷限時答題的模組。 |

---

## 🤖 4. AI 輔助與外部連線 (AI Assistant & External Integration)

| 術語 (中文) | 術語 (英文) | 變數代碼 | 說明 |
| :--- | :--- | :--- | :--- |
| AI解題助手 | AI Assistant | `aiAssistant` | 呼叫 Gemini API 針對錯題或不懂題目進行解說。 |
| Google 試算表同步 | Google Sheets Synchronization | `sheetsSync` | 將試算表作為資料庫/題庫，進行題目與答題紀錄的存取。 |
| 標籤熱度圖 | Tag Heatmap | `tagHeatmap` | 統計錯題與高頻考點的熱度分布。 |
