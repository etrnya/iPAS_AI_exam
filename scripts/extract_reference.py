import os
from pypdf import PdfReader

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pdf_path = os.path.join(base_dir, "iPAS", "AI應用規劃師能力鑑定_評鑑內容範圍參考_11506_20260602161501.pdf")
output_md = os.path.join(base_dir, "iPAS_md", "AI應用規劃師能力鑑定_評鑑內容範圍參考_11506_20260602161501.md")

if not os.path.exists(pdf_path):
    print(f"錯誤: 找不到 PDF {pdf_path}")
    exit(1)

print(f"正在轉換 {pdf_path}...")
reader = PdfReader(pdf_path)
text_content = []
for i, page in enumerate(reader.pages):
    text = page.extract_text()
    if text:
        text_content.append(f"## 第 {i+1} 頁\n\n{text}\n")

os.makedirs(os.path.dirname(output_md), exist_ok=True)
with open(output_md, "w", encoding="utf-8") as f:
    f.write("\n".join(text_content))

print(f"成功寫入 {output_md}")
