import os
import sys

def extract_pdf_to_md(pdf_path, output_md_path, max_pages=None):
    print(f"正在讀取 PDF: {pdf_path}" + (f" (限制前 {max_pages} 頁)" if max_pages else ""))
    try:
        from pypdf import PdfReader
    except ImportError:
        print("未安裝 pypdf，正在嘗試使用 pdfplumber...")
        try:
            import pdfplumber
            return extract_with_pdfplumber(pdf_path, output_md_path, max_pages)
        except ImportError:
            print("錯誤: 請先安裝 pypdf 或 pdfplumber 庫。(pip install pypdf)")
            sys.exit(1)
            
    reader = PdfReader(pdf_path)
    text_content = []
    
    total_pages = len(reader.pages)
    pages_to_extract = min(total_pages, max_pages) if max_pages else total_pages
    
    for i in range(pages_to_extract):
        text = reader.pages[i].extract_text()
        if text:
            text_content.append(f"## 第 {i+1} 頁\n\n{text}\n")
            
    full_text = "\n".join(text_content)
    
    # 確保輸出目錄存在
    os.makedirs(os.path.dirname(output_md_path), exist_ok=True)
    
    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(full_text)
    print(f"成功轉換至: {output_md_path}")

def extract_with_pdfplumber(pdf_path, output_md_path, max_pages=None):
    import pdfplumber
    text_content = []
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        pages_to_extract = min(total_pages, max_pages) if max_pages else total_pages
        
        for i in range(pages_to_extract):
            text = pdf.pages[i].extract_text()
            if text:
                text_content.append(f"## 第 {i+1} 頁\n\n{text}\n")
                
    full_text = "\n".join(text_content)
    os.makedirs(os.path.dirname(output_md_path), exist_ok=True)
    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(full_text)
    print(f"成功轉換至: {output_md_path}")

if __name__ == "__main__":
    import re
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pdf_dir = os.path.join(base_dir, "iPAS")
    md_dir = os.path.join(base_dir, "iPAS_md")
    
    if not os.path.exists(pdf_dir):
        print(f"錯誤: 找不到 PDF 目錄 {pdf_dir}")
        sys.exit(1)
        
    # 1. 處理特定教材檔案 (轉完整 md)
    target_files = [
        "《人工智慧基本法》.pdf",
        "【產業AI通識課程-製造業】AI公版教材.pdf",
        "公部門人工智慧應用參考手冊.pdf",
        "行政院及所屬機關(構)使用生成式AI參考指引總說明及規定(PDF).pdf"
    ]
    
    for filename in target_files:
        pdf_path = os.path.join(pdf_dir, filename)
        if os.path.exists(pdf_path):
            md_filename = filename.replace(".pdf", ".md")
            md_path = os.path.join(md_dir, md_filename)
            if os.path.exists(md_path):
                print(f"檔案已存在，跳過教材: {md_filename}")
                continue
            extract_pdf_to_md(pdf_path, md_path)
        else:
            print(f"警告: 找不到檔案 {pdf_path}")
            
    # 2. 自動掃描處理學習指引檔案 (限制只取前 15 頁大綱，初級與中級均支援)
    guide_files = [
        f for f in os.listdir(pdf_dir)
        if f.endswith(".pdf") and "學習指引" in f and "勘誤" not in f
    ]
    print(f"\n掃描到 {len(guide_files)} 個學習指引檔案：")
    for filename in guide_files:
        pdf_path = os.path.join(pdf_dir, filename)
        md_filename = filename.replace(".pdf", "_outline.md")
        md_path = os.path.join(md_dir, md_filename)
        if os.path.exists(md_path):
            print(f"檔案已存在，跳過指引: {md_filename}")
            continue
        extract_pdf_to_md(pdf_path, md_path, max_pages=15)
            
    # 3. 自動掃描處理所有考古題試卷 (初級與中級)
    exam_files = [
        f for f in os.listdir(pdf_dir)
        if f.endswith(".pdf") and re.match(r"^\d+", f) and "級" in f and "科" in f and not any(k in f for k in ["簡章", "學習指引", "勘誤"])
    ]
    print(f"\n掃描到 {len(exam_files)} 個考古題檔案：")
    for filename in exam_files:
        pdf_path = os.path.join(pdf_dir, filename)
        md_filename = filename.replace(".pdf", ".md")
        md_path = os.path.join(md_dir, md_filename)
        if os.path.exists(md_path):
            print(f"檔案已存在，跳過試卷: {md_filename}")
            continue
        extract_pdf_to_md(pdf_path, md_path)
            
    print("\n所有轉換任務執行完畢！")

