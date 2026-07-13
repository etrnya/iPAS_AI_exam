import json
import urllib.request
import urllib.parse
import os
import sys

def upload_questions(gas_url, json_path):
    if not os.path.exists(json_path):
        print(f"錯誤: 找不到 JSON 檔案 {json_path}")
        return
        
    print(f"載入題庫: {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
        
    print(f"總共載入 {len(questions)} 題。準備上傳至 GAS...")
    
    # 準備發送給 GAS 的 payload
    data = {
        "action": "importQuestions",
        "payload": questions
    }
    
    # 轉換成 JSON 字串並編碼為 bytes
    json_data = json.dumps(data, ensure_ascii=False).encode("utf-8")
    
    # 發送 POST 請求
    req = urllib.request.Request(
        gas_url,
        data=json_data,
        headers={"Content-Type": "application/json"}
    )
    
    try:
        print("正在發送請求至 Google Sheets... (這可能需要 10-30 秒，請稍候)")
        with urllib.request.urlopen(req, timeout=60) as response:
            res_data = response.read().decode("utf-8")
            res_json = json.loads(res_data)
            
            if res_json.get("status") == "success":
                print(f"🎉 同步成功！Google Sheets 回傳資訊：{res_json.get('message')}")
            else:
                print(f"❌ 同步失敗：{res_json.get('message')}")
                
    except Exception as e:
        print(f"❌ 請求出錯：{str(e)}")
        print("請確認：")
        print("1. 您的 GAS 網頁應用程式 URL 是否正確。")
        print("2. 部署時是否已設定「任何人（Anyone / Anyone even anonymous）」存取權限。")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "questions.json")
    
    print("=== iPAS AI應用規劃師題庫同步工具 ===")
    
    # 從環境或引數取得 GAS URL，或讓使用者輸入
    gas_url = ""
    if len(sys.argv) > 1:
        gas_url = sys.argv[1]
    
    if not gas_url:
        config_path = os.path.join(base_dir, "config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    gas_url = config.get("gasUrl", "")
            except Exception:
                pass
                
    if not gas_url:
        gas_url = input("請輸入您的 Google Apps Script Web App URL: ").strip()
        
    if not gas_url:
        print("錯誤: 未提供 GAS Web App URL，取消同步。")
        sys.exit(1)
        
    upload_questions(gas_url, json_path)
