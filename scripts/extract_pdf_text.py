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
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pdf_dir = os.path.join(base_dir, "iPAS")
    md_dir = os.path.join(base_dir, "iPAS_md")
    
    if not os.path.exists(pdf_dir):
        print(f"錯誤: 找不到 PDF 目錄 {pdf_dir}")
        sys.exit(1)
        
    # 定義要轉換的特定教材與法規檔案
    target_files = [
        "《人工智慧基本法》.pdf",
        "【產業AI通識課程-製造業】AI公版教材.pdf",
        "公部門人工智慧應用參考手冊.pdf",
        "行政院及所屬機關(構)使用生成式AI參考指引總說明及規定(PDF).pdf"
    ]
    
    # 定義要提取目錄大綱的學習指引檔案
    guide_files = [
        "AI應用規劃師(初級)-學習指引-科目1_人工智慧基礎概論1141203_20251222172144.pdf",
        "AI應用規劃師(初級)-學習指引-科目2_生成式AI應用與規劃114123_20251222172159.pdf"
    ]
    
    # 1. 處理特定教材檔案 (轉完整 md)
    for filename in target_files:
        pdf_path = os.path.join(pdf_dir, filename)
        if os.path.exists(pdf_path):
            md_filename = filename.replace(".pdf", ".md")
            md_path = os.path.join(md_dir, md_filename)
            extract_pdf_to_md(pdf_path, md_path)
        else:
            print(f"警告: 找不到檔案 {pdf_path}")
            
    # 2. 處理學習指引檔案 (限制只取前 15 頁大綱)
    for filename in guide_files:
        pdf_path = os.path.join(pdf_dir, filename)
        if os.path.exists(pdf_path):
            # 檔案名稱中包含大綱標示，以免覆蓋未來可能需要完整轉換的檔案
            md_filename = filename.replace(".pdf", "_outline.md")
            md_path = os.path.join(md_dir, md_filename)
            extract_pdf_to_md(pdf_path, md_path, max_pages=15)
        else:
            print(f"警告: 找不到檔案 {pdf_path}")
            
    print("轉換任務執行完畢！")
