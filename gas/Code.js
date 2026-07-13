/**
 * iPAS AI應用規劃師檢定系統 - Google Sheets 後台同步引擎 (GAS)
 * 
 * 本腳本提供純前端網頁與 Google Sheets 之間的 API 連線，
 * 支援題庫匯入、答題紀錄同步與統計分析。
 */

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    // 取得鎖定，避免併發寫入時衝突
    if (!lock.tryLock(15000)) {
      return makeJsonOutput({ status: "error", message: "系統繁忙，無法取得鎖定，請稍後再試。" });
    }
    
    var requestData = JSON.parse(e.postData.contents);
    var action = requestData.action;
    var payload = requestData.payload;
    
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    
    if (action === "importQuestions") {
      return importQuestions(ss, payload);
    } else if (action === "submitAttempts") {
      return submitAttempts(ss, payload);
    } else if (action === "getAttempts") {
      return getAttempts(ss);
    } else if (action === "clearAttempts") {
      return clearAttempts(ss);
    } else {
      return makeJsonOutput({ status: "error", message: "未知的 action 指令" });
    }
    
  } catch (error) {
    return makeJsonOutput({ status: "error", message: error.toString() });
  } finally {
    lock.releaseLock();
  }
}

function doGet(e) {
  return HtmlService.createHtmlOutput("<h1>iPAS AI 應用規劃師檢定系統 API 服務正常運行中</h1>");
}

/**
 * 輔助函數：回傳統一格式的 JSON 輸出並處理 CORS
 */
function makeJsonOutput(data) {
  return ContentService.createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * 初始化試算表頁籤與欄位標題
 */
function getOrCreateSheet(ss, name, headers) {
  var sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
    sheet.appendRow(headers);
    // 凍結第一行標題列
    sheet.setFrozenRows(1);
  }
  return sheet;
}

/**
 * 1. 匯入題庫資料
 */
function importQuestions(ss, questions) {
  var headers = ["id", "subject", "source", "questionNo", "questionText", "optionA", "optionB", "optionC", "optionD", "correctAnswer", "tags", "explanation"];
  var sheet = getOrCreateSheet(ss, "questionPool", headers);
  
  // 先清除現有題目資料（除了第一行標題列）
  var lastRow = sheet.getLastRow();
  if (lastRow > 1) {
    sheet.deleteRows(2, lastRow - 1);
  }
  
  if (questions && questions.length > 0) {
    var rows = questions.map(function(q) {
      return [
        q.questionId || "",
        q.subject || "",
        q.source || "",
        q.questionNo || "",
        q.questionText || "",
        q.optionA || "",
        q.optionB || "",
        q.optionC || "",
        q.optionD || "",
        q.correctAnswer || "",
        q.tags || "",
        q.explanation || ""
      ];
    });
    
    // 批次寫入，效率極高
    sheet.getRange(2, 1, rows.length, headers.length).setValues(rows);
    return makeJsonOutput({ status: "success", count: questions.length, message: "成功匯入 " + questions.length + " 題庫" });
  }
  
  return makeJsonOutput({ status: "success", count: 0, message: "無匯入題目" });
}

/**
 * 2. 提交答題紀錄 (合併/追加新紀錄)
 */
function submitAttempts(ss, attempts) {
  var headers = ["attemptId", "questionId", "selectedAnswer", "status", "attemptTime"];
  var sheet = getOrCreateSheet(ss, "userAttempt", headers);
  
  if (!attempts || attempts.length === 0) {
    return makeJsonOutput({ status: "success", count: 0 });
  }
  
  // 為了避免重複，我們先讀取現有紀錄的 attemptId
  var lastRow = sheet.getLastRow();
  var existingIds = {};
  if (lastRow > 1) {
    var ids = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
    for (var i = 0; i < ids.length; i++) {
      existingIds[ids[i][0]] = i + 2; // 記錄其對應的 row index
    }
  }
  
  var newRows = [];
  var updateCount = 0;
  
  attempts.forEach(function(att) {
    var id = att.attemptId;
    var rowValues = [
      id,
      att.questionId || "",
      att.selectedAnswer || "",
      att.status || "",
      att.attemptTime || new Date().toISOString()
    ];
    
    if (existingIds[id]) {
      // 若已存在，則覆寫更新
      var targetRow = existingIds[id];
      sheet.getRange(targetRow, 1, 1, headers.length).setValues([rowValues]);
      updateCount++;
    } else {
      // 若不存在，加入待新增陣列
      newRows.push(rowValues);
    }
  });
  
  if (newRows.length > 0) {
    sheet.getRange(sheet.getLastRow() + 1, 1, newRows.length, headers.length).setValues(newRows);
  }
  
  return makeJsonOutput({ 
    status: "success", 
    inserted: newRows.length, 
    updated: updateCount, 
    message: "成功同步答題紀錄。新增: " + newRows.length + ", 更新: " + updateCount 
  });
}

/**
 * 3. 取得所有答題紀錄
 */
function getAttempts(ss) {
  var sheet = ss.getSheetByName("userAttempt");
  if (!sheet) {
    return makeJsonOutput({ status: "success", attempts: [] });
  }
  
  var lastRow = sheet.getLastRow();
  if (lastRow <= 1) {
    return makeJsonOutput({ status: "success", attempts: [] });
  }
  
  var data = sheet.getRange(2, 1, lastRow - 1, 5).getValues();
  var attempts = data.map(function(row) {
    return {
      attemptId: row[0],
      questionId: row[1],
      selectedAnswer: row[2],
      status: row[3],
      attemptTime: row[4]
    };
  });
  
  return makeJsonOutput({ status: "success", attempts: attempts });
}

/**
 * 4. 清除所有答題紀錄
 */
function clearAttempts(ss) {
  var sheet = ss.getSheetByName("userAttempt");
  if (sheet) {
    var lastRow = sheet.getLastRow();
    if (lastRow > 1) {
      sheet.deleteRows(2, lastRow - 1);
    }
  }
  return makeJsonOutput({ status: "success", message: "已成功清空所有答題紀錄" });
}
