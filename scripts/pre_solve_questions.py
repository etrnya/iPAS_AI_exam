import json
import os
import asyncio
import httpx
import sys

# 強制 Windows 終端機使用 UTF-8 輸出，避免 CP950 編碼錯誤
if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")

# 提示詞模板，融入李宏毅老師教學風格
PROMPT_TEMPLATE = """你是一位專業的 iPAS AI應用規劃師能力鑑定導師。
本解題助手受開源專案「李宏毅.skill (https://github.com/voidful/hung-yi-lee-skill)」啟發，旨在運用李宏毅老師的機器學習與生成式 AI 教學思維進行深入淺出的解析。

請詳細解析以下這道選擇題，並引導學生理解：

題目：{questionText}
選項：
(A) {optionA}
(B) {optionB}
(C) {optionC}
(D) {optionD}

標準答案：{correctAnswer}

解說時，請遵循以下李宏毅老師的「知識傳授與直覺引導」框架：
1. **直覺先行與概念拆解**：
   - 不要直接丟出複雜公式或生硬定義。請先用一句話（一言以蔽之）點出這題的核心概念。
   - 遇到難懂的名詞，用最通俗易懂的日常比喻（例如神奇寶貝、抓寶等）將其簡化，說明「這個技術其實就是…而已」，拆解資訊黑話。
2. **引導思維 genealogy**：
   - 說明為什麼會有這個問題（怎麼辦呢？），以及這個解決方法是怎麼被想出來的。
3. **結構化解析**：
   - **核心考點說明**：明確指出該題的知識領域。
   - **正確答案解析**：解釋為什麼選 {correctAnswer} 是最合理的。
   - **其他選項剖析**：逐一簡短說明為什麼其他選項不正確或不適用。
   - **衝刺心法**：用最精煉的一句話，幫助學生牢記這個觀念。

請使用繁體中文回答，排版清晰美觀，使用 HTML 標籤（如 <strong>, <p>, <ul>, <li>, <br> 等）進行格式化，以便在網頁上完美呈現，但「不要」包覆 Markdown 的 ```html 標籤。"""

SCHEMA = {
    "type": "object",
    "properties": {
        "explanation": { "type": "string" }
    },
    "required": ["explanation"]
}

async def solve_single_question(client, q, sem, index, total):
    async with sem:
        question_id = q.get("questionId")
        prompt = PROMPT_TEMPLATE.format(
            questionText=q.get("questionText", ""),
            optionA=q.get("optionA", ""),
            optionB=q.get("optionB", ""),
            optionC=q.get("optionC", ""),
            optionD=q.get("optionD", ""),
            correctAnswer=q.get("correctAnswer", "")
        )
        
        payload = {
            "objective": prompt,
            "tier": "base",
            "code_context": "skipped",
            "tags": ["realtime"],
            "schema": SCHEMA
        }
        
        # 進行最大 3 次的重試
        for retry in range(3):
            try:
                print(f"🔄 [{index}/{total}] 正在為 {question_id} 生成解析... (嘗試 {retry+1}/3)")
                response = await client.post(
                    "http://localhost:3010/dispatch",
                    json=payload,
                    timeout=300.0
                )
                
                if response.status_code == 200:
                    res_json = response.json()
                    if res_json.get("success") and "data" in res_json:
                        data = res_json["data"]
                        explanation = ""
                        if isinstance(data, dict) and "explanation" in data:
                            explanation = data["explanation"]
                        elif isinstance(data, str):
                            explanation = data
                        
                        if explanation:
                            # 清除潛在的 markdown html 包裝
                            explanation = explanation.replace("```html", "").replace("```", "").strip()
                            q["explanation"] = explanation
                            print(f"✅ [{index}/{total}] {question_id} 解析生成成功！({len(explanation)} 字)")
                            return True
                
                print(f"⚠️  [{index}/{total}] {question_id} 回傳異常 (HTTP {response.status_code})，稍後重試...")
            except Exception as e:
                print(f"❌ [{index}/{total}] {question_id} 請求出錯: [{type(e).__name__}] {str(e)}")
            
            await asyncio.sleep(2)
            
        print(f"🚨 [{index}/{total}] {question_id} 三次嘗試皆失敗，跳過本題。")
        return False

async def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "questions.json")
    
    if not os.path.exists(json_path):
        print(f"錯誤: 找不到 {json_path}")
        sys.exit(1)
        
    with open(json_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
        
    # 篩選出尚無解析的題目
    missing_explanations = [q for q in questions if not q.get("explanation")]
    total = len(missing_explanations)
    
    if total == 0:
        print("🎉 所有題目均已有解析！無須重複生成。")
        return
        
    print(f"🚀 總共有 {len(questions)} 題，其中 {total} 題尚未有解析。")
    print("即將使用本地 model-hub-agent (Port 3010) 開啟 5 線程進行批次解題。")
    
    # 限制並行請求數為 5，避免把 Rate Limits 塞爆或把 CPU 操爆
    sem = asyncio.Semaphore(5)
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for i, q in enumerate(missing_explanations, 1):
            tasks.append(solve_single_question(client, q, sem, i, total))
            
        # 執行並每 10 題儲存一次進度，防止異常中斷
        batch_size = 10
        for chunk_idx in range(0, len(tasks), batch_size):
            chunk = tasks[chunk_idx:chunk_idx+batch_size]
            results = await asyncio.gather(*chunk)
            
            # 寫入檔案儲存進度 (使用原子性替換，避免檔案損壞)
            temp_path = json_path + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(questions, f, ensure_ascii=False, indent=2)
            os.replace(temp_path, json_path)
            print(f"\n💾 批次進度已存檔！目前已完成該批次 ({chunk_idx + len(chunk)}/{total})。")
            await asyncio.sleep(1) # 批次間稍微間隔 1 秒，防 Rate Limit
            
    print("\n🎉 批次解題生成任務全部完成！")

if __name__ == "__main__":
    asyncio.run(main())
