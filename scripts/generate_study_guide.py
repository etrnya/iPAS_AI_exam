import json
import os
import sys
import re
import hashlib
import httpx

# 強制 Windows 終端機使用 UTF-8 輸出
if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")

SUBJECT_MAP = {
    'Subject_AI_Fundamentals': '人工智慧基礎概論 (初階)',
    'Subject_Generative_AI': '生成式AI應用與規劃 (初階)',
    'Subject_AI_Tech_App': '人工智慧技術應用與規劃 (中級)',
    'Subject_BigData_Analysis': '大數據處理分析與應用 (中級)',
    'Subject_MachineLearning_App': '機器學習技術與應用 (中級)'
}

LEVEL_MAP = {
    '初階鑑定': ['Subject_AI_Fundamentals', 'Subject_Generative_AI'],
    '中級鑑定': ['Subject_AI_Tech_App', 'Subject_BigData_Analysis', 'Subject_MachineLearning_App']
}

SYNTHESIS_PROMPT = """你是一位專業的 iPAS AI應用規劃師能力鑑定導師。
本解題助手旨在運用李宏毅老師的機器學習與生成式 AI 教學思維，將考題的學理直覺與觀念進行系統化提煉。

以下是「{subject_name}」科目下，關於「{tag_name}」重點考點的題目與解析摘要：

{q_summaries}

請結合以上考古題的知識脈絡，為學生整理撰寫一篇【{tag_name} 考點精華與觀念導讀】文章。
請遵循以下李宏毅老師的「知識傳授與直覺引導」框架：
1. **直覺先行與日常比喻**：用最通俗易懂的日常比喻（例如寶可夢、神奇寶貝等）將此考點的核心概念簡化。
2. **怎麼辦呢？思維引導**：說明這個技術/概念是為了解決什麼實務上的痛點而誕生的。
3. **系統化常考重點筆記**：以清晰的 HTML 格式（如 <strong>, <p>, <ul>, <li> 等，不要包覆 Markdown 的 ```html 外框）條列出最常考的觀念、定義或公式。
4. **衝刺心法口訣**：用一句最精煉的順口溜，幫助學生牢記。

請使用繁體中文回答，排版清晰美觀，段落分明。"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>iPAS AI應用規劃師 歷屆考題與詳解精裝讀本</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Noto+Sans+TC:wght@300;400;700;900&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0b0c16;
            --surface-color: rgba(22, 26, 46, 0.6);
            --surface-hover: rgba(30, 36, 66, 0.8);
            --primary: #00f0ff;
            --primary-glow: rgba(0, 240, 255, 0.3);
            --secondary: #bd00ff;
            --secondary-glow: rgba(189, 0, 255, 0.3);
            --text-main: #f8fafc;
            --text-secondary: #94a3b8;
            --correct: #10b981;
            --correct-bg: rgba(16, 185, 129, 0.15);
            --border-color: rgba(255, 255, 255, 0.08);
            --card-border-active: rgba(0, 240, 255, 0.4);
            --shadow-glow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            scroll-behavior: smooth;
        }

        body {
            font-family: 'Outfit', 'Noto Sans TC', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            overflow-x: hidden;
            display: flex;
            min-height: 100vh;
        }

        /* 側邊導覽列 */
        aside {
            width: 340px;
            background: rgba(10, 11, 22, 0.95);
            border-right: 1px solid var(--border-color);
            position: fixed;
            top: 0;
            left: 0;
            bottom: 0;
            z-index: 100;
            padding: 24px 20px;
            display: flex;
            flex-direction: column;
            overflow-y: auto;
            backdrop-filter: blur(10px);
        }

        /* 美化側邊欄滾動條 */
        aside::-webkit-scrollbar {
            width: 4px;
        }
        aside::-webkit-scrollbar-track {
            background: transparent;
        }
        aside::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 2px;
        }
        aside::-webkit-scrollbar-thumb:hover {
            background: var(--primary);
        }

        .logo-area {
            margin-bottom: 32px;
            text-align: center;
        }

        .logo-title {
            font-size: 20px;
            font-weight: 900;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: 1px;
            margin-bottom: 8px;
        }

        .logo-sub {
            font-size: 11px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        .nav-section-title {
            font-size: 13px;
            font-weight: 700;
            color: var(--primary);
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-top: 24px;
            margin-bottom: 12px;
            padding-bottom: 6px;
            border-bottom: 1px solid rgba(0, 240, 255, 0.2);
        }

        .nav-item {
            display: block;
            padding: 10px 14px;
            color: var(--text-secondary);
            text-decoration: none;
            font-size: 13.5px;
            border-radius: 8px;
            margin-bottom: 6px;
            transition: all 0.3s ease;
            white-space: normal; /* 允許長標題中文自動換行 */
            word-wrap: break-word;
            line-height: 1.4;
        }

        .nav-item:hover, .nav-item.active {
            color: var(--text-main);
            background: var(--surface-hover);
            border-left: 3px solid var(--primary);
            padding-left: 17px;
        }

        .nav-sub-item {
            display: block;
            padding: 6px 12px 6px 20px;
            color: var(--text-secondary);
            text-decoration: none;
            font-size: 12px;
            transition: all 0.2s ease;
            white-space: normal; /* 允許長考點名稱換行 */
            word-wrap: break-word;
            line-height: 1.4;
        }

        .nav-sub-item:hover {
            color: var(--primary);
        }

        /* 主要內容區 */
        main {
            margin-left: 340px; /* 同步增加左邊距以防被側邊欄遮蓋 */
            flex: 1;
            padding: 40px 60px;
            max-width: 1200px;
        }

        header {
            margin-bottom: 40px;
            position: relative;
        }

        .welcome-badge {
            display: inline-block;
            padding: 6px 16px;
            background: rgba(0, 240, 255, 0.1);
            border: 1px solid var(--primary);
            border-radius: 50px;
            font-size: 12px;
            color: var(--primary);
            margin-bottom: 16px;
            box-shadow: 0 0 10px var(--primary-glow);
        }

        h1 {
            font-size: 36px;
            font-weight: 800;
            margin-bottom: 12px;
            letter-spacing: -0.5px;
        }

        .subtitle {
            color: var(--text-secondary);
            font-size: 16px;
            line-height: 1.6;
        }

        /* 科目及考點區塊 */
        .section-header {
            margin-top: 60px;
            margin-bottom: 24px;
            padding-bottom: 12px;
            border-bottom: 2px solid var(--border-color);
            position: relative;
        }

        .section-header::after {
            content: '';
            position: absolute;
            bottom: -2px;
            left: 0;
            width: 100px;
            height: 2px;
            background: linear-gradient(90deg, var(--primary), var(--secondary));
        }

        .subject-title {
            font-size: 24px;
            font-weight: 800;
            color: var(--text-main);
        }

        .tag-group-title {
            font-size: 18px;
            font-weight: 700;
            color: var(--secondary);
            margin-top: 32px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .tag-group-title::before {
            content: '📂';
            font-size: 16px;
        }

        /* 核心精華導讀卡片 */
        .synthesis-card {
            background: linear-gradient(135deg, rgba(189, 0, 255, 0.04), rgba(0, 240, 255, 0.04));
            border: 1px solid rgba(189, 0, 255, 0.2);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 24px;
            box-shadow: 0 4px 20px rgba(189, 0, 255, 0.05);
        }
        
        .synthesis-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }

        .synthesis-header h4 {
            font-size: 15px;
            font-weight: 800;
            color: var(--text-main);
            text-shadow: 0 0 6px var(--secondary-glow);
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .btn-toggle-synthesis {
            background: transparent;
            border: 1px solid var(--primary);
            color: var(--primary);
            padding: 5px 12px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .btn-toggle-synthesis:hover {
            background: var(--primary);
            color: var(--bg-color);
            box-shadow: 0 0 10px var(--primary-glow);
        }

        .synthesis-body {
            font-size: 14px;
            line-height: 1.7;
            color: var(--text-secondary);
            display: none; /* 預設折疊，想看再點開 */
            padding-top: 10px;
            border-top: 1px dashed rgba(255,255,255,0.05);
        }
        
        .synthesis-body strong {
            color: var(--primary);
        }
        
        .synthesis-body p {
            margin-bottom: 12px;
        }
        
        .synthesis-body ul {
            margin-left: 20px;
            margin-bottom: 12px;
        }
        
        .synthesis-body li {
            margin-bottom: 6px;
        }

        /* 考題卡片 */
        .question-card {
            background: var(--surface-color);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            backdrop-filter: blur(8px);
            box-shadow: var(--shadow-glow);
            position: relative;
        }

        .question-card:hover {
            transform: translateY(-2px);
            background: var(--surface-hover);
            border-color: rgba(0, 240, 255, 0.25);
            box-shadow: 0 12px 40px 0 rgba(0, 240, 255, 0.05);
        }

        .card-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 12px;
            color: var(--text-secondary);
            margin-bottom: 16px;
            border-bottom: 1px dashed rgba(255,255,255,0.05);
            padding-bottom: 12px;
        }

        .q-badge {
            background: rgba(189, 0, 255, 0.1);
            color: var(--secondary);
            border: 1px solid rgba(189, 0, 255, 0.3);
            padding: 4px 10px;
            border-radius: 4px;
            font-weight: 600;
        }

        .q-text {
            font-size: 16px;
            font-weight: 600;
            line-height: 1.6;
            margin-bottom: 20px;
            color: var(--text-main);
        }

        .options-list {
            display: grid;
            grid-template-columns: 1fr;
            gap: 10px;
            margin-bottom: 20px;
        }

        .option-item {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border-color);
            padding: 12px 16px;
            border-radius: 8px;
            font-size: 14px;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            gap: 12px;
            cursor: pointer;
        }

        .option-prefix {
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: rgba(255,255,255,0.08);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 12px;
            color: var(--text-secondary);
            transition: all 0.2s ease;
        }

        .option-item:hover {
            background: rgba(255, 255, 255, 0.06);
            border-color: rgba(255, 255, 255, 0.2);
        }

        /* 答題回饋樣式 */
        .option-item.correct {
            border-color: var(--correct);
            background: var(--correct-bg);
        }
        .option-item.correct .option-prefix {
            background: var(--correct);
            color: #fff;
        }

        /* 詳解區域 */
        .btn-toggle-exp {
            background: linear-gradient(135deg, rgba(0, 240, 255, 0.1), rgba(189, 0, 255, 0.1));
            border: 1px solid var(--primary);
            color: var(--primary);
            padding: 8px 18px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }

        .btn-toggle-exp:hover {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: var(--bg-color);
            box-shadow: 0 0 15px var(--primary-glow);
            border-color: transparent;
        }

        .explanation-box {
            margin-top: 16px;
            padding: 20px;
            background: rgba(255, 255, 255, 0.02);
            border-left: 4px solid var(--primary);
            border-radius: 4px 12px 12px 4px;
            font-size: 14px;
            line-height: 1.7;
            color: var(--text-main);
            display: none; /* 預設折疊 */
        }

        .explanation-box p {
            margin-bottom: 12px;
        }
        
        .explanation-box ul {
            margin-left: 20px;
            margin-bottom: 12px;
        }

        .explanation-box li {
            margin-bottom: 6px;
        }

        /* 快看按鈕與自適應 */
        .btn-toggle-all {
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: var(--bg-color);
            border: none;
            padding: 12px 24px;
            border-radius: 50px;
            font-weight: 800;
            font-size: 14px;
            box-shadow: 0 8px 24px rgba(0, 240, 255, 0.4);
            cursor: pointer;
            z-index: 1000;
            transition: all 0.3s ease;
        }

        .btn-toggle-all:hover {
            transform: scale(1.05);
            box-shadow: 0 12px 30px rgba(0, 240, 255, 0.6);
        }

        @media (max-width: 1024px) {
            aside {
                display: none;
            }
            main {
                margin-left: 0;
                padding: 30px 20px;
            }
        }
    </style>
</head>
<body>

    <!-- 側邊導覽列 -->
    <aside>
        <div class="logo-area">
            <div class="logo-title">iPAS AI 衝刺寶典</div>
            <div class="logo-sub">Exam Prep System</div>
        </div>

        {navigation_html}
    </aside>

    <!-- 主要內容區 -->
    <main>
        <header>
            <div class="welcome-badge">🎓 彥廷與 Agent OS 共同編寫之精裝手冊</div>
            <h1>iPAS AI應用規劃師 歷屆考題與詳解精裝讀本</h1>
            <p class="subtitle">本讀本已將歷屆 600 道考古題完全匯集，依據初階、中級科目以及考題重點細緻分類，並融入李宏毅老師風格的直覺思維解析，助您高分考取證照！</p>
        </header>

        {content_html}
    </main>

    <!-- 全局一鍵折疊/展開解析 -->
    <button class="btn-toggle-all" id="btn-toggle-all" onclick="toggleAllExplanations()">🌟 一鍵展開/收合所有解析</button>

    <script>
        // 切換單題詳解顯示/隱藏
        function toggleExplanation(qId) {
            const box = document.getElementById('exp-' + qId);
            const btn = document.getElementById('btn-exp-' + qId);
            if (box.style.display === 'block') {
                box.style.display = 'none';
                btn.innerHTML = '🎓 顯示詳解';
            } else {
                box.style.display = 'block';
                btn.innerHTML = '🎓 隱藏詳解';
            }
        }

        // 當點擊選項時，高亮正確答案
        function selectOption(qId, selected, correct) {
            const card = document.getElementById('card-' + qId);
            const items = card.querySelectorAll('.option-item');
            
            items.forEach(item => {
                const prefix = item.querySelector('.option-prefix').innerText;
                
                // 重置所有選項的 correct 樣式
                item.classList.remove('correct');
                
                // 高亮顯示正確答案
                if (prefix === correct) {
                    item.classList.add('correct');
                }
            });
            
            // 自動展開該題的詳解
            const box = document.getElementById('exp-' + qId);
            const btn = document.getElementById('btn-exp-' + qId);
            box.style.display = 'block';
            btn.innerHTML = '🎓 隱藏詳解';
        }

        // 切換導讀文章顯示/隱藏
        function toggleSynthesis(tagAnchor) {
            const body = document.getElementById('syn-' + tagAnchor);
            const btn = document.getElementById('btn-syn-' + tagAnchor);
            if (body.style.display === 'block') {
                body.style.display = 'none';
                btn.innerHTML = '展開導讀';
            } else {
                body.style.display = 'block';
                btn.innerHTML = '收合導讀';
            }
        }

        // 全局展開/收合
        let allExpanded = false;
        function toggleAllExplanations() {
            const boxes = document.querySelectorAll('.explanation-box');
            const btns = document.querySelectorAll('.btn-toggle-exp');
            allExpanded = !allExpanded;
            
            boxes.forEach(box => {
                box.style.display = allExpanded ? 'block' : 'none';
            });
            
            btns.forEach(btn => {
                btn.innerHTML = allExpanded ? '🎓 隱藏詳解' : '🎓 顯示詳解';
            });
        }

        // 監聽側邊欄點選以加上 active class
        document.querySelectorAll('.nav-item, .nav-sub-item').forEach(item => {
            item.addEventListener('click', () => {
                document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
                if (item.classList.contains('nav-item')) {
                    item.classList.add('active');
                }
            });
        });
    </script>
</body>
</html>
"""

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "questions.json")
    cache_path = os.path.join(base_dir, "synthesis_cache.json")
    output_html_path = os.path.join(base_dir, "ipas_study_guide.html")
    
    if not os.path.exists(json_path):
        print(f"錯誤: 找不到 {json_path}")
        return
        
    with open(json_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
        
    print(f"成功加載 {len(questions)} 題題庫進行 HTML 轉化。")
    
    # 載入合成快取
    synthesis_cache = {}
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                synthesis_cache = json.load(f)
        except:
            pass
            
    # 進行資料的嵌套分類
    # 階層: 鑑定等級 (初階/中級) -> 科目 (Subject) -> 考點重點 (tags) -> 題目列表
    structured_data = {
        '初階鑑定': {},
        '中級鑑定': {}
    }
    
    for q in questions:
        subject = q.get('subject', 'Unknown_Subject')
        tag = q.get('tags', '通用基礎觀念')
        
        level = None
        if subject in LEVEL_MAP['初階鑑定']:
            level = '初階鑑定'
        elif subject in LEVEL_MAP['中級鑑定']:
            level = '中級鑑定'
        else:
            level = '初階鑑定' if 'PRIME' not in q.get('questionId', '') else '中級鑑定'
            
        if subject not in structured_data[level]:
            structured_data[level][subject] = {}
            
        if tag not in structured_data[level][subject]:
            structured_data[level][subject][tag] = []
            
        structured_data[level][subject][tag].append(q)
        
    # 生成側邊欄導航 (navigation_html) 與主要內容 (content_html)
    navigation_html = ""
    content_html = ""
    
    for level in ['初階鑑定', '中級鑑定']:
        navigation_html += f'<div class="nav-section-title">{level}</div>\n'
        
        subjects = structured_data[level]
        if not subjects:
            navigation_html += '<div class="nav-item">暫無科目</div>\n'
            continue
            
        for subj_code, tags in sorted(subjects.items()):
            subj_name = SUBJECT_MAP.get(subj_code, subj_code)
            subj_anchor = subj_code
            
            navigation_html += f'<a href="#{subj_anchor}" class="nav-item">{subj_name}</a>\n'
            
            content_html += f'<section id="{subj_anchor}">\n'
            content_html += f'  <div class="section-header">\n'
            content_html += f'    <h2 class="subject-title">{subj_name}</h2>\n'
            content_html += f'  </div>\n'
            
            # --- 需求 1：左邊及內容依照題數多寡排序 (多的在上面) ---
            sorted_tags = sorted(tags.items(), key=lambda x: len(x[1]), reverse=True)
            
            for tag_name, q_list in sorted_tags:
                tag_hash = hash(tag_name) & 0xffffffff
                tag_anchor = f"{subj_code}_{tag_hash}"
                navigation_html += f'<a href="#{tag_anchor}" class="nav-sub-item">└ {tag_name} ({len(q_list)}題)</a>\n'
                
                content_html += f'  <div id="{tag_anchor}">\n'
                content_html += f'    <h3 class="tag-group-title">{tag_name} <span style="font-size:12px; color:var(--text-secondary); font-weight:400;">(共 {len(q_list)} 題)</span></h3>\n'
                
                # --- 需求 2：依照該重點底下的解答，彙整整理成一篇重點文章 ---
                # 基於該分組題目的 Id 與解析長度計算 Hash
                hash_input = "".join([f"{q.get('questionId', '')}_{len(q.get('explanation', ''))}" for q in q_list])
                group_hash = hashlib.md5(hash_input.encode('utf-8')).hexdigest()
                
                synthesis_text = synthesis_cache.get(group_hash)
                
                if not synthesis_text:
                    # 本地無快取，進行彙整
                    # 擷取前 12 題做為素材 (防止 tokens 溢出)
                    summaries = []
                    for i, q in enumerate(q_list[:12]):
                        q_text = q.get('questionText', '')[:100].strip()
                        ans = q.get('correctAnswer', '')
                        exp = q.get('explanation', '')[:150].strip()
                        exp = re.sub(r'<[^>]+>', '', exp) # 移除 html 標籤
                        summaries.append(f"【題目 {i+1}】: {q_text}\n【答案】: ({ans})\n【詳解】: {exp}\n")
                    
                    q_summaries = "\n".join(summaries)
                    prompt = SYNTHESIS_PROMPT.format(
                        subject_name=subj_name,
                        tag_name=tag_name,
                        q_count=len(q_list),
                        q_summaries=q_summaries
                    )
                    
                    print(f"🔄 正在為 {subj_name} 的 [{tag_name}] 考點進行 AI 概念彙整... (共 {len(q_list)} 題)")
                    
                    try:
                        payload = {
                            "objective": prompt,
                            "tier": "base",
                            "code_context": "skipped",
                            "tags": ["realtime"]
                        }
                        
                        r = httpx.post("http://localhost:3010/dispatch", json=payload, timeout=180.0)
                        if r.status_code == 200:
                            res_json = r.json()
                            if res_json.get("success") and "data" in res_json:
                                data = res_json["data"]
                                if isinstance(data, dict) and "synthesis" in data:
                                    synthesis_text = data["synthesis"]
                                elif isinstance(data, str):
                                    synthesis_text = data
                                    
                                if synthesis_text:
                                    # 清理潛在的 markdown 外框
                                    synthesis_text = synthesis_text.replace("```html", "").replace("```", "").strip()
                                    synthesis_cache[group_hash] = synthesis_text
                                    
                                    # 寫入更新的快取
                                    with open(cache_path, "w", encoding="utf-8") as cache_f:
                                        json.dump(synthesis_cache, cache_f, ensure_ascii=False, indent=2)
                                    print(f"✅ 彙整成功！({len(synthesis_text)} 字)")
                    except Exception as e:
                        print(f"⚠️  AI 彙整請求失敗: {str(e)}")
                
                # 若取得成功，渲染到文章區塊中
                if synthesis_text:
                    content_html += f'    <div class="synthesis-card">\n'
                    content_html += f'      <div class="synthesis-header">\n'
                    content_html += f'        <h4>💡 考點核心精華導讀 (李宏毅老師思維)</h4>\n'
                    content_html += f'        <button class="btn-toggle-synthesis" id="btn-syn-{tag_anchor}" onclick="toggleSynthesis(\'{tag_anchor}\')">展開導讀</button>\n'
                    content_html += f'      </div>\n'
                    content_html += f'      <div class="synthesis-body" id="syn-{tag_anchor}">\n'
                    content_html += f'        {synthesis_text}\n'
                    content_html += f'      </div>\n'
                    content_html += f'    </div>\n'
                else:
                    # Fallback 提示
                    content_html += f'    <div class="synthesis-card">\n'
                    content_html += f'      <div class="synthesis-header">\n'
                    content_html += f'        <h4>💡 考點核心精華導讀 (李宏毅老師思維)</h4>\n'
                    content_html += f'      </div>\n'
                    content_html += f'      <div class="synthesis-body" id="syn-{tag_anchor}" style="display:block;">\n'
                    content_html += f'        <p>💡 <em>本考區（共 {len(q_list)} 題）目前尚未生成 AI 重點彙整文章。請啟動 Agent OS 後重新編譯，以取得最新學習導讀。</em></p>\n'
                    content_html += f'      </div>\n'
                    content_html += f'    </div>\n'
                
                # 題目列表
                for idx, q in enumerate(q_list, 1):
                    q_id = q.get('questionId', f'Q_{idx}')
                    source = q.get('source', '歷屆考古題')
                    q_no = q.get('questionNo', idx)
                    correct_answer = q.get('correctAnswer', 'A')
                    
                    content_html += f'    <div class="question-card" id="card-{q_id}">\n'
                    content_html += f'      <div class="card-meta">\n'
                    content_html += f'        <span>來源: {source} (第 {q_no} 題)</span>\n'
                    content_html += f'        <span class="q-badge">{q_id}</span>\n'
                    content_html += f'      </div>\n'
                    content_html += f'      <div class="q-text">{q.get("questionText", "")}</div>\n'
                    
                    content_html += f'      <div class="options-list">\n'
                    for opt_key in ['A', 'B', 'C', 'D']:
                        opt_text = q.get(f'option{opt_key}', '')
                        if not opt_text:
                            continue
                        content_html += f'        <div class="option-item" onclick="selectOption(\'{q_id}\', \'{opt_key}\', \'{correct_answer}\')">\n'
                        content_html += f'          <span class="option-prefix">{opt_key}</span>\n'
                        content_html += f'          <span class="option-text">{opt_text}</span>\n'
                        content_html += f'        </div>\n'
                    content_html += f'      </div>\n'
                    
                    content_html += f'      <button class="btn-toggle-exp" id="btn-exp-{q_id}" onclick="toggleExplanation(\'{q_id}\')">🎓 顯示詳解</button>\n'
                    
                    explanation = q.get('explanation', '暫無解析')
                    content_html += f'      <div class="explanation-box" id="exp-{q_id}">\n'
                    content_html += f'        <strong>【標準答案】 {correct_answer}</strong><br><br>\n'
                    content_html += f'        {explanation}\n'
                    content_html += f'      </div>\n'
                    
                    content_html += f'    </div>\n'
                    
                content_html += f'  </div>\n'
                
            content_html += f'</section>\n'
            
    # 合流進 HTML 模板
    final_html = HTML_TEMPLATE.replace("{navigation_html}", navigation_html).replace("{content_html}", content_html)
    
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(final_html)
        
    print(f"🎉 HTML 精裝讀本生成成功！已存至：{output_html_path}")

if __name__ == "__main__":
    main()
