/**
 * iPAS AI應用規劃師檢定系統 - 核心控制引擎 (app.js)
 */

// 1. 全域變數與狀態管理
let dbQuestions = [];        // 原始題庫 600 題
let dbTerms = [];            // 專有名詞大辭典庫
let currentCategoryFilter = 'all'; // 當前專有名詞篩選類別
let filteredQuestions = [];  // 當前選定等級的題庫 (300 題)
let currentQuestions = [];   // 當前作答題目 (篩選後)
let currentIndex = 0;        // 當前題目 index
let userAnswers = {};        // 當前練習/考卷的作答結果 { questionId: selectedOption }
let examTimer = null;        // 計時器 object
let examSecondsRemaining = 3600; // 模擬考剩餘秒數 (60分鐘)
let examMode = 'paper';      // 'paper' | 'mock' | 'errors'

// 本地快取金鑰名稱
const STORAGE_KEY_ATTEMPTS = 'ipas_attempts';
const STORAGE_KEY_ERRORS = 'ipas_error_book';
const STORAGE_KEY_GEMINI_KEY = 'gemini_api_key';
const STORAGE_KEY_GAS_URL = 'gas_url';
const STORAGE_KEY_EXAM_DATE = 'exam_date';
const STORAGE_KEY_LOCAL_PROXY = 'local_proxy_url';

// 考點關鍵字對照，用於動態生成標籤
const TAG_RULES = [
  { tags: "AI倫理與法案規範", keywords: ["隱私", "去識別化", "個資", "倫理", "基本法", "著作權", "法規", "規範", "金融機構", "偏誤", "歧視", "公平"] },
  { tags: "機器學習與特徵工程", keywords: ["Lasso", "正則化", "Regularization", "L1", "L2", "擬合", "偏差", "變異", "k-fold", "決策樹", "機器學習", "監督", "貝氏", "分群", "KNN", "特徵", "編碼", "SVM", "線性迴歸"] },
  { tags: "生成式AI技術與應用", keywords: ["LLM", "生成式", "Prompt", "提示詞", "幻覺", "RAG", "檢索增強", "Transformer", "微調", "Fine-tuning", "溫度", "Temperature", "Token", "Agent", "湧現"] },
  { tags: "數據工程與大數據特性", keywords: ["大數據", "ETL", "結構化", "Volume", "Velocity", "Variety", "資料庫", "清洗", "補值", "遺失值", "插補"] },
  { tags: "AI技術與感知領域", keywords: ["電腦視覺", "影像", "CNN", "辨識", "NLP", "自然語言", "語意", "語音", "推薦系統", "異常偵測", "預測"] }
];

// 2. DOM 節點初始化
const DOM = {
  btnOpenGlossary: document.getElementById('btn-open-glossary'),
  btnCloseGlossary: document.getElementById('btn-close-glossary'),
  glossaryModal: document.getElementById('glossary-modal'),
  inputGlossarySearch: document.getElementById('input-glossary-search'),
  glossaryCategories: document.getElementById('glossary-categories'),
  glossaryCardGrid: document.getElementById('glossary-card-grid'),

  btnSyncCloud: document.getElementById('btn-sync-cloud'),
  btnSettingsModal: document.getElementById('btn-settings-modal'),
  btnCloseSettings: document.getElementById('btn-close-settings'),
  btnSaveSettings: document.getElementById('btn-save-settings'),
  settingsModal: document.getElementById('settings-modal'),
  inputGeminiKey: document.getElementById('input-gemini-key'),
  inputGasUrl: document.getElementById('input-gas-url'),
  inputExamDate: document.getElementById('input-exam-date'),
  btnTestGemini: document.getElementById('btn-test-gemini'),
  inputLocalProxy: document.getElementById('input-local-proxy'),
  btnExportData: document.getElementById('btn-export-data'),
  btnImportData: document.getElementById('btn-import-data'),
  inputImportFile: document.getElementById('input-import-file'),
  
  subjectTag: document.getElementById('subject-tag'),
  quizTimer: document.getElementById('quiz-timer'),
  timerCounter: document.getElementById('timer-counter'),
  questionSourceInfo: document.getElementById('question-source-info'),
  questionTextContent: document.getElementById('question-text-content'),
  optionsContainer: document.getElementById('options-container'),
  
  btnPrevQuestion: document.getElementById('btn-prev-question'),
  btnNextQuestion: document.getElementById('btn-next-question'),
  btnSubmitExam: document.getElementById('btn-submit-exam'),
  btnAiExplain: document.getElementById('btn-ai-explain'),
  
  explanationContainer: document.getElementById('explanation-container'),
  explanationText: document.getElementById('explanation-text'),
  btnCloseExplanation: document.getElementById('btn-close-explanation'),
  
  selectLevel: document.getElementById('select-level'),
  selectMode: document.getElementById('select-mode'),
  selectPaper: document.getElementById('select-paper'),
  paperSelectGroup: document.getElementById('paper-select-group'),
  selectTag: document.getElementById('select-tag'),
  tagSelectGroup: document.getElementById('tag-select-group'),
  bentoGrid: document.getElementById('bento-grid'),
  
  statTotalAttempted: document.getElementById('stat-total-attempted'),
  statCorrectRate: document.getElementById('stat-correct-rate'),
  statProgressBar: document.getElementById('stat-progress-bar'),
  statErrorCount: document.getElementById('stat-error-count'),
  tagHeatmapCloud: document.getElementById('tag-heatmap-cloud')
};

// 3. 初始化載入
window.addEventListener('DOMContentLoaded', async () => {
  loadSettings();
  setupEventListeners();
  await loadQuestionsData();
  await loadTermsData();
});

// 載入 localStorage 設定
function loadSettings() {
  const apiKey = localStorage.getItem(STORAGE_KEY_GEMINI_KEY) || '';
  const gasUrl = localStorage.getItem(STORAGE_KEY_GAS_URL) || '';
  const examDate = localStorage.getItem(STORAGE_KEY_EXAM_DATE) || '2026-11-07';
  const localProxy = localStorage.getItem(STORAGE_KEY_LOCAL_PROXY) || '';
  DOM.inputGeminiKey.value = apiKey;
  DOM.inputGasUrl.value = gasUrl;
  DOM.inputExamDate.value = examDate;
  DOM.inputLocalProxy.value = localProxy;
  updateExamCountdown();
}

// 事件監聽綁定
function setupEventListeners() {
  // 專有名詞 Modal 開關與搜尋
  if (DOM.btnOpenGlossary) {
    DOM.btnOpenGlossary.addEventListener('click', () => {
      DOM.glossaryModal.classList.add('active');
      renderGlossaryCards();
    });
  }
  if (DOM.btnCloseGlossary) {
    DOM.btnCloseGlossary.addEventListener('click', () => DOM.glossaryModal.classList.remove('active'));
  }
  if (DOM.inputGlossarySearch) {
    DOM.inputGlossarySearch.addEventListener('input', () => renderGlossaryCards());
  }
  if (DOM.glossaryCategories) {
    DOM.glossaryCategories.addEventListener('click', (e) => {
      if (e.target.classList.contains('pill-btn')) {
        DOM.glossaryCategories.querySelectorAll('.pill-btn').forEach(btn => btn.classList.remove('active'));
        e.target.classList.add('active');
        currentCategoryFilter = e.target.dataset.cat;
        renderGlossaryCards();
      }
    });
  }

  // 設定 Modal 開關
  DOM.btnSettingsModal.addEventListener('click', () => DOM.settingsModal.classList.add('active'));
  DOM.btnCloseSettings.addEventListener('click', () => DOM.settingsModal.classList.remove('active'));
  DOM.btnSaveSettings.addEventListener('click', saveSettings);
  DOM.btnTestGemini.addEventListener('click', testGeminiKey);
  DOM.btnExportData.addEventListener('click', exportData);
  DOM.btnImportData.addEventListener('click', () => DOM.inputImportFile.click());
  DOM.inputImportFile.addEventListener('change', importData);
  
  // 等級與模式切換
  DOM.selectLevel.addEventListener('change', handleLevelChange);
  DOM.selectMode.addEventListener('change', handleModeChange);
  DOM.selectPaper.addEventListener('change', () => loadSelectedPaper());
  DOM.selectTag.addEventListener('change', () => loadSelectedTag());
  
  // 上下題導航
  DOM.btnPrevQuestion.addEventListener('click', () => navigateQuestion(-1));
  DOM.btnNextQuestion.addEventListener('click', () => navigateQuestion(1));
  
  // 交卷、AI詳解與同步
  DOM.btnSubmitExam.addEventListener('click', submitExam);
  DOM.btnAiExplain.addEventListener('click', triggerAiExplanation);
  DOM.btnCloseExplanation.addEventListener('click', () => DOM.explanationContainer.classList.remove('active'));
  DOM.btnSyncCloud.addEventListener('click', syncWithCloud);
}

// 儲存金鑰設定
function saveSettings() {
  const apiKey = DOM.inputGeminiKey.value.trim();
  const gasUrl = DOM.inputGasUrl.value.trim();
  const examDate = DOM.inputExamDate.value;
  const localProxy = DOM.inputLocalProxy.value.trim();
  
  localStorage.setItem(STORAGE_KEY_GEMINI_KEY, apiKey);
  localStorage.setItem(STORAGE_KEY_GAS_URL, gasUrl);
  localStorage.setItem(STORAGE_KEY_EXAM_DATE, examDate);
  localStorage.setItem(STORAGE_KEY_LOCAL_PROXY, localProxy);
  
  alert('設定已儲存！');
  DOM.settingsModal.classList.remove('active');
  updateExamCountdown();
}

// 測試 Gemini API 金鑰可用性
async function testGeminiKey() {
  const apiKey = DOM.inputGeminiKey.value.trim();
  const resultEl = document.getElementById('gemini-test-result');
  if (!apiKey) {
    resultEl.style.display = 'block';
    resultEl.style.color = 'var(--color-incorrect)';
    resultEl.innerText = '❌ 請先輸入 Gemini API Key！';
    return;
  }
  
  DOM.btnTestGemini.innerText = '測試中...';
  DOM.btnTestGemini.disabled = true;
  resultEl.style.display = 'block';
  resultEl.style.color = 'var(--text-secondary)';
  resultEl.innerText = '正在發送測試請求...';
  
  try {
    const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${apiKey}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        contents: [
          {
            parts: [
              { text: 'Hello' }
            ]
          }
        ],
        generationConfig: {
          maxOutputTokens: 5
        }
      })
    });
    
    if (!response.ok) {
      const errData = await response.json();
      throw new Error(errData.error?.message || 'API 請求失敗');
    }
    
    resultEl.style.color = 'var(--color-correct)';
    resultEl.innerText = '✅ 金鑰有效且可正常連線！';
  } catch (error) {
    console.error(error);
    resultEl.style.color = 'var(--color-incorrect)';
    resultEl.innerText = `❌ 測試失敗：${error.message}`;
  } finally {
    DOM.btnTestGemini.innerText = '測試金鑰';
    DOM.btnTestGemini.disabled = false;
  }
}

// 匯出答題紀錄與 AI 詳解為 JSON 備份檔
function exportData() {
  const attempts = localStorage.getItem(STORAGE_KEY_ATTEMPTS) || '{}';
  const errors = localStorage.getItem(STORAGE_KEY_ERRORS) || '[]';
  const examDate = localStorage.getItem(STORAGE_KEY_EXAM_DATE) || '2026-11-07';
  
  const backup = {
    attempts: JSON.parse(attempts),
    errors: JSON.parse(errors),
    examDate: examDate,
    exportTime: new Date().toISOString(),
    version: '1.0.0'
  };
  
  const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(backup, null, 2));
  const downloadAnchor = document.createElement('a');
  downloadAnchor.setAttribute("href", dataStr);
  downloadAnchor.setAttribute("download", `ipas_ai_exam_backup_${new Date().toISOString().slice(0,10)}.json`);
  document.body.appendChild(downloadAnchor);
  downloadAnchor.click();
  downloadAnchor.remove();
}

// 匯入備份的 JSON 檔案並合併至 LocalStorage
function importData(e) {
  const file = e.target.files[0];
  if (!file) return;
  
  const reader = new FileReader();
  reader.onload = function(event) {
    try {
      const backup = JSON.parse(event.target.result);
      if (!backup.attempts || !backup.errors) {
        throw new Error('無效的備份格式：缺少 attempts 或 errors 屬性。');
      }
      
      // 合併答題記錄
      const currentAttempts = JSON.parse(localStorage.getItem(STORAGE_KEY_ATTEMPTS)) || {};
      const newAttempts = Object.assign({}, currentAttempts, backup.attempts);
      localStorage.setItem(STORAGE_KEY_ATTEMPTS, JSON.stringify(newAttempts));
      
      // 合併錯題本
      const currentErrors = JSON.parse(localStorage.getItem(STORAGE_KEY_ERRORS)) || [];
      const newErrors = Array.from(new Set([...currentErrors, ...backup.errors]));
      localStorage.setItem(STORAGE_KEY_ERRORS, JSON.stringify(newErrors));
      
      if (backup.examDate) {
        localStorage.setItem(STORAGE_KEY_EXAM_DATE, backup.examDate);
        DOM.inputExamDate.value = backup.examDate;
      }
      
      alert('🎉 備份資料匯入並合併成功！正在重新載入畫面...');
      window.location.reload();
    } catch (err) {
      alert(`❌ 匯入失敗：${err.message}`);
    }
  };
  reader.readAsText(file);
}

// 更新首頁考試日期倒數
function updateExamCountdown() {
  const examDateStr = localStorage.getItem(STORAGE_KEY_EXAM_DATE) || '2026-11-07';
  const countdownTextEl = document.getElementById('countdown-text');
  if (!countdownTextEl) return;
  
  const examDate = new Date(examDateStr + 'T00:00:00');
  const today = new Date();
  
  // 重設為午夜以精確計算天數差
  const d1 = new Date(examDate.getFullYear(), examDate.getMonth(), examDate.getDate());
  const d2 = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  
  const diffTime = d1 - d2;
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  
  const parts = examDateStr.split('-');
  const displayDate = parts.length === 3 ? `${parts[0]} 年 ${parseInt(parts[1])} 月 ${parseInt(parts[2])} 日` : examDateStr;
  
  if (diffDays > 0) {
    countdownTextEl.innerHTML = `倒數衝刺：距離 <strong>${displayDate}</strong> 考試還有 <strong style="color: var(--secondary); text-shadow: 0 0 8px var(--secondary-glow); font-size: 16px;">${diffDays}</strong> 天`;
  } else if (diffDays === 0) {
    countdownTextEl.innerHTML = `🎉 <strong>今日即是考試日 (${displayDate})！祝您金榜題名！</strong>`;
  } else {
    countdownTextEl.innerHTML = `🎉 <strong>${displayDate} 考試已順利完成！</strong>`;
  }
}

// 等級切換處理
function handleLevelChange() {
  filterQuestionsByLevel();
  populatePaperDropdown();
  populateTagDropdown();
  handleModeChange();
}

// 依據鑑定等級過濾題庫
function filterQuestionsByLevel() {
  const level = DOM.selectLevel.value;
  if (level === 'prime') {
    filteredQuestions = dbQuestions.filter(q => q.questionId.includes('PRIME'));
  } else if (level === 'inter') {
    filteredQuestions = dbQuestions.filter(q => q.questionId.includes('INTER'));
  } else {
    filteredQuestions = dbQuestions;
  }
}

// 4. 題庫資料加載與標籤生成
async function loadQuestionsData() {
  try {
    const response = await fetch('questions.json?v=' + Date.now());
    if (!response.ok) throw new Error('題庫載入失敗，請確認 questions.json 是否存在。');
    dbQuestions = await response.json();
    
    // 沿用 questions.json 內已完成的精確標籤
    dbQuestions.forEach(q => {
      if (!q.tags) q.tags = "機器學習概念";
    });
    
    // 根據等級進行首次過濾
    filterQuestionsByLevel();
    
    // 初始化歷屆考卷選單
    populatePaperDropdown();
    
    // 初始化專題分類選單
    populateTagDropdown();
    
    // 預設加載第一張試卷
    handleModeChange();
    
  } catch (error) {
    console.error(error);
    DOM.questionTextContent.innerText = error.message;
  }
}

// 初始化歷屆考卷選單
function populatePaperDropdown() {
  DOM.selectPaper.innerHTML = '';
  
  // 取得所有不重複的 來源 + 科目
  const papers = {};
  filteredQuestions.forEach(q => {
    const key = `${q.source} - ${getSubjectName(q.subject)}`;
    if (!papers[key]) {
      papers[key] = { source: q.source, subject: q.subject };
    }
  });
  
  Object.keys(papers).sort().forEach(key => {
    const option = document.createElement('option');
    option.value = JSON.stringify(papers[key]);
    option.innerText = key;
    DOM.selectPaper.appendChild(option);
  });
}

function getSubjectName(subjCode) {
  if (subjCode === 'Subject_AI_Fundamentals') return '人工智慧基礎概論';
  if (subjCode === 'Subject_Generative_AI') return '生成式AI應用與規劃';
  if (subjCode === 'Subject_AI_Tech_App') return '人工智慧技術應用與規劃';
  if (subjCode === 'Subject_BigData_Analysis') return '大數據處理分析與應用';
  if (subjCode === 'Subject_MachineLearning_App') return '機器學習技術與應用';
  return subjCode;
}

// 初始化專題分類選單
function populateTagDropdown() {
  DOM.selectTag.innerHTML = '';
  
  // 統計各 Tag 數量
  const tagCounts = {};
  filteredQuestions.forEach(q => {
    tagCounts[q.tags] = (tagCounts[q.tags] || 0) + 1;
  });
  
  // 按照數量多到少排序
  const sortedTags = Object.keys(tagCounts).sort((a, b) => tagCounts[b] - tagCounts[a]);
  
  sortedTags.forEach(tag => {
    const count = tagCounts[tag];
    const option = document.createElement('option');
    option.value = tag;
    option.innerText = `${tag} (${count} 題)`;
    DOM.selectTag.appendChild(option);
  });
}

// C. 考點專題分類練習
function loadSelectedTag() {
  if (DOM.selectTag.options.length === 0) return;
  const selectedTag = DOM.selectTag.value;
  
  currentQuestions = filteredQuestions.filter(q => q.tags === selectedTag);
  currentIndex = 0;
  
  const attempts = getSavedAttempts();
  currentQuestions.forEach(q => {
    if (attempts[q.questionId]) {
      userAnswers[q.questionId] = attempts[q.questionId].selectedAnswer;
    }
  });
  
  updateQuizView();
}

// 5. 模式切換邏輯
function handleModeChange() {
  examMode = DOM.selectMode.value;
  clearInterval(examTimer);
  DOM.quizTimer.style.display = 'none';
  DOM.btnSubmitExam.style.display = 'none';
  DOM.btnAiExplain.style.display = 'none';
  DOM.explanationContainer.classList.remove('active');
  userAnswers = {};
  
  if (examMode === 'paper') {
    DOM.paperSelectGroup.style.display = 'block';
    DOM.tagSelectGroup.style.display = 'none';
    loadSelectedPaper();
  } else if (examMode === 'tags') {
    DOM.paperSelectGroup.style.display = 'none';
    DOM.tagSelectGroup.style.display = 'block';
    loadSelectedTag();
  } else if (examMode === 'mock') {
    DOM.paperSelectGroup.style.display = 'none';
    DOM.tagSelectGroup.style.display = 'none';
    startMockExam();
  } else if (examMode === 'errors') {
    DOM.paperSelectGroup.style.display = 'none';
    DOM.tagSelectGroup.style.display = 'none';
    loadErrorBook();
  }
}

// A. 歷屆試題練習
function loadSelectedPaper() {
  if (DOM.selectPaper.options.length === 0) return;
  const paperInfo = JSON.parse(DOM.selectPaper.value);
  
  currentQuestions = filteredQuestions.filter(q => q.source === paperInfo.source && q.subject === paperInfo.subject);
  currentIndex = 0;
  
  // 載入使用者已有的歷史作答答案 (如果有)
  const attempts = getSavedAttempts();
  currentQuestions.forEach(q => {
    if (attempts[q.questionId]) {
      userAnswers[q.questionId] = attempts[q.questionId].selectedAnswer;
    }
  });
  
  updateQuizView();
}

// B. 50 題計時模擬考
function startMockExam() {
  // 自動判斷目前載入的題庫包含哪些科目
  const subjectsInDb = [...new Set(filteredQuestions.map(q => q.subject))];
  
  // 篩選初級與中級科目
  const interSubjs = ['Subject_AI_Tech_App', 'Subject_BigData_Analysis', 'Subject_MachineLearning_App'];
  const hasInter = subjectsInDb.some(s => interSubjs.includes(s));
  
  if (hasInter) {
    // 中級模擬考：科目一抽17題，科目二抽17題，科目三抽16題
    const sub1 = filteredQuestions.filter(q => q.subject === 'Subject_AI_Tech_App');
    const sub2 = filteredQuestions.filter(q => q.subject === 'Subject_BigData_Analysis');
    const sub3 = filteredQuestions.filter(q => q.subject === 'Subject_MachineLearning_App');
    
    if (sub1.length < 17 || sub2.length < 17 || sub3.length < 16) {
      alert('中級題庫數量不足以生成模擬考卷！');
      return;
    }
    
    const s1 = sub1.sort(() => 0.5 - Math.random()).slice(0, 17);
    const s2 = sub2.sort(() => 0.5 - Math.random()).slice(0, 17);
    const s3 = sub3.sort(() => 0.5 - Math.random()).slice(0, 16);
    currentQuestions = [...s1, ...s2, ...s3].sort(() => 0.5 - Math.random());
  } else {
    // 初級模擬考：各抽 25 題
    const sub1 = filteredQuestions.filter(q => q.subject === 'Subject_AI_Fundamentals');
    const sub2 = filteredQuestions.filter(q => q.subject === 'Subject_Generative_AI');
    
    if (sub1.length < 25 || sub2.length < 25) {
      alert('初級題庫數量不足以生成模擬考卷！');
      return;
    }
    
    const s1 = sub1.sort(() => 0.5 - Math.random()).slice(0, 25);
    const s2 = sub2.sort(() => 0.5 - Math.random()).slice(0, 25);
    currentQuestions = [...s1, ...s2].sort(() => 0.5 - Math.random());
  }
  
  currentIndex = 0;
  userAnswers = {}; // 模擬考不預填答案
  
  // 啟動計時器 (60 分鐘)
  examSecondsRemaining = 3600;
  DOM.quizTimer.style.display = 'flex';
  DOM.timerCounter.innerText = "60:00";
  DOM.btnSubmitExam.style.display = 'inline-flex';
  
  examTimer = setInterval(() => {
    examSecondsRemaining--;
    if (examSecondsRemaining <= 0) {
      clearInterval(examTimer);
      alert('考試時間到！系統已為您自動交卷。');
      submitExam();
    } else {
      const mins = Math.floor(examSecondsRemaining / 60);
      const secs = examSecondsRemaining % 60;
      DOM.timerCounter.innerText = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
  }, 1000);
  
  updateQuizView();
}

// C. 個人錯題本
function loadErrorBook() {
  const errorIds = getSavedErrors();
  currentQuestions = filteredQuestions.filter(q => errorIds.includes(q.questionId));
  currentIndex = 0;
  
  if (currentQuestions.length === 0) {
    DOM.subjectTag.innerText = "錯題本";
    DOM.questionSourceInfo.innerText = "";
    DOM.questionTextContent.innerText = "您的錯題本目前是空的！太棒了，請繼續保持！";
    DOM.optionsContainer.innerHTML = "";
    DOM.bentoGrid.innerHTML = "";
    updateStatsAndHeatmap();
    return;
  }
  
  // 錯題本內預填上次選錯的答案
  const attempts = getSavedAttempts();
  currentQuestions.forEach(q => {
    if (attempts[q.questionId]) {
      userAnswers[q.questionId] = attempts[q.questionId].selectedAnswer;
    }
  });
  
  updateQuizView();
}

// 6. UI 題目呈現渲染
function updateQuizView() {
  if (currentQuestions.length === 0) return;
  const q = currentQuestions[currentIndex];
  
  DOM.subjectTag.innerText = getSubjectName(q.subject);
  DOM.questionSourceInfo.innerText = `${q.source} - 第 ${q.questionNo} 題 (考點: ${q.tags})`;
  DOM.questionTextContent.innerText = q.questionText;
  
  // 顯示 AI 解析按鈕 (練習模式或錯題模式直接顯示；模擬考模式交卷後才顯示)
  const isExamSubmitted = (examMode === 'mock' && !examTimer);
  if (examMode !== 'mock' || isExamSubmitted) {
    DOM.btnAiExplain.style.display = 'inline-flex';
  } else {
    DOM.btnAiExplain.style.display = 'none';
  }
  
  // 渲染選項
  DOM.optionsContainer.innerHTML = '';
  const options = [
    { key: 'A', text: q.optionA },
    { key: 'B', text: q.optionB },
    { key: 'C', text: q.optionC },
    { key: 'D', text: q.optionD }
  ];
  
  options.forEach(opt => {
    if (!opt.text) return; // 避免渲染空選項
    
    const div = document.createElement('div');
    div.className = 'option-item';
    div.innerHTML = `
      <span class="option-prefix">${opt.key}</span>
      <span class="option-text">${opt.text}</span>
    `;
    
    // 檢查作答與正誤狀態
    const selected = userAnswers[q.questionId];
    
    // 如果是普通練習模式、錯題模式、或是模擬考交卷後，顯示正誤回饋
    if (examMode !== 'mock' || isExamSubmitted) {
      if (opt.key === q.correctAnswer) {
        div.classList.add('correct'); // 標準答案顯示綠色
      } else if (selected === opt.key) {
        div.classList.add('incorrect'); // 選錯的答案顯示紅色
      } else if (selected === opt.key) {
        div.classList.add('selected');
      }
    } else {
      // 模擬考作答中，僅顯示藍色已選狀態
      if (selected === opt.key) {
        div.classList.add('selected');
      }
    }
    
    div.addEventListener('click', () => selectOption(opt.key));
    DOM.optionsContainer.appendChild(div);
  });
  
  // 渲染解析內容
  const savedAttempts = getSavedAttempts();
  const attempt = savedAttempts[q.questionId];
  
  // 優先使用 questions.json 預載好的解析，若無則使用個人作答紀錄中的解析
  const availableExplanation = q.explanation || (attempt && attempt.explanation) || "";
  
  // 只有當使用者已作答 (attempt 存在) 且解析存在時，在練習/錯題模式或模擬考交卷後自動展開解析
  if (attempt && availableExplanation && (examMode !== 'mock' || isExamSubmitted)) {
    DOM.explanationText.innerHTML = availableExplanation;
    DOM.explanationContainer.classList.add('active');
  } else {
    DOM.explanationContainer.classList.remove('active');
  }
  
  // 更新 Bento 作答卡與統計
  renderBentoGrid();
  updateStatsAndHeatmap();
}

// 選擇答案
function selectOption(optionKey) {
  // 如果是模擬考且已交卷，禁止修改答案
  if (examMode === 'mock' && !examTimer) return;
  
  const q = currentQuestions[currentIndex];
  userAnswers[q.questionId] = optionKey;
  
  // 練習模式與錯題本模式，立刻判定對錯並儲存紀錄
  if (examMode !== 'mock') {
    const isCorrect = optionKey === q.correctAnswer;
    saveAttempt(q.questionId, optionKey, isCorrect ? 'correct' : 'incorrect');
    
    // 錯題本動態管理
    if (!isCorrect) {
      addError(q.questionId);
    } else {
      // 如果答對了，且處於錯題本模式中，自動從錯題本移出
      if (examMode === 'errors') {
        removeError(q.questionId);
        // 移出後重新加載錯題本
        setTimeout(() => {
          loadErrorBook();
        }, 800);
      } else {
        removeError(q.questionId);
      }
    }
  }
  
  updateQuizView();
}

// 導航切換
function navigateQuestion(direction) {
  const newIndex = currentIndex + direction;
  if (newIndex >= 0 && newIndex < currentQuestions.length) {
    currentIndex = newIndex;
    updateQuizView();
  }
}

// 7. Bento Grid 答題卡生成
function renderBentoGrid() {
  DOM.bentoGrid.innerHTML = '';
  const attempts = getSavedAttempts();
  const isExamSubmitted = (examMode === 'mock' && !examTimer);
  
  currentQuestions.forEach((q, idx) => {
    const cell = document.createElement('div');
    cell.className = 'grid-cell';
    cell.innerText = idx + 1;
    
    if (idx === currentIndex) {
      cell.classList.add('current');
    }
    
    // 決定方格背景顏色
    const selected = userAnswers[q.questionId];
    if (examMode === 'mock' && !isExamSubmitted) {
      // 模擬考作答中：僅標記藍色已選
      if (selected) cell.classList.add('answered');
    } else {
      // 練習模式或模擬考交卷後：標記綠(對)或紅(錯)
      const attempt = attempts[q.questionId];
      if (attempt) {
        if (attempt.status === 'correct') cell.classList.add('correct');
        else if (attempt.status === 'incorrect') cell.classList.add('incorrect');
      } else if (selected) {
        // 如果有選擇但未寫入紀錄 (通常模擬考未交卷前)
        const isCorrect = selected === q.correctAnswer;
        if (isCorrect) cell.classList.add('correct');
        else cell.classList.add('incorrect');
      }
    }
    
    cell.addEventListener('click', () => {
      currentIndex = idx;
      updateQuizView();
    });
    DOM.bentoGrid.appendChild(cell);
  });
}

// 8. 模擬考交卷結算
function submitExam() {
  if (!confirm('您確定要交卷嗎？系統將為您核對分數。')) return;
  
  clearInterval(examTimer);
  examTimer = null; // 標記為已交卷
  DOM.quizTimer.style.display = 'none';
  DOM.btnSubmitExam.style.display = 'none';
  
  // 計算分數並將錯題加入錯題本，答對的紀錄寫入
  let correctCount = 0;
  currentQuestions.forEach(q => {
    const selected = userAnswers[q.questionId];
    const isCorrect = selected === q.correctAnswer;
    
    if (selected) {
      saveAttempt(q.questionId, selected, isCorrect ? 'correct' : 'incorrect');
      if (isCorrect) correctCount++;
      else addError(q.questionId);
    } else {
      // 未作答視同答錯
      saveAttempt(q.questionId, '', 'incorrect');
      addError(q.questionId);
    }
  });
  
  const score = Math.round((correctCount / currentQuestions.length) * 100);
  alert(`📊 模擬考交卷成功！\n\n得分：${score} 分 (及格標準：70分)\n答對題數：${correctCount} / ${currentQuestions.length}`);
  
  currentIndex = 0;
  updateQuizView();
}

// 9. 本地儲存 Helper
function getSavedAttempts() {
  return JSON.parse(localStorage.getItem(STORAGE_KEY_ATTEMPTS)) || {};
}

function saveAttempt(questionId, selectedAnswer, status, explanation = "") {
  const attempts = getSavedAttempts();
  
  // 如果已存在且有解析，保留原本的解析，避免重複請求 Gemini
  const existingExp = (attempts[questionId] && attempts[questionId].explanation) ? attempts[questionId].explanation : "";
  
  attempts[questionId] = {
    attemptId: `ATT_${questionId}_${Date.now()}`,
    questionId: questionId,
    selectedAnswer: selectedAnswer,
    status: status,
    attemptTime: new Date().toISOString(),
    explanation: explanation || existingExp
  };
  localStorage.setItem(STORAGE_KEY_ATTEMPTS, JSON.stringify(attempts));
}

function getSavedErrors() {
  return JSON.parse(localStorage.getItem(STORAGE_KEY_ERRORS)) || [];
}

function addError(questionId) {
  const errors = getSavedErrors();
  if (!errors.includes(questionId)) {
    errors.push(questionId);
    localStorage.setItem(STORAGE_KEY_ERRORS, JSON.stringify(errors));
  }
}

function removeError(questionId) {
  let errors = getSavedErrors();
  errors = errors.filter(id => id !== questionId);
  localStorage.setItem(STORAGE_KEY_ERRORS, JSON.stringify(errors));
}

// 10. 數據統計與考點熱度圖更新
function updateStatsAndHeatmap() {
  const attempts = getSavedAttempts();
  const errors = getSavedErrors();
  
  // A. 學習指標計算
  const totalQuestions = filteredQuestions.length;
  // 過濾出屬於當前等級的已作答記錄
  const attemptedIds = Object.keys(attempts).filter(qId => 
    filteredQuestions.some(q => q.questionId === qId)
  );
  const attemptedCount = attemptedIds.length;
  
  DOM.statTotalAttempted.innerText = `${attemptedCount} / ${totalQuestions}`;
  
  // 過濾出當前等級的錯題本數量
  const currentErrors = errors.filter(qId => 
    filteredQuestions.some(q => q.questionId === qId)
  );
  DOM.statErrorCount.innerText = `${currentErrors.length} 題`;
  
  // 計算正確率
  let correctCount = 0;
  attemptedIds.forEach(id => {
    if (attempts[id].status === 'correct') correctCount++;
  });
  
  const accuracy = attemptedCount > 0 ? Math.round((correctCount / attemptedCount) * 100) : 0;
  DOM.statCorrectRate.innerText = `${accuracy}%`;
  
  // 更新進度條
  const progressPercent = totalQuestions > 0 ? (attemptedCount / totalQuestions) * 100 : 0;
  DOM.statProgressBar.style.width = `${progressPercent}%`;
  
  // B. 錯題考點熱度圖生成
  DOM.tagHeatmapCloud.innerHTML = '';
  
  // 統計當前等級所有錯題的 Tag 頻率
  const tagCounts = {};
  currentErrors.forEach(qId => {
    const q = filteredQuestions.find(item => item.questionId === qId);
    if (q && q.tags) {
      tagCounts[q.tags] = (tagCounts[q.tags] || 0) + 1;
    }
  });
  
  // 渲染標籤
  Object.keys(tagCounts).forEach(tag => {
    const count = tagCounts[tag];
    const span = document.createElement('span');
    span.className = 'tag-badge';
    span.innerText = `${tag} (${count})`;
    
    // 如果該考點錯超過 3 次，顯示高危發光紅色
    if (count >= 3) {
      span.classList.add('high-freq');
    }
    DOM.tagHeatmapCloud.appendChild(span);
  });
  
  if (currentErrors.length === 0) {
    DOM.tagHeatmapCloud.innerHTML = '<span style="font-size:12px; color:var(--text-secondary);">暫無錯題，無考點熱度數據。</span>';
  }
}

// 11. AI 詳解助手 (Gemini API 串接)
async function triggerAiExplanation() {
  if (currentQuestions.length === 0) return;
  const q = currentQuestions[currentIndex];
  
  // 優先檢查是否有預載詳解 (questions.json) 或歷史詳解 (localStorage)
  const savedAttempts = getSavedAttempts();
  const attempt = savedAttempts[q.questionId];
  const existingExplanation = q.explanation || (attempt && attempt.explanation) || '';
  
  if (existingExplanation) {
    DOM.explanationText.innerHTML = existingExplanation;
    DOM.explanationContainer.classList.add('active');
    
    // 如果尚未將此解析同步至 localStorage，進行補存，以維持作答紀錄與解析的連動
    const currentAnswer = userAnswers[q.questionId] || '';
    const currentStatus = attempt ? attempt.status : (currentAnswer ? (currentAnswer === q.correctAnswer ? 'correct' : 'incorrect') : 'incorrect');
    
    saveAttempt(q.questionId, currentAnswer, currentStatus, existingExplanation);
    return;
  }

  const apiKey = localStorage.getItem(STORAGE_KEY_GEMINI_KEY);
  const localProxyUrl = localStorage.getItem(STORAGE_KEY_LOCAL_PROXY);
  if (!apiKey && !localProxyUrl) {
    alert('請先點選右上角 [⚙️ 設定] 配置您的 Gemini API Key 或本地 AI 代理服務 URL！');
    DOM.settingsModal.classList.add('active');
    return;
  }
  
  DOM.explanationText.innerText = '正在呼叫 AI 進行深度解析，請稍候...';
  DOM.explanationContainer.classList.add('active');
  
  // 建構 Prompt
  const promptText = `你是一位專業的 iPAS AI應用規劃師能力鑑定導師。
本解題助手受開源專案「李宏毅.skill (https://github.com/voidful/hung-yi-lee-skill)」啟發，旨在運用李宏毅老師的機器學習與生成式 AI 教學思維進行深入淺出的解析。

請詳細解析以下這道選擇題，並引導學生理解：

題目：${q.questionText}
選項：
(A) ${q.optionA}
(B) ${q.optionB}
(C) ${q.optionC}
(D) ${q.optionD}

標準答案：${q.correctAnswer}

解說時，請遵循以下李宏毅老師的「知識傳授與直覺引導」框架：
1. **直覺先行與概念拆解**：
   - 不要直接丟出複雜公式或生硬定義。請先用一句話（一言以蔽之）點出這題的核心概念。
   - 遇到難懂的名詞，用最通俗易懂的日常比喻（例如神奇寶貝、抓寶等）將其簡化，說明「這個技術其實就是…而已」，拆解資訊黑話。
2. **引導思維 genealogy**：
   - 說明為什麼會有這個問題（怎麼辦呢？），以及這個解決方法是怎麼被想出來的。
3. **結構化解析**：
   - **核心考點說明**：明確指出該題的知識領域。
   - **正確答案解析**：解釋為什麼選 ${q.correctAnswer} 是最合理的。
   - **其他選項剖析**：逐一簡短說明為什麼其他選項不正確或不適用。
   - **衝刺心法**：用最精煉的一句話，幫助學生牢記這個觀念。

請使用繁體中文回答，排版清晰美觀，使用 HTML 標籤（如 <strong>, <p>, <ul>, <li>, <br> 等）進行格式化，以便在網頁上完美呈現，但「不要」包覆 Markdown 的 \`\`\`html 標籤。`;

  try {
    let explanationHtml = '';
    
    if (localProxyUrl) {
      // 使用本地 model-hub-agent (Agent OS) 處理
      const response = await fetch(localProxyUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          objective: promptText,
          tier: 'high',
          code_context: 'skipped', // 跳過本地 CodeGraph 掃描以節省時間
          tags: ['realtime'],       // 標記為即時任務以加速執行
          schema: {
            type: "object",
            properties: {
              explanation: { type: "string" }
            },
            required: ["explanation"]
          }
        })
      });
      
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || '本地代理伺服器連線失敗');
      }
      
      const resData = await response.json();
      if (!resData.success) throw new Error(resData.error || '本地代理執行失敗');
      
      // 容錯機制：如果 data 是字串，或者沒有 explanation 屬性
      if (resData.data && typeof resData.data === 'object' && resData.data.explanation) {
        explanationHtml = resData.data.explanation;
      } else if (resData.data && typeof resData.data === 'string') {
        explanationHtml = resData.data;
      } else {
        explanationHtml = resData.data ? JSON.stringify(resData.data) : JSON.stringify(resData);
      }
    } else {
      // 使用瀏覽器端直接連線 Gemini API 處理
      const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${apiKey}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          contents: [
            {
              parts: [
                { text: promptText }
              ]
            }
          ],
          generationConfig: {
            temperature: 0.2
          }
        })
      });
      
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error?.message || 'API 請求失敗');
      }
      
      const resData = await response.json();
      explanationHtml = resData.candidates[0].content.parts[0].text;
    }
    
    // 清除潛在的 markdown html 包裝
    explanationHtml = explanationHtml.replace(/```html/g, '').replace(/```/g, '').trim();
    
    // 更新顯示與本地快取
    DOM.explanationText.innerHTML = explanationHtml;
    
    const attempts = getSavedAttempts();
    if (attempts[q.questionId]) {
      saveAttempt(q.questionId, userAnswers[q.questionId] || '', attempts[q.questionId].status, explanationHtml);
    } else {
      // 若尚未作答但點選解析，寫入空作答紀錄
      saveAttempt(q.questionId, '', 'incorrect', explanationHtml);
    }
    
  } catch (error) {
    console.error(error);
    DOM.explanationText.innerHTML = `<span style="color:var(--color-incorrect);">❌ AI 解析出錯：${error.message}</span>`;
  }
}

// 4.1 專有名詞大辭典資料加載與渲染
async function loadTermsData() {
  try {
    const response = await fetch('terms.json?v=' + Date.now());
    if (response.ok) {
      dbTerms = await response.json();
      console.log(`Successfully loaded ${dbTerms.length} glossary terms.`);
    }
  } catch (error) {
    console.warn('terms.json 載入失敗，使用預設靜態詞彙', error);
  }
}

// 渲染專有名詞 Bento 卡片
function renderGlossaryCards() {
  if (!DOM.glossaryCardGrid) return;

  const searchQuery = (DOM.inputGlossarySearch ? DOM.inputGlossarySearch.value.trim().toLowerCase() : '');
  
  const filteredTerms = dbTerms.filter(t => {
    // 類別過濾
    const matchCat = (currentCategoryFilter === 'all' || t.category === currentCategoryFilter);
    // 關鍵字搜尋過濾
    const matchQuery = !searchQuery || 
      t.term.toLowerCase().includes(searchQuery) || 
      t.termZh.toLowerCase().includes(searchQuery) || 
      t.definition.toLowerCase().includes(searchQuery) ||
      (t.keyPoints && t.keyPoints.toLowerCase().includes(searchQuery));
    return matchCat && matchQuery;
  });

  if (filteredTerms.length === 0) {
    DOM.glossaryCardGrid.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: var(--text-secondary);">
        🔍 找不到符合「<strong>${searchQuery}</strong>」的專有名詞。<br>請嘗試切換類別或輸入其他關鍵字。
      </div>
    `;
    return;
  }

  DOM.glossaryCardGrid.innerHTML = filteredTerms.map(t => {
    const relCount = t.relatedQuestions ? t.relatedQuestions.length : 0;
    return `
      <div class="glossary-card">
        <div>
          <div class="glossary-card-header">
            <div class="glossary-title-group">
              <h4>${t.term}</h4>
              <div class="term-zh">${t.termZh}</div>
            </div>
            <span class="glossary-badge">${t.category}</span>
          </div>
          <div class="glossary-definition" style="margin-top: 10px;">
            💡 <strong>觀念定義：</strong>${t.definition}
          </div>
          ${t.keyPoints ? `<div class="glossary-keypoints" style="margin-top: 8px;">📌 <strong>考試重點：</strong>${t.keyPoints}</div>` : ''}
        </div>
        
        <div class="glossary-footer">
          <span style="font-size: 11px; color: var(--text-secondary);">
            包含此考點：<strong>${relCount}</strong> 道題目
          </span>
          ${relCount > 0 ? `
            <button class="btn-practice-term" onclick="practiceTermQuestions('${t.id}')">
              <span>🎯</span> 練習相關試題
            </button>
          ` : ''}
        </div>
      </div>
    `;
  }).join('');
}

// 點選專有名詞按鈕，跳轉至題目作答區練習關聯題目
window.practiceTermQuestions = function(termId) {
  const term = dbTerms.find(t => t.id === termId);
  if (!term || !term.relatedQuestions || term.relatedQuestions.length === 0) {
    alert('該專有名詞尚無關聯試題。');
    return;
  }

  // 關閉 Modal
  if (DOM.glossaryModal) DOM.glossaryModal.classList.remove('active');

  // 找出題庫中的關聯題目物件
  const relQids = term.relatedQuestions.map(rq => rq.questionId);
  const matchedQuestions = dbQuestions.filter(q => relQids.includes(q.questionId));

  if (matchedQuestions.length === 0) {
    alert('題庫中找不到該名詞對應之完整試題。');
    return;
  }

  // 設定當前題目並切換視圖
  currentQuestions = matchedQuestions;
  currentIndex = 0;
  userAnswers = {};

  // 更新介面 UI
  DOM.subjectTag.innerText = `專題：${term.term} (${term.termZh})`;
  DOM.questionTextContent.style.color = 'var(--text-primary)';
  
  renderCurrentQuestion();
  renderBentoGrid();

  alert(`🎯 已為您加載【${term.term}】相關的 ${matchedQuestions.length} 道考古試題，開始練習！`);
};

// 12. 雲端同步邏輯 (與 Google Sheets GAS 通訊)
async function syncWithCloud() {
  const gasUrl = localStorage.getItem(STORAGE_KEY_GAS_URL);
  if (!gasUrl) {
    alert('請先點選右上角 [⚙️ 設定] 配置您的 Google Sheets GAS Web App URL！');
    DOM.settingsModal.classList.add('active');
    return;
  }
  
  const attemptsMap = getSavedAttempts();
  const attemptsList = Object.values(attemptsMap);
  
  if (attemptsList.length === 0) {
    alert('本地尚無答題紀錄可進行同步。');
    return;
  }
  
  DOM.btnSyncCloud.innerText = '🔄 同步中...';
  DOM.btnSyncCloud.disabled = true;
  
  try {
    const response = await fetch(gasUrl, {
      method: 'POST',
      body: JSON.stringify({
        action: 'submitAttempts',
        payload: attemptsList
      })
    });
    
    if (!response.ok) throw new Error('CORS 或是 GAS 伺服器回傳出錯');
    const resJson = await response.json();
    
    if (resJson.status === 'success') {
      alert(`🎉 雲端同步完成！\n\n${resJson.message}`);
    } else {
      throw new Error(resJson.message);
    }
    
  } catch (error) {
    console.error(error);
    alert(`❌ 同步失敗：${error.message}\n\n請確認您的 GAS 權限設定（須為 Anyone）且無網域 CORS 問題。`);
  } finally {
    DOM.btnSyncCloud.innerText = '🔄 雲端同步';
    DOM.btnSyncCloud.disabled = false;
  }
}
