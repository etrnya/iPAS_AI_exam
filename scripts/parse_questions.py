import os
import re
import json

def clean_noise_lines(lines):
    cleaned_lines = []
    for line in lines:
        l = line.strip()
        # 過濾換頁與表頭噪音
        if not l:
            continue
        if l.startswith("## 第") and l.endswith("頁"):
            continue
        if "能力鑑定" in l and "【公告試題】" in l:
            continue
        if "第一科：" in l or "第二科：" in l:
            continue
        if "考試日期：" in l:
            continue
        if re.search(r"第\s*\d+\s*頁，共\s*\d+\s*頁", l):
            continue
        if l == "答案 題目" or l == "答案題目" or l == "答案  題目":
            continue
        cleaned_lines.append(line) # 保留原始 line 包含縮排
    return cleaned_lines

def full_to_half(ustring):
    """全形字元轉半形"""
    rstring = ""
    for uchar in ustring:
        inside_code = ord(uchar)
        if inside_code == 12288:  # 全形空格
            inside_code = 32
        elif 65281 <= inside_code <= 65374:  # 全形字元（除空格外）
            inside_code -= 65248
        else:
            inside_code = inside_code
        rstring += chr(inside_code)
    return rstring

def parse_md_to_questions(md_path, subject, source):
    with open(md_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()
        
    lines = clean_noise_lines(raw_lines)
    
    # 將所有行合併為大文本，並進行全形轉半形處理
    content = "".join(lines)
    content = full_to_half(content)
    
    # 匹配題目的Regex。題目開頭為 "A 1. " 或 "D 2. " 這種格式
    # 我們可以用正則分割題目
    # 格式：答案 (A/B/C/D) + 題號 + 點 + 題目內容
    # 例如: "A 1.  某地方政府..."
    question_pattern = r"\n([A-D])\s+(\d+)\.\s+"
    
    # 為了能正確分割，我們可以在每個題目開頭插入一個特殊標記
    # 先在第一行前也處理一下，因為第一行可能沒有 \n
    if re.match(r"^([A-D])\s+(\d+)\.\s+", content):
        content = "\n" + content
        
    splits = re.split(question_pattern, content)
    
    # re.split 會回傳: [前導文字, 答案1, 題號1, 題目與選項1, 答案2, 題號2, 題目與選項2, ...]
    questions = []
    
    # 第一個是前導文字，通常為空或"一、選擇題"等，跳過
    header = splits[0]
    
    for i in range(1, len(splits), 3):
        if i + 2 >= len(splits):
            break
        answer = splits[i].strip()
        q_no = int(splits[i+1])
        q_body = splits[i+2]
        
        # 現在我們要從 q_body 中分離出「題目敘述」與「選項 (A)(B)(C)(D)」
        # 選項格式通常為 (A)xxx (B)xxx (C)xxx (D)xxx
        # 有可能跨行，我們用正則抓取選項
        # 使用非貪婪匹配
        opt_a_match = re.search(r"\(A\)(.*?)(?=\(B\)|$)", q_body, re.DOTALL)
        opt_b_match = re.search(r"\(B\)(.*?)(?=\(C\)|$)", q_body, re.DOTALL)
        opt_c_match = re.search(r"\(C\)(.*?)(?=\(D\)|$)", q_body, re.DOTALL)
        opt_d_match = re.search(r"\(D\)(.*?)$", q_body, re.DOTALL)
        
        if opt_a_match and opt_b_match and opt_c_match and opt_d_match:
            option_a = opt_a_match.group(1).strip()
            option_b = opt_b_match.group(1).strip()
            option_c = opt_c_match.group(1).strip()
            option_d = opt_d_match.group(1).strip()
            
            # 題目本文是 (A) 之前的所有文字
            q_text_end = q_body.find("(A)")
            q_text = q_body[:q_text_end].strip()
        else:
            # 如果正則匹配失敗，嘗試用全形括號或 A. B. C. D. 備用匹配
            # 這裡先保留做為 fallback，並印出警告
            q_text = q_body.strip()
            option_a = ""
            option_b = ""
            option_c = ""
            option_d = ""
            print(f"警告: 題號 {q_no} 選項匹配失敗！")
            
        # 清理換行與多餘空白
        q_text = re.sub(r"\s+", " ", q_text)
        option_a = re.sub(r"\s+", " ", option_a)
        option_b = re.sub(r"\s+", " ", option_b)
        option_c = re.sub(r"\s+", " ", option_c)
        option_d = re.sub(r"\s+", " ", option_d)
        
        # 建立唯一ID
        # 格式: IPAS_AI_[初級/中級縮寫]_[來源縮寫]_[科目縮寫]_[題號]
        is_inter = "中級" in os.path.basename(md_path)
        level_code = "INTER" if is_inter else "PRIME"
        
        subj_code_map = {
            "Subject_AI_Fundamentals": "FUND",
            "Subject_Generative_AI": "GENAI",
            "Subject_AI_Tech_App": "AITECH",
            "Subject_BigData_Analysis": "BIGDATA",
            "Subject_MachineLearning_App": "MLAPP"
        }
        subj_code = subj_code_map.get(subject, "UNK")
        
        source_code = source.replace("年", "_").replace("第", "").replace("次", "").replace("梯", "").replace("級", "").replace("初", "").replace(" ", "")
        q_id = f"IPAS_AI_{level_code}_{source_code}_{subj_code}_{q_no:02d}"
        
        questions.append({
            "questionId": q_id,
            "subject": subject,
            "source": source,
            "questionNo": q_no,
            "questionText": q_text,
            "optionA": option_a,
            "optionB": option_b,
            "optionC": option_c,
            "optionD": option_d,
            "correctAnswer": answer,
            "tags": "", # 後續手動或 AI 標記
            "explanation": "" # 後續由 AI 產生
        })
        
    return questions

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    md_dir = os.path.join(base_dir, "iPAS_md")
    output_json = os.path.join(base_dir, "questions.json")
    
    all_questions = []
    
    if not os.path.exists(md_dir):
        print(f"錯誤: 找不到 Markdown 目錄 {md_dir}")
        sys.exit(1)
        
    md_files = [
        f for f in os.listdir(md_dir)
        if f.endswith(".md") and re.match(r"^\d+", f) and "級" in f and "科" in f
    ]
    
    for md_file in md_files:
        # 解析來源與科目名稱
        # 例如: 115年第二次初級AI應用規劃師_第一科_人工智慧基礎概論_公告試題_20260604212644.md
        
        # 擷取來源
        source_match = re.match(r"^(\d+年(?:第[^_()]+梯次|第[^_()]+次))", md_file)
        source = source_match.group(1) if source_match else "未知來源"
        
        is_inter = "中級" in md_file
        
        # 擷取科目
        if "人工智慧技術應用與規劃" in md_file:
            subject = "Subject_AI_Tech_App"
            subj_name = "人工智慧技術應用與規劃"
        elif "大數據處理分析與應用" in md_file:
            subject = "Subject_BigData_Analysis"
            subj_name = "大數據處理分析與應用"
        elif "機器學習技術與應用" in md_file:
            subject = "Subject_MachineLearning_App"
            subj_name = "機器學習技術與應用"
        elif "人工智慧基礎概論" in md_file:
            subject = "Subject_AI_Fundamentals"
            subj_name = "人工智慧基礎概論"
        elif "生成式AI應用與規劃" in md_file:
            subject = "Subject_Generative_AI"
            subj_name = "生成式AI應用與規劃"
        elif "第一科" in md_file:
            if is_inter:
                subject = "Subject_AI_Tech_App"
                subj_name = "人工智慧技術應用與規劃"
            else:
                subject = "Subject_AI_Fundamentals"
                subj_name = "人工智慧基礎概論"
        elif "第二科" in md_file:
            if is_inter:
                subject = "Subject_BigData_Analysis"
                subj_name = "大數據處理分析與應用"
            else:
                subject = "Subject_Generative_AI"
                subj_name = "生成式AI應用與規劃"
        elif "第三科" in md_file:
            subject = "Subject_MachineLearning_App"
            subj_name = "機器學習技術與應用"
        else:
            subject = "Unknown"
            subj_name = "未知科目"
            
        md_path = os.path.join(md_dir, md_file)
        print(f"正在解析: {md_file} ({source} - {subj_name})")
        
        qs = parse_md_to_questions(md_path, subject, source)
        print(f"成功解析出 {len(qs)} 題。")
        if len(qs) < 50:
            existing_nos = sorted([q["questionNo"] for q in qs])
            missing = set(range(1, 51)) - set(existing_nos)
            print(f"  --> 警告：未滿 50 題！缺少的題號為：{missing}")
        all_questions.extend(qs)
        
    # 寫入成 JSON
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, ensure_ascii=False, indent=2)
        
    print(f"全部解析完成！共 {len(all_questions)} 題已寫入至 {output_json}")
