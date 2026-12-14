/*!
 * KnowFlow 企业知识库 —— 纯静态前端（原生 JS，无构建工具、无外部依赖）
 *
 * 代码分层（自上而下）：
 *   1. CONFIG        常量与限制
 *   2. 基础工具       DOM / 格式化 / 小函数
 *   3. tokenStore     Token 管理（localStorage）
 *   4. apiRequest     统一 fetch 封装：鉴权头、JSON、响应解析、HTTP 错误、统一错误体
 *   5. api            按后端契约列出的接口，只做路径与参数组装
 *   6. 视图层         authView / appView / taskView / searchView / ragView，各自管理五种状态
 *   7. session        登录状态
 *   8. createTaskPoller 任务轮询（递归 setTimeout，请求不重叠，可随时 stop）
 *   9. controllers    认证、上传、检索、问答的业务流程
 *  10. bootstrap      事件绑定 + 恢复登录态
 *
 * 约定：
 *   - 接口路径与字段严格按后端契约，不额外假设其他接口或字段；
 *   - 所有用户内容一律用 textContent 渲染，不拼接 HTML。
 */
(function () {
  'use strict';

  /* ============================================================
   * 1. 配置
   * ============================================================ */

  const CONFIG = {
    tokenKey: 'knowflow_token',
    pollIntervalMs: 1000,          // 轮询间隔 1 秒
    pollTimeoutMs: 120000,         // 超过 120 秒视为超时
    pdfMaxBytes: 20 * 1024 * 1024, // PDF 上限 20MB
    searchTopK: { min: 1, max: 20, fallback: 3 },
    ragTopK: { min: 1, max: 10, fallback: 3 }
  };

  // 按钮在空闲状态下的文案（loading 结束后恢复用）
  const BUTTON_TEXT = {
    login: '登录',
    register: '注册并登录',
    upload: '上传并处理',
    search: '开始检索',
    ask: '提问'
  };

  /* ============================================================
   * 2. 基础工具
   * ============================================================ */

  function byId(id) {
    return document.getElementById(id);
  }

  function clearElement(element) {
    while (element.firstChild) element.removeChild(element.firstChild);
  }

  /** 生成一个信息小标签（文档 #1 / 切片 #0 / 相关度 0.930） */
  function createChip(text, extraClass) {
    const chip = document.createElement('span');
    chip.className = extraClass ? 'chip ' + extraClass : 'chip';
    chip.textContent = text;
    return chip;
  }

  const format = {
    /** 文档 id、切片序号等，缺失时显示占位符 */
    id(value) {
      return (value === undefined || value === null || value === '') ? '—' : String(value);
    },
    /** 相关度保留 3 位小数 */
    score(value) {
      const number = typeof value === 'number' ? value : Number(value);
      return Number.isFinite(number) ? number.toFixed(3) : '—';
    },
    /** 文件大小，用于超限提示 */
    bytes(value) {
      if (!Number.isFinite(value)) return '未知大小';
      if (value >= 1024 * 1024) return (value / (1024 * 1024)).toFixed(1) + ' MB';
      return Math.max(1, Math.round(value / 1024)) + ' KB';
    }
  };

  /** top_k 夹到合法区间，非法输入用兜底值 */
  function clampTopK(rawValue, range) {
    const parsed = parseInt(rawValue, 10);
    const value = Number.isFinite(parsed) ? parsed : range.fallback;
    return Math.min(range.max, Math.max(range.min, value));
  }

  /* ============================================================
   * 3. Token 管理
   * ============================================================ */

  const tokenStore = {
    get() {
      try { return localStorage.getItem(CONFIG.tokenKey) || ''; } catch (error) { return ''; }
    },
    set(token) {
      try { localStorage.setItem(CONFIG.tokenKey, token); } catch (error) { /* 隐私模式可能不可用 */ }
    },
    clear() {
      try { localStorage.removeItem(CONFIG.tokenKey); } catch (error) { /* 忽略 */ }
    }
  };

  /* ============================================================
   * 4. 统一请求 apiRequest
   * ============================================================ */

  /** 请求失败的统一载体：带上 HTTP 状态码与后端 code，方便上层判断 */
  class ApiError extends Error {
    constructor(message, options) {
      super(message);
      const opts = options || {};
      this.name = 'ApiError';
      this.status = opts.status || 0;
      this.code = opts.code || '';
      this.errors = opts.errors || [];
    }
  }

  /** 读响应体：区分「没有 body」「合法 JSON」「非 JSON 文本」三种情况 */
  async function readResponseBody(response) {
    if (response.status === 204) {
      return { hasBody: false, isJson: false, data: null };
    }

    let text = '';
    try {
      text = await response.text();
    } catch (error) {
      text = '';
    }

    if (!text) {
      return { hasBody: false, isJson: false, data: null };
    }

    try {
      return { hasBody: true, isJson: true, data: JSON.parse(text) };
    } catch (error) {
      // 非 JSON：保留原文，交给调用方做降级提示，绝不让页面崩在这里
      return { hasBody: true, isJson: false, data: text };
    }
  }

  /** 没有 msg 时按状态码给出中文兜底文案 */
  function httpStatusMessage(status) {
    const messages = {
      400: '请求参数有误（HTTP 400）',
      401: '登录已失效，请重新登录',
      403: '没有权限执行该操作（HTTP 403）',
      404: '请求的资源不存在（HTTP 404）',
      413: '上传的文件过大（HTTP 413）',
      422: '请求参数校验未通过（HTTP 422）',
      429: '请求太频繁，请稍后再试'
    };
    if (messages[status]) return messages[status];
    if (status >= 500) return '服务端异常（HTTP ' + status + '）';
    return '请求失败（HTTP ' + status + '）';
  }

  /** 解析统一错误体 {"ok":false,"code","msg","errors"}，优先使用 msg */
  function buildApiError(response, body) {
    const payload = (body.isJson && body.data && typeof body.data === 'object') ? body.data : null;

    let message = '';
    if (payload && typeof payload.msg === 'string' && payload.msg.trim()) {
      message = payload.msg.trim();
    } else if (payload && typeof payload.detail === 'string' && payload.detail.trim()) {
      // 兜底：后端若未统一异常处理，FastAPI 默认会返回 detail 结构
      message = payload.detail.trim();
    } else {
      message = httpStatusMessage(response.status);
    }

    return new ApiError(message, {
      status: response.status,
      code: (payload && typeof payload.code === 'string' && payload.code) || ('http_' + response.status),
      errors: (payload && Array.isArray(payload.errors)) ? payload.errors : []
    });
  }

  /**
   * 统一请求封装。
   * @param {string} path   同源绝对路径，例如 '/auth/login'
   * @param {object} options
   *   method    请求方法，默认 GET
   *   body      普通对象，会自动 JSON.stringify 并设置 Content-Type
   *   formData  FormData，用于 multipart 上传（此时不设置 Content-Type）
   *   withAuth  是否带 Bearer token，默认 true
   */
  async function apiRequest(path, options) {
    const opts = options || {};
    const method = opts.method || 'GET';
    const withAuth = opts.withAuth !== false;

    const headers = { 'Accept': 'application/json' };

    if (withAuth) {
      const token = tokenStore.get();
      if (token) headers['Authorization'] = 'Bearer ' + token;
    }

    let payload;
    if (opts.formData) {
      payload = opts.formData; // 边界由浏览器自动生成，不能手动设置 Content-Type
    } else if (opts.body !== undefined) {
      headers['Content-Type'] = 'application/json';
      payload = JSON.stringify(opts.body);
    }

    let response;
    try {
      response = await fetch(path, { method: method, headers: headers, body: payload });
    } catch (error) {
      // 断网、服务未启动、被中断等
      throw new ApiError('网络异常，无法连接服务，请确认后端已启动', { code: 'network_error' });
    }

    const body = await readResponseBody(response);

    // 受保护接口 401：统一清理登录态并回到登录页（登录接口本身 401 不在此列）
    if (response.status === 401 && withAuth) {
      session.expire();
      throw new ApiError('登录已失效，请重新登录', { status: 401, code: 'unauthorized' });
    }

    if (!response.ok) {
      throw buildApiError(response, body);
    }

    if (!body.hasBody) return null;

    if (!body.isJson) {
      throw new ApiError('服务端返回的内容不是合法 JSON，无法解析', {
        status: response.status,
        code: 'invalid_json'
      });
    }

    return body.data;
  }

  /* ============================================================
   * 5. 接口封装（严格对应后端契约）
   * ============================================================ */

  const api = {
    /** 注册：POST /auth/register */
    register(username, password) {
      return apiRequest('/auth/register', {
        method: 'POST',
        withAuth: false,
        body: { username: username, password: password }
      });
    },

    /** 登录：POST /auth/login */
    login(username, password) {
      return apiRequest('/auth/login', {
        method: 'POST',
        withAuth: false,
        body: { username: username, password: password }
      });
    },

    /** 当前用户：GET /auth/me */
    fetchMe() {
      return apiRequest('/auth/me');
    },

    /** 文本入库：POST /documents */
    createDocument(input) {
      const body = { title: input.title, content: input.content, file_type: 'txt' };
      if (input.source) body.source = input.source; // 空来源不发送
      return apiRequest('/documents', { method: 'POST', body: body });
    },

    /** 提交处理：POST /documents/{id}/process（契约未定义请求体，故不发送 body） */
    processDocument(docId) {
      return apiRequest('/documents/' + encodeURIComponent(String(docId)) + '/process', { method: 'POST' });
    },

    /** PDF 入库：POST /documents/pdf（multipart/form-data） */
    uploadPdf(input) {
      const formData = new FormData();
      formData.append('file', input.file);
      if (input.title) formData.append('title', input.title);
      if (input.source) formData.append('source', input.source);
      return apiRequest('/documents/pdf', { method: 'POST', formData: formData });
    },

    /** 任务状态：GET /tasks/{task_id} */
    fetchTask(taskId) {
      return apiRequest('/tasks/' + encodeURIComponent(String(taskId)));
    },

    /** 检索：POST /search */
    search(question, topK) {
      return apiRequest('/search', { method: 'POST', body: { question: question, top_k: topK } });
    },

    /** RAG 问答：POST /rag/ask */
    ask(question, topK) {
      return apiRequest('/rag/ask', { method: 'POST', body: { question: question, top_k: topK } });
    }
  };

  /* ============================================================
   * 6. 视图层
   * ============================================================ */

  const authViewElement = byId('auth-view');
  const appViewElement = byId('app-view');

  const authTabs = byId('auth-tabs');
  const authForm = byId('auth-form');
  const authUsername = byId('auth-username');
  const authPassword = byId('auth-password');
  const authHint = byId('auth-hint');
  const authError = byId('auth-error');
  const authSubmit = byId('auth-submit');

  const currentUsername = byId('current-username');
  const logoutButton = byId('logout-btn');

  const ingestTabs = byId('ingest-tabs');
  const textForm = byId('text-form');
  const textTitle = byId('text-title');
  const textContent = byId('text-content');
  const textSource = byId('text-source');
  const textSubmit = byId('text-submit');

  const pdfForm = byId('pdf-form');
  const pdfFile = byId('pdf-file');
  const pdfTitle = byId('pdf-title');
  const pdfSource = byId('pdf-source');
  const pdfSubmit = byId('pdf-submit');

  const qaTabs = byId('qa-tabs');
  const searchForm = byId('search-form');
  const searchQuestion = byId('search-question');
  const searchTopK = byId('search-top-k');
  const searchSubmit = byId('search-submit');

  const ragForm = byId('rag-form');
  const ragQuestion = byId('rag-question');
  const ragTopK = byId('rag-top-k');
  const ragSubmit = byId('rag-submit');

  const resultsCard = byId('results-card');
  const errorBar = byId('error-bar');

  const taskBadge = byId('task-badge');
  const taskText = byId('task-text');
  const searchBadge = byId('search-badge');
  const searchText = byId('search-text');
  const hitList = byId('hit-list');
  const ragBadge = byId('rag-badge');
  const ragText = byId('rag-text');
  const ragAnswer = byId('rag-answer');
  const ragSources = byId('rag-sources');
  const ragSourceList = byId('rag-source-list');

  /** 状态徽标：tone 取 idle / busy / ok / bad */
  function setBadge(element, text, tone) {
    element.textContent = text;
    element.dataset.tone = tone;
  }

  function showPanelText(element, text) {
    element.textContent = text;
    element.hidden = false;
  }

  function hidePanelText(element) {
    element.textContent = '';
    element.hidden = true;
  }

  /** 结果区顶部错误条（所有非 401 错误都汇总到这里） */
  function showErrorBar(message) {
    errorBar.textContent = message;
    errorBar.hidden = false;
    scrollResultsIntoViewOnMobile();
  }

  function clearErrorBar() {
    errorBar.hidden = true;
    errorBar.textContent = '';
  }

  /** 窄屏时结果区在下方，给个定位，避免用户以为没反应 */
  function scrollResultsIntoViewOnMobile() {
    if (window.matchMedia && window.matchMedia('(max-width: 900px)').matches) {
      resultsCard.scrollIntoView({ block: 'start' });
    }
  }

  /** 把 ApiError 变成一条看得懂的提示 */
  function reportError(error, prefix) {
    if (!error) return;
    if (error.code === 'unauthorized') return; // apiRequest 内已统一处理

    const message = (error.status === 429)
      ? '请求太频繁，请稍后再试'
      : (error.message || '请求失败，请稍后重试');

    showErrorBar(prefix ? prefix + '：' + message : message);
  }

  /* ---------- 任务状态面板：初始 / 上传中 / 排队 / 处理中 / 成功 / 失败 / 超时 / 异常 ---------- */

  const taskView = {
    render(badgeText, tone, text) {
      setBadge(taskBadge, badgeText, tone);
      showPanelText(taskText, text);
    },

    reset() {
      this.render('未开始', 'idle', '上传文档后，这里会显示解析与向量化的进度。');
    },

    uploading(message) {
      this.render('进行中', 'busy', message);
    },

    queued(label, elapsedMs) {
      const suffix = (typeof elapsedMs === 'number')
        ? ' · 已用时 ' + Math.floor(elapsedMs / 1000) + ' 秒'
        : '';
      this.render('排队中', 'busy', label + ' · 等待后台执行' + suffix);
    },

    started(label, elapsedMs) {
      this.render('处理中', 'busy', label + ' · 正在切片与向量化，已用时 ' + Math.floor(elapsedMs / 1000) + ' 秒');
    },

    success(chunks, dim) {
      const chunkText = (typeof chunks === 'number') ? chunks + ' 个切片' : '切片数未知';
      const dimText = (typeof dim === 'number') ? dim : 512;
      this.render('完成', 'ok', '处理完成：' + chunkText + '，向量维度 ' + dimText);
    },

    failure() {
      this.render('失败', 'bad', '处理失败，请查看服务端日志。');
    },

    timeout() {
      this.render('超时', 'bad', '已等待超过 120 秒任务仍未完成，请稍后到服务端确认任务状态。');
    },

    /** 上传接口本身失败（还没拿到 task_id） */
    uploadFailed(message) {
      this.render('失败', 'bad', message);
    },

    /** 轮询过程中出错，例如网络中断 */
    queryFailed(message) {
      this.render('异常', 'bad', message);
    }
  };

  /* ---------- 单个命中/引用条目 ---------- */

  function buildHitItem(hit) {
    const item = document.createElement('li');
    item.className = 'hit';

    const meta = document.createElement('div');
    meta.className = 'hit-meta';
    meta.appendChild(createChip('文档 #' + format.id(hit.doc_id)));
    meta.appendChild(createChip('切片 #' + format.id(hit.idx)));
    meta.appendChild(createChip('相关度 ' + format.score(hit.score), 'chip-score'));

    const content = document.createElement('p');
    content.className = 'hit-content';
    content.textContent = typeof hit.content === 'string' ? hit.content : '';

    item.appendChild(meta);
    item.appendChild(content);
    return item;
  }

  /* ---------- 检索结果：初始 / 检索中 / 成功 / 空 / 失败 ---------- */

  const searchView = {
    reset() {
      setBadge(searchBadge, '未开始', 'idle');
      showPanelText(searchText, '填写问题后点击「开始检索」。');
      clearElement(hitList);
      hitList.hidden = true;
    },

    loading() {
      setBadge(searchBadge, '检索中', 'busy');
      showPanelText(searchText, '正在检索知识库，请稍候…');
      clearElement(hitList);
      hitList.hidden = true;
    },

    success(hits) {
      setBadge(searchBadge, '完成 · ' + hits.length + ' 条', 'ok');
      hidePanelText(searchText);
      clearElement(hitList);
      hits.forEach(function (hit) {
        hitList.appendChild(buildHitItem(hit));
      });
      hitList.hidden = false;
    },

    empty() {
      setBadge(searchBadge, '无结果', 'idle');
      showPanelText(searchText, '没有命中');
      clearElement(hitList);
      hitList.hidden = true;
    },

    failure() {
      setBadge(searchBadge, '失败', 'bad');
      showPanelText(searchText, '检索失败，请根据上方提示重试。');
      clearElement(hitList);
      hitList.hidden = true;
    }
  };

  /* ---------- RAG 答案：初始 / 生成中 / 成功 / 空 / 失败 ---------- */

  const ragView = {
    reset() {
      setBadge(ragBadge, '未开始', 'idle');
      showPanelText(ragText, '提问后这里会显示答案与引用来源。');
      ragAnswer.textContent = '';
      ragAnswer.hidden = true;
      ragSources.hidden = true;
      clearElement(ragSourceList);
    },

    loading() {
      setBadge(ragBadge, '生成中', 'busy');
      showPanelText(ragText, '正在根据检索到的资料生成答案…');
      ragAnswer.hidden = true;
      ragSources.hidden = true;
      clearElement(ragSourceList);
    },

    success(answer, sources) {
      setBadge(ragBadge, '完成', 'ok');
      hidePanelText(ragText);

      ragAnswer.textContent = answer || '（服务端未返回答案正文）';
      ragAnswer.hidden = false;

      clearElement(ragSourceList);
      sources.forEach(function (source) {
        ragSourceList.appendChild(buildHitItem(source));
      });
      ragSources.hidden = sources.length === 0; // 没有引用时只显示答案
    },

    empty() {
      setBadge(ragBadge, '无结果', 'idle');
      showPanelText(ragText, '服务端没有返回答案，请换一种问法后重试。');
      ragAnswer.textContent = '';
      ragAnswer.hidden = true;
      ragSources.hidden = true;
      clearElement(ragSourceList);
    },

    failure() {
      setBadge(ragBadge, '失败', 'bad');
      showPanelText(ragText, '问答失败，请根据上方提示重试。');
      ragAnswer.textContent = '';
      ragAnswer.hidden = true;
      ragSources.hidden = true;
      clearElement(ragSourceList);
    }
  };

  /* ---------- 登录页 / 主界面 ---------- */

  let authMode = 'login';

  function setAuthError(message) {
    authError.textContent = message;
    authError.hidden = false;
  }

  function clearAuthError() {
    authError.hidden = true;
    authError.textContent = '';
  }

  /** 登录/注册切换：同时更新提示文案、按钮文案、密码框 autocomplete */
  function setAuthMode(mode) {
    authMode = (mode === 'register') ? 'register' : 'login';

    Array.prototype.forEach.call(authTabs.querySelectorAll('[data-tab]'), function (button) {
      const active = button.dataset.tab === authMode;
      button.classList.toggle('is-active', active);
      button.setAttribute('aria-selected', active ? 'true' : 'false');
    });

    authHint.textContent = (authMode === 'register')
      ? '用户名至少 3 位、密码至少 6 位，注册成功后自动登录。'
      : '使用已有账号登录。';

    authSubmit.textContent = (authMode === 'register') ? BUTTON_TEXT.register : BUTTON_TEXT.login;
    authPassword.setAttribute('autocomplete', (authMode === 'register') ? 'new-password' : 'current-password');

    clearAuthError();
  }

  /** 登录表单的加载状态：输入框与按钮一起禁用，避免重复提交 */
  function setAuthFormBusy(isBusy) {
    authUsername.disabled = isBusy;
    authPassword.disabled = isBusy;
    authSubmit.disabled = isBusy;

    if (isBusy) {
      authSubmit.textContent = (authMode === 'register') ? '注册中…' : '登录中…';
    } else {
      authSubmit.textContent = (authMode === 'register') ? BUTTON_TEXT.register : BUTTON_TEXT.login;
    }
  }

  function showAuthView(message) {
    taskPoller.stop();          // 页面切换：停掉进行中的任务轮询

    appViewElement.hidden = true;
    authViewElement.hidden = false;
    currentUsername.textContent = '—';
    authPassword.value = '';
    authUsername.disabled = false;
    authPassword.disabled = false;
    authSubmit.disabled = false;

    setAuthMode('login');
    resetResults();

    if (message) setAuthError(message);
  }

  function showAppView(username) {
    authViewElement.hidden = true;
    appViewElement.hidden = false;
    currentUsername.textContent = username || '已登录';
    clearAuthError();
    authPassword.value = '';
    setAuthFormBusy(false);
  }

  /** 结果区三块面板全部回到初始状态 */
  function resetResults() {
    clearErrorBar();
    taskView.reset();
    searchView.reset();
    ragView.reset();
  }

  /* ============================================================
   * 7. 登录状态
   * ============================================================ */

  const session = {
    username: '',

    isLoggedIn() {
      return Boolean(tokenStore.get());
    },

    /** 登录成功：写入 token 与用户名 */
    begin(token, username) {
      tokenStore.set(token);
      this.username = username;
    },

    /** 主动退出：只清本地状态，契约里没有登出接口 */
    end() {
      tokenStore.clear();
      this.username = '';
    },

    /** token 失效（401）：清理后回到登录页 */
    expire() {
      this.end();
      showAuthView('登录已失效，请重新登录');
    }
  };

  /* ============================================================
   * 8. 任务轮询器
   * ============================================================ */

  /**
   * 递归 setTimeout 轮询：每次请求返回后才安排下一次，不会产生重叠请求。
   * STOP 之后仍在飞行的请求会被丢弃，不会继续触发回调。
   */
  function createTaskPoller(options) {
    const handleTask = options.whenTask;   // (taskId) => Promise
    const handlers = options.handlers;
    const intervalMs = options.intervalMs;
    const timeoutMs = options.timeoutMs;

    let timerId = null;
    let taskId = null;
    let taskLabel = '';
    let startedAt = 0;
    let running = false;

    function clearTimer() {
      if (timerId !== null) {
        clearTimeout(timerId);
        timerId = null;
      }
    }

    /** 任务结束（成功/失败/超时/出错）时调用，只清定时器，不触发回调 */
    function finish() {
      running = false;
      clearTimer();
    }

    /** 对外停止：清定时器并把当前任务作废 */
    function stop() {
      running = false;
      clearTimer();
      taskId = null;
      taskLabel = '';
    }

    function scheduleNext(delayMs) {
      clearTimer();
      timerId = setTimeout(tick, delayMs);
    }

    async function tick() {
      timerId = null;
      if (!running) return;

      if (Date.now() - startedAt >= timeoutMs) {
        const label = taskLabel;
        finish();
        handlers.onTimeout({ label: label });
        return;
      }

      let task;
      try {
        task = await handleTask(taskId);
      } catch (error) {
        if (!running) return;   // 请求期间被 stop()，丢弃结果
        const label = taskLabel;
        finish();
        handlers.onError({ error: error, label: label });
        return;
      }

      if (!running) return;     // 同上

      const state = (task && typeof task.state === 'string') ? task.state.toUpperCase() : '';

      if (state === 'SUCCESS') {
        const label = taskLabel;
        const result = (task && task.result) ? task.result : null;
        finish();
        handlers.onSuccess({ result: result, label: label });
        return;
      }

      if (state === 'FAILURE') {
        const label = taskLabel;
        finish();
        handlers.onFailure({ label: label });
        return;
      }

      // PENDING / STARTED（或未知状态）继续等
      handlers.onProgress({ state: state, elapsedMs: Date.now() - startedAt, label: taskLabel });
      scheduleNext(intervalMs);
    }

    function start(id, label) {
      stop();                 // 同一时间只允许一个任务在轮询
      running = true;
      taskId = id;
      taskLabel = label || '';
      startedAt = Date.now();
      scheduleNext(0);        // 立即查询一次
    }

    return {
      start: start,
      stop: stop,
      isRunning: function () { return running; }
    };
  }

  const taskPoller = createTaskPoller({
    intervalMs: CONFIG.pollIntervalMs,
    timeoutMs: CONFIG.pollTimeoutMs,
    whenTask: api.fetchTask,
    handlers: {
      onProgress(payload) {
        if (payload.state === 'STARTED') {
          taskView.started(payload.label, payload.elapsedMs);
        } else {
          taskView.queued(payload.label, payload.elapsedMs);
        }
      },
      onSuccess(payload) {
        const result = payload.result || {};
        taskView.success(result.chunks, result.dim);
      },
      onFailure() {
        taskView.failure();
      },
      onTimeout() {
        taskView.timeout();
      },
      onError(payload) {
        if (payload.error && payload.error.code === 'unauthorized') return;
        taskView.queryFailed('无法获取任务状态，轮询已停止，请根据上方提示稍后重试。');
        reportError(payload.error, '任务状态查询失败');
      }
    }
  });

  /* ============================================================
   * 9. 业务控制器
   * ============================================================ */

  /* ---------- 认证 ---------- */

  const authController = {
    setMode: setAuthMode,

    async submit() {
      if (authSubmit.disabled) return;

      clearAuthError();

      const username = authUsername.value.trim();
      const password = authPassword.value;

      // 初始状态校验（空数据）
      if (!username || !password) {
        setAuthError('请输入用户名和密码');
        return;
      }
      if (authMode === 'register') {
        if (username.length < 3) { setAuthError('用户名至少 3 位'); return; }
        if (password.length < 6) { setAuthError('密码至少 6 位'); return; }
      }

      setAuthFormBusy(true); // 加载状态

      try {
        // 注册接口只返回用户信息，不返回 token，因此注册成功后还要登录一次
        if (authMode === 'register') {
          await api.register(username, password);
        }

        const loginResult = await api.login(username, password);
        const token = loginResult && loginResult.access_token;

        if (!token) {
          throw new ApiError('登录响应缺少 access_token，请检查后端返回', { code: 'invalid_response' });
        }

        session.begin(token, username); // 成功状态
        authForm.reset();
        showAppView(username);
        resetResults();
      } catch (error) {
        // 失败状态
        setAuthError(error && error.message ? error.message : '操作失败，请稍后重试');
      } finally {
        setAuthFormBusy(false);
      }
    },

    logout() {
      session.end();
      taskPoller.stop();
      textForm.reset();
      pdfForm.reset();
      searchForm.reset();
      ragForm.reset();
      showAuthView('');
    },

    /** 刷新页面时用 /auth/me 恢复登录态 */
    async restore() {
      if (!tokenStore.get()) {
        showAuthView('');
        return;
      }

      // 有 token 时先藏起登录卡片，避免恢复期间闪一下登录页
      authViewElement.hidden = true;

      try {
        const me = await api.fetchMe();
        if (me && me.username) {
          session.username = me.username;
          showAppView(me.username);
        } else {
          session.end();
          showAuthView('无法确认登录状态，请重新登录');
        }
      } catch (error) {
        if (error && error.code === 'unauthorized') return; // apiRequest 已清 token 并回登录页
        showAuthView(error && error.message ? error.message : '恢复登录状态失败，请重新登录');
      }
    }
  };

  /* ---------- 知识入库 ---------- */

  const uploadController = {
    /** 文本入库：POST /documents → POST /documents/{id}/process → 轮询 */
    async submitText() {
      if (textSubmit.disabled) return;

      const title = textTitle.value.trim();
      const content = textContent.value.trim();
      const source = textSource.value.trim();

      if (!title) { showErrorBar('请填写标题'); textTitle.focus(); return; }
      if (!content) { showErrorBar('请填写正文内容'); textContent.focus(); return; }

      clearErrorBar();
      taskView.uploading('正在创建文档《' + title + '》…');
      setButtonBusy(textSubmit, true, '上传中…');

      let createdDocument = null;
      let task = null;

      try {
        createdDocument = await api.createDocument({ title: title, content: content, source: source });

        if (!createdDocument || createdDocument.id === undefined || createdDocument.id === null) {
          throw new ApiError('上传响应缺少文档 id，请检查后端返回', { code: 'invalid_response' });
        }

        taskView.uploading('文档 #' + createdDocument.id + '《' + title + '》已创建，正在提交处理任务…');
        task = await api.processDocument(createdDocument.id);

        if (!task || !task.task_id) {
          throw new ApiError('处理任务响应缺少 task_id，请检查后端返回', { code: 'invalid_response' });
        }
      } catch (error) {
        const hasDocument = createdDocument && createdDocument.id !== undefined && createdDocument.id !== null;

        if (error && error.status === 409) {
          // 后端按正文哈希去重：内容已存在时返回 409，不会重复入库
          taskView.uploadFailed('文档内容已存在，未重复入库（已有 id 见上方提示）。');
        } else {
          taskView.uploadFailed(hasDocument
            ? '文档 #' + createdDocument.id + ' 已入库，但提交处理任务失败，请重试。'
            : '上传失败，请根据上方提示重试。');
        }
        reportError(error, '上传失败');
        return;
      } finally {
        setButtonBusy(textSubmit, false, BUTTON_TEXT.upload);
      }

      textForm.reset();
      taskPoller.start(task.task_id, '文档 #' + createdDocument.id + '《' + title + '》');
      scrollResultsIntoViewOnMobile();
    },

    /** PDF 入库：POST /documents/pdf → 直接用 202 里的 task_id 轮询 */
    async submitPdf() {
      if (pdfSubmit.disabled) return;

      const file = pdfFile.files && pdfFile.files[0];
      if (!file) { showErrorBar('请选择要上传的 PDF 文件'); return; }
      if (!/\.pdf$/i.test(file.name)) { showErrorBar('仅支持 PDF 文件'); return; }
      if (file.size > CONFIG.pdfMaxBytes) {
        showErrorBar('文件大小为 ' + format.bytes(file.size) + '，超过 20MB 限制');
        return;
      }

      const title = pdfTitle.value.trim();
      const source = pdfSource.value.trim();

      clearErrorBar();
      taskView.uploading('正在上传《' + file.name + '》…');
      setButtonBusy(pdfSubmit, true, '上传中…'); // 大文件上传较慢，按钮保持 loading

      let createdTask = null;

      try {
        createdTask = await api.uploadPdf({ file: file, title: title, source: source });

        if (!createdTask || !createdTask.task_id) {
          throw new ApiError('上传响应缺少 task_id，请检查后端返回', { code: 'invalid_response' });
        }
      } catch (error) {
        if (error && error.status === 409) {
          taskView.uploadFailed('文档内容已存在，未重复入库（已有 id 见上方提示）。');
        } else if (error && error.status === 413) {
          taskView.uploadFailed('PDF 文件超过 20MB 限制，未上传。');
        } else {
          taskView.uploadFailed('PDF 上传失败，请根据上方提示重试。');
        }
        reportError(error, 'PDF 上传失败');
        return;
      } finally {
        pdfSubmit.disabled = false;
        pdfSubmit.textContent = BUTTON_TEXT.upload;
      }

      const docLabel = (createdTask.doc_id === undefined || createdTask.doc_id === null)
        ? '《' + file.name + '》'
        : '文档 #' + createdTask.doc_id + '《' + file.name + '》';

      pdfForm.reset();
      taskPoller.start(createdTask.task_id, docLabel);
      scrollResultsIntoViewOnMobile();
    }
  };

  /* ---------- 检索 ---------- */

  const searchController = {
    async run() {
      if (searchSubmit.disabled) return;

      const question = searchQuestion.value.trim();
      if (!question) { showErrorBar('请输入要检索的内容'); searchQuestion.focus(); return; }

      const topK = clampTopK(searchTopK.value, CONFIG.searchTopK);
      searchTopK.value = String(topK);

      clearErrorBar();
      searchView.loading();
      setButtonBusy(searchSubmit, true, '检索中…');

      try {
        const data = await api.search(question, topK);
        const hits = (data && Array.isArray(data.hits)) ? data.hits : [];

        if (hits.length === 0) {
          searchView.empty();      // 空数据状态
        } else {
          searchView.success(hits);// 成功状态
        }
      } catch (error) {
        searchView.failure();      // 失败状态
        reportError(error, '检索失败');
      } finally {
        setButtonBusy(searchSubmit, false, BUTTON_TEXT.search);
      }
    }
  };

  /* ---------- RAG 问答 ---------- */

  const ragController = {
    async ask() {
      if (ragSubmit.disabled) return;

      const question = ragQuestion.value.trim();
      if (!question) { showErrorBar('请输入问题'); ragQuestion.focus(); return; }

      const topK = clampTopK(ragTopK.value, CONFIG.ragTopK);
      ragTopK.value = String(topK);

      clearErrorBar();
      ragView.loading();
      setButtonBusy(ragSubmit, true, '生成中…');

      try {
        const data = await api.ask(question, topK);

        const answer = (data && typeof data.answer === 'string') ? data.answer : '';
        const sources = (data && Array.isArray(data.sources)) ? data.sources : [];

        if (!answer && sources.length === 0) {
          ragView.empty();
        } else {
          ragView.success(answer, sources);
        }
      } catch (error) {
        ragView.failure();
        reportError(error, '问答失败');
      } finally {
        setButtonBusy(ragSubmit, false, BUTTON_TEXT.ask);
      }
    }
  };

  /* ============================================================
   * 10. 通用交互
   * ============================================================ */

  /** 按钮 loading：禁用 + 设置文案（调用方按状态传入 busy 或空闲文案） */
  function setButtonBusy(button, isBusy, text) {
    button.disabled = isBusy;
    button.textContent = text;
  }

  /** 标签页切换：按钮高亮 + 面板显隐 */
  function bindTabs(tabsElement, panelSelector, datasetKey) {
    const buttons = Array.prototype.slice.call(tabsElement.querySelectorAll('[data-tab]'));

    tabsElement.addEventListener('click', function (event) {
      const button = event.target.closest ? event.target.closest('[data-tab]') : null;
      if (!button || !tabsElement.contains(button)) return;

      const name = button.dataset.tab;

      buttons.forEach(function (item) {
        const active = item.dataset.tab === name;
        item.classList.toggle('is-active', active);
        item.setAttribute('aria-selected', active ? 'true' : 'false');
      });

      Array.prototype.forEach.call(document.querySelectorAll(panelSelector), function (panel) {
        panel.hidden = panel.dataset[datasetKey] !== name;
      });
    });
  }

  function bindEvents() {
    // 登录 / 注册
    authTabs.addEventListener('click', function (event) {
      const button = event.target.closest ? event.target.closest('[data-tab]') : null;
      if (!button || !authTabs.contains(button)) return;
      authController.setMode(button.dataset.tab);
    });

    authForm.addEventListener('submit', function (event) {
      event.preventDefault();
      authController.submit();
    });

    logoutButton.addEventListener('click', function () {
      authController.logout();
    });

    // 两个标签页组
    bindTabs(ingestTabs, '[data-ingest-panel]', 'ingestPanel');
    bindTabs(qaTabs, '[data-qa-panel]', 'qaPanel');

    // 上传与检索
    textForm.addEventListener('submit', function (event) {
      event.preventDefault();
      uploadController.submitText();
    });

    pdfForm.addEventListener('submit', function (event) {
      event.preventDefault();
      uploadController.submitPdf();
    });

    searchForm.addEventListener('submit', function (event) {
      event.preventDefault();
      searchController.run();
    });

    ragForm.addEventListener('submit', function (event) {
      event.preventDefault();
      ragController.ask();
    });

    // 离开页面时清掉轮询定时器
    window.addEventListener('beforeunload', function () {
      taskPoller.stop();
    });
  }

  /* ============================================================
   * 启动
   * ============================================================ */

  function init() {
    taskView.reset();     // 三块结果面板先进入初始状态
    searchView.reset();
    ragView.reset();

    bindEvents();
    setAuthMode('login');
    authController.restore();
  }

  // 本文件由页面末尾的 script 标签引入（位于所有元素之后），
  // 此时 DOM 已解析完成，可立即初始化，避免登录页闪现一帧。
  init();
})();
