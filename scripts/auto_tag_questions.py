import json
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
questions_file = os.path.join(base_dir, "questions.json")

if not os.path.exists(questions_file):
    print("找不到 questions.json")
    exit(1)

with open(questions_file, "r", encoding="utf-8") as f:
    questions = json.load(f)

# 關鍵字定義
tag_keywords = {
    "AI治理與法規": [
        "基本法", "手冊", "指引", "規範", "行政院", "歐盟", "金管會", "TCES", "評測", "治理", 
        "倫理", "個資", "著作權", "隱私", "法規", "安全手冊", "偏誤", "歧視", "沙盒", "監理沙盒",
        "作業規範", "金融業", "智慧財產"
    ],
    "資料處理與分析": [
        "資料", "數據", "特徵", "編碼", "One-hot", "Label", "正規化", "標準化", "遺漏值", 
        "插補", "ETL", "散佈圖", "直方圖", "5V", "圖表", "特徵交叉", "資料清理", "非結構化",
        "結構化", "半結構化", "散布圖", "長條圖", "折線圖", "去識別化", "特徵工程", "SPARK", 
        "HADOOP", "HIVE", "MAPREDUCE", "NOSQL", "SQL", "資料倉儲", "KAFKA", "分散式"
    ],
    "機器學習概念": [
        "機器學習", "監督", "非監督", "半監督", "強化學習", "多模態", "深度學習", "模型", 
        "訓練", "偏差", "變異", "泛化", "交叉驗證", "Overfitting", "Underfitting", "過度擬合", 
        "欠擬合", "Lasso", "Ridge", "正則化", "貝氏", "決策樹", "SVM", "KNN", "分類器", "回歸",
        "特徵選擇", "隨機森林", "梯度下降", "損失函數", "XGBOOST", "K-MEANS", "梯度提升", 
        "NEURAL NETWORK", "神經網路", "VALIDATION"
    ],
    "鑑別式與生成式AI": [
        "生成式", "鑑別式", "GAI", "大語言模型", "LLM", "Transformer", "Attention", "Self-Attention", 
        "注意力", "提示", "Prompt", "RAG", "微調", "Fine-tuning", "RLHF", "幻覺", "文字接龍",
        "思維鏈", "CoT", "Few-shot", "Zero-shot", "One-shot", "CNN", "RNN", "LSTM", "BERT", 
        "GPT", "GENAI", "DIFFUSION", "GAN"
    ],
    "No Code / Low Code": [
        "No Code", "Low Code", "無程式碼", "低程式碼", "Copilot", "Cursor", "ChatGPT", 
        "Midjourney", "Studio", "VS Code", "API", "原型", "Prototype", "AI 代理", "Agent",
        "視覺化開發", "拖拉", "低代碼", "無代碼"
    ]
}

# 統計各標籤的題數
stats = {k: 0 for k in tag_keywords.keys()}
stats["未分類"] = 0

for q in questions:
    q_text = q["questionText"].upper()
    matched_tags = []
    
    for tag, keywords in tag_keywords.items():
        for kw in keywords:
            if kw.upper() in q_text:
                matched_tags.append(tag)
                break
                
    if matched_tags:
        # 如果有多個匹配，選擇順序：No Code/Low Code -> 鑑別式與生成式AI -> AI治理與法規 -> 資料處理與分析 -> 機器學習概念
        priority = ["No Code / Low Code", "鑑別式與生成式AI", "AI治理與法規", "資料處理與分析", "機器學習概念"]
        selected_tag = None
        for p in priority:
            if p in matched_tags:
                selected_tag = p
                break
        if not selected_tag:
            selected_tag = matched_tags[0]
            
        q["tags"] = selected_tag
        stats[selected_tag] += 1
    else:
        # 若完全沒匹配到，根據科目給予預設分類
        if q["subject"] in ["Subject_AI_Fundamentals", "Subject_AI_Tech_App", "Subject_MachineLearning_App"]:
            q["tags"] = "機器學習概念"
            stats["機器學習概念"] += 1
        elif q["subject"] == "Subject_BigData_Analysis":
            q["tags"] = "資料處理與分析"
            stats["資料處理與分析"] += 1
        else:
            q["tags"] = "鑑別式與生成式AI"
            stats["鑑別式與生成式AI"] += 1

print("題目分類統計完成：")
for k, v in stats.items():
    print(f" - {k}: {v} 題")

with open(questions_file, "w", encoding="utf-8") as f:
    json.dump(questions, f, ensure_ascii=False, indent=2)

print("成功更新 questions.json")
