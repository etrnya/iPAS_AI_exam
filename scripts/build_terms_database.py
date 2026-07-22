import json
import re
import os

# 1. 核心專有名詞定義庫（預設高頻 AI/iPAS 考點名詞與定義）
BASE_TERMS = [
    {
        "id": "term_transformer",
        "term": "Transformer",
        "termZh": "變形金剛架構 / 自注意力神經網絡",
        "category": "生成式 AI & LLM",
        "keywords": ["Transformer", "自注意力", "Self-Attention", "注意力機制"],
        "definition": "由 Google 於 2017 年提出的深度學習架構，完全拋棄傳統 RNN 遞迴結構，基於自注意力機制 (Self-Attention) 實現長距離語境捕捉與高度平行化訓練，是 GPT、BERT 等大模型的核心基礎。",
        "keyPoints": "1. 解決 RNN 難以平行計算與長期記憶衰減痛點；2. 由 Encoder 與 Decoder 組成；3. 自注意力可同時計算序列中任意兩詞的相關度。"
    },
    {
        "id": "term_self_attention",
        "term": "Self-Attention",
        "termZh": "自注意力機制",
        "category": "生成式 AI & LLM",
        "keywords": ["自注意力", "Self-Attention", "Query", "Key", "Value"],
        "definition": "Transformer 的核心演算法，計算輸入序列中每個詞相對於所有其他詞的相關性權重（Query, Key, Value矩陣），打破距離限制以精確捕捉前後文語意。",
        "keyPoints": "1. 核心公式：Softmax(QK^T / sqrt(d_k))V；2. 多頭注意力 (Multi-Head) 允許模型同時關注不同位置與語意面向。"
    },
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
        "id": "term_gpt",
        "term": "GPT",
        "termZh": "生成式預訓練變形器",
        "category": "生成式 AI & LLM",
        "keywords": ["GPT", "Generative Pre-trained", "Decoder-Only", "自回歸"],
        "definition": "OpenAI 研發的自回歸 (Autoregressive) 語言模型，使用 Transformer Decoder 結構，根據前文文字逐字預測下一個最可能出現的詞，擅長文本生成與對話。",
        "keyPoints": "1. 自回歸 (Autoregressive)：從左到右單向文字生成；2. 預訓練 (Pre-train) + 微調 (Fine-tune) / RLHF 對齊。"
    },
    {
        "id": "term_rag",
        "term": "RAG",
        "termZh": "檢索增強生成",
        "category": "生成式 AI & LLM",
        "keywords": ["RAG", "Retrieval-Augmented Generation", "檢索增強", "向量資料庫", "知識庫"],
        "definition": "一種結合檢索系統 (Retrieval) 與大語言模型 (Generation) 的技術。在回答前先從外部知識庫/向量庫檢索相關文件，提供給 LLM 作為脈絡，大幅降低幻覺並保持資料實時性。",
        "keyPoints": "1. 解決 LLM 幻覺 (Hallucination) 與知識過期問題；2. 無需重訓模型即可更新企業內部知識。"
    },
    {
        "id": "term_lora",
        "term": "LoRA / QLoRA",
        "termZh": "低秩適應微調技術",
        "category": "生成式 AI & LLM",
        "keywords": ["LoRA", "Low-Rank Adaptation", "微調", "PEFT", "QLoRA"],
        "definition": "一種高效能參數微調 (PEFT) 方法。凍結原模型巨大權重，僅插入少量可訓練的低秩分解矩陣 (Low-Rank Matrices)，以極少的算力與記憶體成本實現模型領域客製化。",
        "keyPoints": "1. 可節省 90% 以上顯存與訓練成本；2. 權重可動態掛載與切換。"
    },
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
        "id": "term_prompt_engineering",
        "term": "Prompt Engineering",
        "termZh": "提示詞工程",
        "category": "生成式 AI & LLM",
        "keywords": ["Prompt", "提示詞", "Few-shot", "Chain-of-Thought", "CoT", "Zero-shot"],
        "definition": "透過精心設計輸入給 LLM 的指令、範例（Few-shot）與思考結構（Chain-of-Thought），引導 AI 產出更精確、結構化與高品質回應的技巧與方法論。",
        "keyPoints": "1. Zero-shot (零樣本) vs Few-shot (少樣本)；2. Chain-of-Thought (思维鏈)：引導模型『一步步思考』提升邏輯題準確率。"
    },
    {
        "id": "term_cnn",
        "term": "CNN",
        "termZh": "卷積神經網絡",
        "category": "電腦視覺 (CV)",
        "keywords": ["CNN", "Convolutional Neural Network", "卷積", "池化", "Pooling"],
        "definition": "專為圖像與空間資料設計的深度神經網路，透過卷積核 (Kernel) 提取局部空間特徵（如邊緣、紋理），並經由池化層 (Pooling) 降維與維持平移不變性。",
        "keyPoints": "1. 擅長圖像分類、物件偵測、語意分割；2. 參數共享 (Parameter Sharing) 大幅減少計算量。"
    },
    {
        "id": "term_rnn_lstm",
        "term": "RNN / LSTM",
        "termZh": "循環神經網路與長短期記憶網路",
        "category": "自然語言處理 (NLP)",
        "keywords": ["RNN", "LSTM", "GRU", "循環神經網絡", "梯度消失"],
        "definition": "專門處理序列資料（如文本、語音、時間序列）的神經網絡。LSTM 透過遺忘門 (Forget Gate)、輸入門、輸出門解決傳統 RNN 的梯度消失與爆炸問題。",
        "keyPoints": "1. 具備時間維度遞迴記憶；2. 不易平行計算（需順序處理）；長序列仍會面臨記憶遺忘痛點。"
    },
    {
        "id": "term_fine_tuning",
        "term": "Fine-Tuning",
        "termZh": "監督式微調",
        "category": "生成式 AI & LLM",
        "keywords": ["Fine-Tuning", "微調", "SFT", "Supervised Fine-Tuning"],
        "definition": "在已經經過大規模預訓練 (Pre-training) 的通用基礎模型上，使用特定領域的高品質標註資料進行二次訓練，使模型適應特定任務或領域用語。",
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
        "id": "term_ai_act",
        "term": "AI 基本法 / 歐盟 AI 法案",
        "termZh": "人工智慧倫理與法規風險分級",
        "category": "AI 倫理與法規",
        "keywords": ["基本法", "AI Act", "風險等級", "不可接受風險", "高風險"],
        "definition": "規範人工智慧開發與應用的法律框架（如歐盟 EU AI Act 或台灣 AI 基本法草案），將 AI 應用按危害程度分為不可接受風險、高風險、有限風險與低風險進行管理。",
        "keyPoints": "1. 不可接受風險 (如社交評分系統) 嚴格禁止；2. 高風險 (如醫療診斷、招聘篩選) 需通過審查與透明度稽核。"
    },
    {
        "id": "term_embedding",
        "term": "Embedding / Vector",
        "termZh": "詞向量 / 嵌入向量",
        "category": "機器學習基礎",
        "keywords": ["Embedding", "詞向量", "Vector", "語義空間", "Cos Similarity"],
        "definition": "將非結構化資料（文字、圖片、語音）轉換成高維稠密向量 (Dense Vector) 的技術，使得語意相近的物件在向量空間中的距離 (如餘弦相似度) 也彼此接近。",
        "keyPoints": "1. Word2Vec、GloVe、OpenAI Text-Embedding 為典型代表；2. 是向量資料庫與 RAG 檢索的核心。"
    },
    {
        "id": "term_confusion_matrix",
        "term": "Confusion Matrix / ROC-AUC",
        "termZh": "混淆矩陣與模型評估指標",
        "category": "機器學習基礎",
        "keywords": ["Confusion Matrix", "混淆矩陣", "Precision", "Recall", "F1-score", "ROC-AUC"],
        "definition": "分類模型的評估工具。由 TP (真陽)、FP (偽陽)、TN (真陰)、FN (偽陰) 組成，進一步計算出精確率 (Precision)、召回率 (Recall)、F1-Score 與 ROC 曲線下面積 (AUC)。",
        "keyPoints": "1. 精確率 (Precision)：猜對的比例；2. 召回率 (Recall)：抓出的比例；3. 類別不平衡時 F1-score 比 Accuracy 更客觀。"
    },
    {
        "id": "term_hallucination",
        "term": "Hallucination",
        "termZh": "模型幻覺",
        "category": "生成式 AI & LLM",
        "keywords": ["Hallucination", "幻覺", "一本正經胡說八道"],
        "definition": "大語言模型在生成回應時，產出表面語氣流暢自然，但內容完全不符合事實、邏輯矛盾或虛構出處的現象。",
        "keyPoints": "1. 成因：訓練資料雜訊、概率預測機制；2. 減緩方法：RAG、Prompt Constraint、Self-Consistency。"
    },
    {
        "id": "term_gan",
        "term": "GAN",
        "termZh": "生成對抗網路",
        "category": "生成式 AI & LLM",
        "keywords": ["GAN", "Generative Adversarial Network", "生成器", "鑑別器"],
        "definition": "由生成器 (Generator) 與鑑別器 (Discriminator) 組成的對抗式架構。生成器努力造假，鑑別器努力驗真，兩者在零和博弈中共同進步，常用於高擬真圖像生成。",
        "keyPoints": "1. 生成器 vs 鑑別器；2. 訓練難點：模式崩塌 (Mode Collapse)。"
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
        print(f"Term '{item['term']}' ({item['termZh']}) -> Matched {len(matched_qids)} questions.")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(terms_data, f, ensure_ascii=False, indent=2)

    print(f"Successfully generated {output_file} with {len(terms_data)} terms!")

if __name__ == "__main__":
    build_terms_database()
