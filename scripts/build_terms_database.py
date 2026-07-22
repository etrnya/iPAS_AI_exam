import json
import re
import os
import sys

# 防範 Windows CP950 控制台 Emoji 亂碼
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# 完整擴充版核心專有名詞定義庫 (60+ 核心考點)
BASE_TERMS = [
    # ===== 1. 生成式 AI & 大語言模型 (LLM) =====
    {
        "id": "term_transformer",
        "term": "Transformer",
        "termZh": "變形金剛架構 / 自注意力網絡",
        "category": "生成式 AI & LLM",
        "keywords": ["Transformer", "自注意力", "Self-Attention", "注意力機制"],
        "definition": "Google 於 2017 年提出的深度學習架構，完全拋棄傳統 RNN 遞迴結構，基於自注意力機制 (Self-Attention) 實現長距離語境捕捉與高度平行化訓練，是 GPT、BERT 等大模型的核心基礎。",
        "keyPoints": "1. 解決 RNN 難以平行計算與長期記憶衰減痛點；2. 由 Encoder 與 Decoder 組成；3. 自注意力可同時計算序列中任意兩詞的相關度。"
    },
    {
        "id": "term_self_attention",
        "term": "Self-Attention",
        "termZh": "自注意力機制",
        "category": "生成式 AI & LLM",
        "keywords": ["自注意力", "Self-Attention", "Query", "Key", "Value"],
        "definition": "Transformer 的核心演算法，計算輸入序列中每個詞相對於所有其他詞的相關性權重（Query, Key, Value 矩陣），打破距離限制以精確捕捉前後文語意關係。",
        "keyPoints": "1. 核心公式：Softmax(QK^T / sqrt(d_k))V；2. 多頭注意力 (Multi-Head Attention) 允許模型同時關注不同位置與語意面向。"
    },
    {
        "id": "term_gpt",
        "term": "GPT",
        "termZh": "生成式預訓練變形器",
        "category": "生成式 AI & LLM",
        "keywords": ["GPT", "Generative Pre-trained", "Decoder-Only", "自回歸"],
        "definition": "OpenAI 研發的自回歸 (Autoregressive) 語言模型，使用 Transformer Decoder 結構，根據前文文字逐字預測下一個最可能出現的詞，擅長文本生成與對話交流。",
        "keyPoints": "1. 自回歸 (Autoregressive)：從左到右單向文字生成；2. 預訓練 (Pre-train) + 微調 (Fine-tune) / RLHF 對齊。"
    },
    {
        "id": "term_rag",
        "term": "RAG",
        "termZh": "檢索增強生成",
        "category": "生成式 AI & LLM",
        "keywords": ["RAG", "Retrieval-Augmented Generation", "檢索增強", "向量資料庫", "知識庫"],
        "definition": "一種結合檢索系統 (Retrieval) 與大語言模型 (Generation) 的架構。在回答前先從外部知識庫/向量庫檢索相關文件提供給 LLM 作為脈絡，大幅降低幻覺並保持資料實時性。",
        "keyPoints": "1. 解決 LLM 幻覺 (Hallucination) 與知識過期問題；2. 無需重訓模型即可即時更新企業內部私有知識。"
    },
    {
        "id": "term_lora",
        "term": "LoRA / QLoRA",
        "termZh": "低秩適應微調技術",
        "category": "生成式 AI & LLM",
        "keywords": ["LoRA", "Low-Rank Adaptation", "微調", "PEFT", "QLoRA"],
        "definition": "一種高效能參數微調 (PEFT) 方法。凍結原模型巨大權重，僅插入少量可訓練的低秩分解矩陣 (Low-Rank Matrices)，以極少的算力與顯存成本實現模型領域客製化。",
        "keyPoints": "1. 可節省 90% 以上顯存與訓練成本；2. 權重檔極小，可動態掛載與切換。"
    },
    {
        "id": "term_prompt_engineering",
        "term": "Prompt Engineering",
        "termZh": "提示詞工程",
        "category": "生成式 AI & LLM",
        "keywords": ["Prompt", "提示詞", "Few-shot", "Chain-of-Thought", "CoT", "Zero-shot"],
        "definition": "透過精心設計輸入給 LLM 的指令、範例（Few-shot）與思考結構（Chain-of-Thought），引導 AI 產出更精確、結構化與高品質回應的技巧與方法論。",
        "keyPoints": "1. Zero-shot (零樣本) vs Few-shot (少樣本)；2. Chain-of-Thought (思維鏈)：引導模型『一步步思考』提升邏輯題準確率。"
    },
    {
        "id": "term_chain_of_thought",
        "term": "Chain-of-Thought (CoT)",
        "termZh": "思維鏈提示",
        "category": "生成式 AI & LLM",
        "keywords": ["Chain-of-Thought", "CoT", "思維鏈", "一步步思考"],
        "definition": "提示詞工程的核心技術，透過引導 LLM 在輸出最終答案之前，先生成中間的推理步驟（例如『請一步步思考』），顯著提升模型在數學、邏輯與複雜推斷任務上的準確度。",
        "keyPoints": "1. 強迫模型將複雜問題拆解為多個簡單子步驟；2. 可結合 Few-shot 在範例中展示推理過程。"
    },
    {
        "id": "term_fine_tuning",
        "term": "Fine-Tuning (SFT)",
        "termZh": "監督式微調",
        "category": "生成式 AI & LLM",
        "keywords": ["Fine-Tuning", "微調", "SFT", "Supervised Fine-Tuning"],
        "definition": "在已經經過大規模預訓練 (Pre-training) 的通用基礎模型上，使用特定領域的高品質標註資料進行二次訓練，使模型適應特定任務、格式或專業用語。",
        "keyPoints": "1. Pre-training 賦予模型通用知識，Fine-Tuning 賦予模型專屬技能；2. 包含 SFT 與 RLHF。"
    },
    {
        "id": "term_rlhf",
        "term": "RLHF",
        "termZh": "基於人類回饋的強化學習",
        "category": "生成式 AI & LLM",
        "keywords": ["RLHF", "Reinforcement Learning from Human Feedback", "人類回饋", "模型對齊", "Alignment"],
        "definition": "結合人類偏好標註與 PPO 強化學習演算法，訓練獎勵模型 (Reward Model) 來引導 LLM 的回答更符合人類的價值觀、安全性與指令遵循能力 (Alignment)。",
        "keyPoints": "1. 讓 AI 回答更具備有益性 (Helpful)、誠實性 (Honest) 與無害性 (Harmless)；2. ChatGPT 成功的核心要素之一。"
    },
    {
        "id": "term_hallucination",
        "term": "Hallucination",
        "termZh": "模型幻覺",
        "category": "生成式 AI & LLM",
        "keywords": ["Hallucination", "幻覺", "一本正經胡說八道"],
        "definition": "大語言模型在生成回應時，產出表面語氣流暢自然，但內容完全不符合事實、邏輯矛盾或虛構出處的現象。",
        "keyPoints": "1. 成因：訓練資料雜訊、概率預測機制；2. 減緩方法：RAG、Prompt Constraint、Self-Consistency、降低 Temperature。"
    },
    {
        "id": "term_temperature_top_p",
        "term": "Temperature & Top-P / Top-K",
        "termZh": "模型採樣參數 (溫度與機率過濾)",
        "category": "生成式 AI & LLM",
        "keywords": ["Temperature", "Top-P", "Top-K", "採樣", "溫度"],
        "definition": "控制 LLM 生成文字隨機度與創造力的參數。Temperature 越高回答越具創意與隨機性，越低回答越確定與保守；Top-P (Nucleus Sampling) 則是控制考量的累積機率門檻。",
        "keyPoints": "1. 嚴謹任務 (程式碼、數學) 設低 Temperature (如 0.0~0.2)；2. 創意寫作設高 Temperature (如 0.7~1.0)。"
    },
    {
        "id": "term_gan",
        "term": "GAN",
        "termZh": "生成對抗網路",
        "category": "生成式 AI & LLM",
        "keywords": ["GAN", "Generative Adversarial Network", "生成器", "鑑別器"],
        "definition": "由生成器 (Generator) 與鑑別器 (Discriminator) 組成的對抗式深度學習架構。生成器努力造假，鑑別器努力驗真，兩者在零和博弈中共同進步，常用於高擬真圖像生成。",
        "keyPoints": "1. 生成器 vs 鑑別器；2. 訓練難點：模式崩塌 (Mode Collapse) 與訓練不穩定。"
    },
    {
        "id": "term_diffusion",
        "term": "Diffusion Model",
        "termZh": "擴散模型",
        "category": "生成式 AI & LLM",
        "keywords": ["Diffusion", "擴散模型", "Stable Diffusion", "去噪", "DDPM"],
        "definition": "現代主流圖像生成模型（如 Midjourney, Stable Diffusion）。透過在圖像中逐步加入高斯雜訊（前向過程），訓練模型學習將雜訊逐步去噪還原出清晰圖片（逆向過程）。",
        "keyPoints": "1. 訓練穩定度高於 GAN；2. 結合 Text Encoder 可實現高精度文本生成圖像 (Text-to-Image)。"
    },
    {
        "id": "term_multimodal",
        "term": "Multimodal AI",
        "termZh": "多模態人工智慧",
        "category": "生成式 AI & LLM",
        "keywords": ["Multimodal", "多模態", "GPT-4o", "Gemini Pro Vision", "CLIP"],
        "definition": "能夠同時理解、處理與生成多種資料型態（如文字、圖像、語音、影片）的 AI 系統，打破單一模態限制（如 CLIP 將圖像與文字投影至統一向量空間）。",
        "keyPoints": "1. 典型代表：GPT-4o, Gemini 1.5 Pro, CLIP；2. 實現視覺問答 (VQA) 與多模態檢索。"
    },
    {
        "id": "term_agent",
        "term": "AI Agent",
        "termZh": "自主 AI 代理人",
        "category": "生成式 AI & LLM",
        "keywords": ["Agent", "代理人", "Tool Use", "規劃", "記憶"],
        "definition": "具備目標導向、工具使用 (Tool Use)、記憶系統與規劃能力的自主 AI 系統。能將複雜任務拆解，主動呼叫 API 或執行程式碼以達成指定目標。",
        "keyPoints": "1. 四大核心：感知 (Perception)、規劃 (Planning)、記憶 (Memory) 與工具執行 (Action)；2. 典型代表：AutoGPT, ReAct Pattern。"
    },

    # ===== 2. 機器學習基礎與特徵工程 =====
    {
        "id": "term_overfitting",
        "term": "Overfitting",
        "termZh": "過擬合 / 過度學習",
        "category": "機器學習基礎",
        "keywords": ["Overfitting", "過擬合", "過度擬合", "泛化能力", "Regularization"],
        "definition": "模型在訓練資料上記錄了過多的噪音或細節，導致訓練集表現極佳（低誤差），但在未見過的測試資料集上表現陡降（高誤差，泛化能力差）的現象。",
        "keyPoints": "1. 解決方法：增加數據、正規化 (L1/L2)、Dropout、早停法 (Early Stopping)、降低模型複雜度。"
    },
    {
        "id": "term_underfitting",
        "term": "Underfitting",
        "termZh": "欠擬合 / 學習不足",
        "category": "機器學習基礎",
        "keywords": ["Underfitting", "欠擬合", "模型太簡單"],
        "definition": "模型複雜度太低或訓練時間不足，無法捕捉訓練資料中的基本規律與趨勢，導致訓練集與測試集表現皆不佳的現象。",
        "keyPoints": "1. 解決方法：增加模型複雜度、提取更多特徵、減少正規化強度。"
    },
    {
        "id": "term_bias_variance",
        "term": "Bias-Variance Tradeoff",
        "termZh": "偏差與方差權衡",
        "category": "機器學習基礎",
        "keywords": ["Bias", "Variance", "偏差", "方差", "權衡"],
        "definition": "機器學習模型總誤差的拆解。高偏差 (High Bias) 導致欠擬合 (Underfitting)，高方差 (High Variance) 導致過擬合 (Overfitting)，機器學習目標是尋找最佳平衡點。",
        "keyPoints": "1. Total Error = Bias^2 + Variance + Irreducible Error；2. 模型複雜度提高會降低 Bias 但提高 Variance。"
    },
    {
        "id": "term_regularization",
        "term": "Regularization (L1/L2)",
        "termZh": "正規化技術 (Lasso & Ridge)",
        "category": "機器學習基礎",
        "keywords": ["Regularization", "L1", "L2", "Lasso", "Ridge", "正規化"],
        "definition": "在損失函數中加入參數權重的懲罰項，用以限制模型參數大小，防止過擬合。L1 正規化 (Lasso) 會產生稀疏解以進行特徵選擇；L2 正規化 (Ridge) 會平滑縮減參數權重。",
        "keyPoints": "1. L1 (Lasso)：權重絕對值和，可將不重要特徵權重降為0；2. L2 (Ridge)：權重平方和，防止權重過大。"
    },
    {
        "id": "term_confusion_matrix",
        "term": "Confusion Matrix",
        "termZh": "混淆矩陣",
        "category": "機器學習基礎",
        "keywords": ["Confusion Matrix", "混淆矩陣", "TP", "TN", "FP", "FN"],
        "definition": "評估分類模型表現的矩陣表格。將真實類別與模型預測類別進行比對，拆解為 TP (真陽)、TN (真陰)、FP (偽陽/第一型錯誤)、FN (偽陰/第二型錯誤)。",
        "keyPoints": "1. 基礎指標來源；2. 醫療診斷特別重視降低 FN (偽陰性)，防詐欺特別重視降低 FP (偽陽性)。"
    },
    {
        "id": "term_precision_recall_f1",
        "term": "Precision, Recall & F1-Score",
        "termZh": "精確率、召回率與 F1 指標",
        "category": "機器學習基礎",
        "keywords": ["Precision", "Recall", "F1", "精率", "召回率", "F1-Score"],
        "definition": "分類模型的核效能指標。Precision (TP/(TP+FP)) 衡量『猜對的比例』；Recall (TP/(TP+FN)) 衡量『抓出的比例』；F1-Score 為兩者的調和平均數 (Harmonic Mean)。",
        "keyPoints": "1. 類別不平衡 (Class Imbalance) 資料時，F1-Score 比 Accuracy 更能反映真實效能。"
    },
    {
        "id": "term_roc_auc",
        "term": "ROC Curve & AUC",
        "termZh": "受試者工作特徵曲線與 AUC 面積",
        "category": "機器學習基礎",
        "keywords": ["ROC", "AUC", "ROC-AUC", "True Positive Rate", "False Positive Rate"],
        "definition": "ROC 曲線以假陽性率 (FPR) 為橫軸、真陽性率 (TPR) 為縱軸繪製；AUC (Area Under Curve) 為曲線下的面積，AUC 越接近 1 代表二元分類器能力越優異。",
        "keyPoints": "1. AUC = 0.5 代表隨機猜測；2. 不受門檻 (Threshold) 改變影響，是評估整體排序能力的好指標。"
    },
    {
        "id": "term_cross_validation",
        "term": "Cross-Validation (K-Fold)",
        "termZh": "K 折交叉驗證",
        "category": "機器學習基礎",
        "keywords": ["Cross-Validation", "K-Fold", "交叉驗證", "驗證集"],
        "definition": "一種模型評估技術。將訓練資料平均分為 K 個子集 (Folds)，輪流用其中 1 個作為驗證集、其餘 K-1 個作為訓練集，重複 K 次取平均表現，以防止評估偏誤。",
        "keyPoints": "1. 防止特定資料切割帶來的偏差；2. 特別適用於小樣本資料集的效能評估。"
    },
    {
        "id": "term_decision_tree_rf",
        "term": "Decision Tree & Random Forest",
        "termZh": "決策樹與隨機森林",
        "category": "機器學習基礎",
        "keywords": ["Decision Tree", "Random Forest", "決策樹", "隨機森林", "Gini", "Information Gain"],
        "definition": "決策樹透過資訊增益 (Information Gain) 或吉尼不純度 (Gini Impurity) 進行節點切割；隨機森林則採用 Bagging (集成學習) 組合多棵決策樹，大幅降低單一樹的過擬合風險。",
        "keyPoints": "1. 隨機森林具備高度抗過擬合能力與特徵重要性評估功能；2. 無需對特徵進行標準化。"
    },
    {
        "id": "term_xgboost",
        "term": "XGBoost / LightGBM",
        "termZh": "梯度提升樹演算法",
        "category": "機器學習基礎",
        "keywords": ["XGBoost", "LightGBM", "Gradient Boosting", "GBDT", "Boosting"],
        "definition": "極度高效的 Boosting 集成學習演算法。後一棵樹專注於修正前面所有樹產出的殘差 (Residuals)，在 Kaggle 等結構化資料競賽中極具統治力。",
        "keyPoints": "1. Boosting：順序串行訓練；2. 內建缺失值處理與正規化懲罰項。"
    },
    {
        "id": "term_svm",
        "term": "SVM (Support Vector Machine)",
        "termZh": "支援向量機",
        "category": "機器學習基礎",
        "keywords": ["SVM", "Support Vector Machine", "超平面", "Kernel Trick", "核技巧"],
        "definition": "尋找能將不同類別分開且間隔 (Margin) 最大化的最佳決策超平面。透過『核技巧 (Kernel Trick)』可將低維不可分的資料投影至高維空間進行線性分割。",
        "keyPoints": "1. 對邊界上的支援向量 (Support Vectors) 極度敏感；2. 常用核函數：RBF, Polynomial, Linear。"
    },
    {
        "id": "term_pca",
        "term": "PCA",
        "termZh": "主成分分析 (非監督降維)",
        "category": "機器學習基礎",
        "keywords": ["PCA", "Principal Component Analysis", "降維", "主成分分析", "正交"],
        "definition": "一種經典的非監督式線性降維技術。透過特徵分解找出數據變異數 (Variance) 最大方向的正交軸（主成分），將高維資料投影至低維空間並保留最大資訊量。",
        "keyPoints": "1. 常用於資料視覺化、特徵降維與消除多元共線性；2. 主成分彼此互相正交 (無相關)。"
    },
    {
        "id": "term_one_hot",
        "term": "One-Hot Encoding vs Label Encoding",
        "termZh": "獨熱編碼與標籤編碼",
        "category": "機器學習基礎",
        "keywords": ["One-Hot", "Label Encoding", "獨熱編碼", "標籤編碼", "類別變數"],
        "definition": "將類別型特徵 (Categorical Data) 轉換成數值型特徵的方法。無順序大小關係選 One-Hot Encoding（展開為0/1二元欄位）；有等級大小關係（如低/中/高）選 Label Encoding。",
        "keyPoints": "1. One-Hot 編碼若類別過多會導致高維稀疏矩陣 (Sparsity) 痛點。"
    },
    {
        "id": "term_normalization",
        "term": "Normalization vs Standardization",
        "termZh": "最小最大化縮放與標準化",
        "category": "機器學習基礎",
        "keywords": ["Normalization", "Standardization", "Min-Max", "Z-Score", "特徵縮放"],
        "definition": "特徵縮放 (Feature Scaling) 技術。Normalization (Min-Max) 將數據壓縮至 [0, 1] 區間；Standardization (Z-Score) 將數據轉為均值為0、標準差為1 的正態分佈。",
        "keyPoints": "1. 梯度下降算法 (如 SVM, KNN, 神經網路) 對特徵縮放極度敏感；樹狀模型則不受影響。"
    },

    # ===== 3. 自然語言處理 (NLP) & 語音 =====
    {
        "id": "term_bert",
        "term": "BERT",
        "termZh": "雙向 Transformer 編碼器表示法",
        "category": "自然語言處理 (NLP)",
        "keywords": ["BERT", "Bidirectional Encoder", "MLM", "NSP"],
        "definition": "Google 提出的雙向語言模型，採用 Transformer Encoder 結構，透過『遮罩語言模型 (MLM)』與『下一句預測 (NSP)』進行無監督預訓練，擅長文章理解、分類與檢索。",
        "keyPoints": "1. 雙向 (Bidirectional)：一口氣看完整個句子前後文；2. MLM (遮罩語言模型)：隨機遮蓋 15% 詞彙進行填空練習。"
    },
    {
        "id": "term_embedding",
        "term": "Word Embedding",
        "termZh": "詞向量 / 嵌入向量",
        "category": "自然語言處理 (NLP)",
        "keywords": ["Embedding", "詞向量", "Vector", "Word2Vec", "GloVe", "Cos Similarity"],
        "definition": "將文字高維稀疏符號轉換成低維稠密向量 (Dense Vector) 的技術。語意相近的詞彙在向量空間中的距離（如餘弦相似度）會彼此接近。",
        "keyPoints": "1. 典型代表：Word2Vec, GloVe, OpenAI Text-Embedding；2. 支援向量運算 (如: 國王 - 男人 + 女人 = 女王)。"
    },
    {
        "id": "term_tokenizer",
        "term": "Tokenizer & BPE",
        "termZh": "分詞器與位元對編碼",
        "category": "自然語言處理 (NLP)",
        "keywords": ["Tokenizer", "BPE", "Byte Pair Encoding", "分詞", "Subword"],
        "definition": "將原始文本切割成模型可理解之最小 token 單位的文字處理器。BPE (Byte Pair Encoding) 為主流子詞 (Subword) 分詞演算法，平衡了詞彙庫大小與未登錄詞 (OOV) 問題。",
        "keyPoints": "1. 中文通常採字級、詞級或 BPE 分詞；2. Token 數量直接影響模型 Context 長度與 API 計費。"
    },
    {
        "id": "term_sentiment_analysis",
        "term": "Sentiment Analysis",
        "termZh": "情感分析",
        "category": "自然語言處理 (NLP)",
        "keywords": ["Sentiment Analysis", "情感分析", "情緒分類", "情緒溫度計"],
        "definition": "自然語言處理中的典型文本分類任務，自動分析顧客留言或社群貼文中的情緒傾向（正面、負面或中立）。",
        "keyPoints": "1. 就像『情緒溫度計』，專門用於滿意度追蹤與公關輿情監控。"
    },
    {
        "id": "term_ner",
        "term": "NER (Named Entity Recognition)",
        "termZh": "命名實體識別",
        "category": "自然語言處理 (NLP)",
        "keywords": ["NER", "Named Entity Recognition", "命名實體", "實體識別"],
        "definition": "從自然語言文本中自動識別出特定領域實體（如人名、地名、機構名、日期、金額、產品名）的 NLP 技術。",
        "keyPoints": "1. 資訊提取 (Information Extraction) 的核心基礎。"
    },

    # ===== 4. 電腦視覺 (CV) & 深度學習 =====
    {
        "id": "term_cnn",
        "term": "CNN",
        "termZh": "卷積神經網絡",
        "category": "電腦視覺 (CV)",
        "keywords": ["CNN", "Convolutional Neural Network", "卷積", "池化", "Pooling"],
        "definition": "專為圖像與空間資料設計的深度神經網路，透過卷積核 (Kernel) 提取局部空間特徵（如邊緣、紋理），並經由池化層 (Pooling) 降維與維持平移不變性。",
        "keyPoints": "1. 擅長圖像分類、物件偵測、語意分割；2. 權重共享 (Weight Sharing) 大幅減少參數量。"
    },
    {
        "id": "term_yolo",
        "term": "Object Detection & YOLO",
        "termZh": "物件偵測與 YOLO 演算法",
        "category": "電腦視覺 (CV)",
        "keywords": ["Object Detection", "YOLO", "物件偵測", "Bounding Box", "錨框"],
        "definition": "物件偵測不僅要分類圖像內容，還要標出目標邊界框 (Bounding Box)。YOLO (You Only Look Once) 將其轉為單次迴歸問題，實現極致的實時 (Real-time) 偵測速度。",
        "keyPoints": "1. 分類 (Classification) + 定位 (Localization)；2. YOLO 為 Single-Stage 經典代表。"
    },
    {
        "id": "term_rnn_lstm",
        "term": "RNN / LSTM / GRU",
        "termZh": "循環神經網路與長短期記憶網絡",
        "category": "深度學習基礎",
        "keywords": ["RNN", "LSTM", "GRU", "循環神經網絡", "梯度消失"],
        "definition": "專門處理序列資料的神經網絡。LSTM 透過遺忘門 (Forget Gate)、輸入門、輸出門解決傳統 RNN 的梯度消失 (Vanishing Gradient) 與爆炸問題。",
        "keyPoints": "1. 具備時間維度遞迴記憶；2. 缺點：無法有效平行化計算。"
    },
    {
        "id": "term_activation_functions",
        "term": "Activation Functions (ReLU, Softmax)",
        "termZh": "激勵函數 (ReLU, Softmax, Sigmoid)",
        "category": "深度學習基礎",
        "keywords": ["Activation", "激勵函數", "ReLU", "Softmax", "Sigmoid", "GELU"],
        "definition": "為神經網路引入非線性能力 (Non-linearity) 的函數。ReLU 解決飽和梯度消失問題；Softmax 將輸出轉為總和為 1 的機率分佈（用於多分類）。",
        "keyPoints": "1. 沒有激勵函數，多層神經網路只等同於單層線性組合。"
    },
    {
        "id": "term_optimizers",
        "term": "Optimizers (Adam, SGD, Learning Rate)",
        "termZh": "優化器與學習率 (Adam & SGD)",
        "category": "深度學習基礎",
        "keywords": ["Optimizer", "Adam", "SGD", "Learning Rate", "學習率", "梯度下降"],
        "definition": "透過計算損失函數相對於參數的梯度，更新神經網路權重的演算法。Adam 結合動量 (Momentum) 與自適應學習率 (RMSProp)，為當前深度學習預設優化器。",
        "keyPoints": "1. 學習率過大會導致無法收斂或震盪，過小會導致訓練速度極慢。"
    },
    {
        "id": "term_loss_functions",
        "term": "Loss Functions (Cross-Entropy, MSE)",
        "termZh": "損失函數 (交叉熵與均方誤差)",
        "category": "深度學習基礎",
        "keywords": ["Loss Function", "損失函數", "Cross-Entropy", "MSE", "交叉熵"],
        "definition": "衡量模型預測值與真實標籤之間差距的目標函數。分類問題預設使用交叉熵 (Cross-Entropy Loss)，迴歸問題預設使用均方誤差 (MSE)。",
        "keyPoints": "1. 模型訓練的本質就是最小化損失函數 (Loss Minimum)。"
    },

    # ===== 5. AI 倫理、法規與數據治理 =====
    {
        "id": "term_ai_act",
        "term": "EU AI Act & 台灣 AI 基本法",
        "termZh": "人工智慧倫理與風險分級法規",
        "category": "AI 倫理與法規",
        "keywords": ["基本法", "AI Act", "風險等級", "不可接受風險", "高風險", "法規"],
        "definition": "規範人工智慧開發與應用的法律框架（如歐盟 EU AI Act 或台灣 AI 基本法草案），將 AI 應用按危害程度分為不可接受風險、高風險、有限風險與低風險進行管理。",
        "keyPoints": "1. 不可接受風險 (如社交信用評分) 嚴格禁止；2. 高風險 (如醫療診斷、招聘篩選) 需通過嚴格審查與透明度稽核。"
    },
    {
        "id": "term_de_identification",
        "term": "De-identification & Anonymization",
        "termZh": "資料去識別化與匿名化",
        "category": "AI 倫理與法規",
        "keywords": ["去識別化", "匿名化", "個資", "PDPA", "隱私"],
        "definition": "保護個人資料隱私的資料處理技術。去識別化透過遮蔽、雜湊、區間化等方式使資料無法直接連結個人；匿名化則達到無法還原的程度。",
        "keyPoints": "1. 醫療、金融 AI 資料集訓練前的法定強制步驟。"
    },
    {
        "id": "term_explainable_ai",
        "term": "Explainable AI (XAI)",
        "termZh": "可解釋性人工智慧 (SHAP & LIME)",
        "category": "AI 倫理與法規",
        "keywords": ["Explainable AI", "XAI", "可解釋性", "黑盒子", "SHAP", "LIME"],
        "definition": "旨在打破深度學習『黑盒子 (Black Box)』疑慮的技術。透過 SHAP 或 LIME 等方法分析每個特徵對 AI 最終決策的貢獻度與重要性。",
        "keyPoints": "1. 金融核貸、醫療診斷與司法判定領域對 XAI 有極高強制要求。"
    },
    {
        "id": "term_algorithmic_bias",
        "term": "Algorithmic Bias & Fairness",
        "termZh": "演算法偏誤與公平性",
        "category": "AI 倫理與法規",
        "keywords": ["偏誤", "Bias", "歧視", "公平性", "Fairness"],
        "definition": "當訓練數據中包含歷史偏見、次抽樣偏差或不平衡代表性時，導致 AI 模型產出對特定性別、種族或族群具歧視性或不公正決策的現象。",
        "keyPoints": "1. Garbage in, Garbage out；2. 需在數據收集與模型審核階段進行公平性稽核 (Fairness Audit)。"
    },
    {
        "id": "term_data_governance",
        "term": "Data Governance & Lineage",
        "termZh": "資料治理與數據血統",
        "category": "AI 倫理與法規",
        "keywords": ["資料治理", "Data Governance", "血統", "Lineage", "品質"],
        "definition": "企業對資料資產的安全性、完整性、可可用性與合規性進行全生命週期管理的框架。數據血統 (Data Lineage) 則記錄數據從來源到特徵工程的流向軌跡。",
        "keyPoints": "1. 確保 AI 模型輸入資料的高品質與可審計性 (Auditability)。"
    }
]

def build_terms_database():
    questions_file = "questions.json"
    output_file = "terms.json"
    
    if not os.path.exists(questions_file):
        print(f"Error: {questions_file} not found.")
        return

    with open(questions_file, "r", encoding="utf-8") as f:
        questions = json.load(f)

    print(f"Total Questions loaded: {len(questions)}")

    terms_data = []

    for item in BASE_TERMS:
        matched_qids = []
        kw_patterns = item["keywords"]

        for q in questions:
            qid = q.get("questionId")
            qtext = q.get("questionText", "")
            exp = q.get("explanation", "")
            tags = q.get("tags", "")

            full_content = f"{qtext} {exp} {tags}"

            # 檢查關鍵字是否出現在題目、解析或標籤中
            is_match = False
            for kw in kw_patterns:
                if re.search(r'\b' + re.escape(kw) + r'\b', full_content, re.IGNORECASE) or kw in full_content:
                    is_match = True
                    break

            if is_match:
                matched_qids.append({
                    "questionId": qid,
                    "questionNo": q.get("questionNo"),
                    "source": q.get("source", ""),
                    "questionText": qtext[:60] + "..." if len(qtext) > 60 else qtext
                })

        term_entry = {
            "id": item["id"],
            "term": item["term"],
            "termZh": item["termZh"],
            "category": item["category"],
            "definition": item["definition"],
            "keyPoints": item["keyPoints"],
            "relatedQuestionsCount": len(matched_qids),
            "relatedQuestions": matched_qids
        }
        terms_data.append(term_entry)
        print(f"[{item['category']}] {item['term']} ({item['termZh']}) -> {len(matched_qids)} matched questions.")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(terms_data, f, ensure_ascii=False, indent=2)

    print(f"\n✨ Successfully generated {output_file} with {len(terms_data)} comprehensive terms!")

if __name__ == "__main__":
    build_terms_database()
