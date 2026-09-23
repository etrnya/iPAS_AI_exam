import json
import os
import re
import sys

# 強制 Windows 終端機使用 UTF-8 輸出，避免 CP950 編碼錯誤
if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")

def clean_html(text):
    if not text:
        return ""
    # 將常見的 HTML 標籤轉換為 Markdown
    text = re.sub(r'</?(strong|b)>', '**', text)
    text = re.sub(r'</?(em|i)>', '*', text)
    text = re.sub(r'<br\s*/?>', '\n', text)
    text = re.sub(r'<li>', '* ', text)
    text = re.sub(r'</li>', '\n', text)
    text = re.sub(r'<p>', '', text)
    text = re.sub(r'</p>', '\n\n', text)
    text = re.sub(r'</?ul>', '', text)
    text = re.sub(r'</?ol>', '', text)
    
    # 移除任何其他 HTML 標籤
    text = re.sub(r'<[^>]+>', '', text)
    
    # 移除多餘的空行
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "questions.json")
    output_path = os.path.join(base_dir, "ipas_questions_notebooklm.md")
    
    if not os.path.exists(json_path):
        print(f"錯誤: 找不到 {json_path}")
        return
        
    with open(json_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
        
    print(f"成功讀取 {len(questions)} 題題庫。")
    
    # 按照考點分類進行分組
    tagged_questions = {}
    for q in questions:
        tag = q.get("tags", "未分類考點")
        if tag not in tagged_questions:
            tagged_questions[tag] = []
        tagged_questions[tag].append(q)
        
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# iPAS AI應用規劃師（初階/中級）歷屆詳解知識庫\n\n")
        f.write("本文件由 Agent OS 自行編譯，包含 700 道歷屆考古題，融入李宏毅老師教學風格之直覺概念拆解與學理引導。適合導入 NotebookLM 進行學習與知識整理。\n\n")
        
        # 輸出考點大綱
        f.write("## 📚 考點分布大綱\n\n")
        for tag, q_list in sorted(tagged_questions.items()):
            f.write(f"- **{tag}**：共 {len(q_list)} 題\n")
        f.write("\n---\n\n")
        
        # 按考點依序寫出題目
        for tag in sorted(tagged_questions.keys()):
            f.write(f"# 📂 專題考點：{tag}\n\n")
            
            for idx, q in enumerate(tagged_questions[tag], 1):
                q_id = q.get("questionId", f"Q_{idx}")
                source = q.get("source", "歷屆考古題")
                q_no = q.get("questionNo", idx)
                
                f.write(f"## 📝 題目 [{q_id}] ({source} - 第 {q_no} 題)\n\n")
                f.write(f"**題目**：\n{q.get('questionText', '').strip()}\n\n")
                
                # 選項
                f.write("**備選選項**：\n")
                f.write(f"- (A) {q.get('optionA', '').strip()}\n")
                f.write(f"- (B) {q.get('optionB', '').strip()}\n")
                f.write(f"- (C) {q.get('optionC', '').strip()}\n")
                f.write(f"- (D) {q.get('optionD', '').strip()}\n\n")
                
                f.write(f"**標準答案**：**({q.get('correctAnswer', '').strip()})**\n\n")
                
                # 詳解 (進行 HTML -> Markdown 轉換)
                explanation = q.get("explanation", "")
                if explanation:
                    f.write("**🎓 李宏毅老師風格直覺解析**：\n\n")
                    f.write(f"{clean_html(explanation)}\n\n")
                else:
                    f.write("**⚠️ 尚無解析**\n\n")
                
                f.write("---\n\n")
                
    print(f"🎉 成功匯出至：{output_path}")
    print("您現在可以直接將此 Markdown 檔案上傳至 NotebookLM 中！")

if __name__ == "__main__":
    main()
