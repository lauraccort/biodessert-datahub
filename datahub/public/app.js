const $ = (id) => document.getElementById(id);

const STORAGE_BASE_URLS_KEY = "biodessert_datahub_base_urls_v1";
const STORAGE_SHORTCUTS_KEY = "biodessert_datahub_shortcuts_v1";

function migrateLegacyStorage(obj, isShortcuts) {
  if (!obj || typeof obj !== "object") return obj;
  if ("probio_matrix" in obj) {
    if (!obj.frente_a || (isShortcuts && Array.isArray(obj.frente_a) && obj.frente_a.length === 0)) {
      obj.frente_a = obj.probio_matrix;
    }
    delete obj.probio_matrix;
  }
  return obj;
}

const loadedBaseUrls = migrateLegacyStorage(loadJsonStorage(STORAGE_BASE_URLS_KEY, {}), false);
const loadedShortcuts = migrateLegacyStorage(
  loadJsonStorage(STORAGE_SHORTCUTS_KEY, {
    frente_a: [],
    frente_b: [],
    frente_c: [],
  }),
  true
);

const state = {
  frentes: [],
  activeView: "overview",
  activeFrenteId: "frente_a",
  aiConfigured: false,
  aiModel: "gemini-2.5-flash",
  baseUrls: loadedBaseUrls,
  localShortcuts: {
    frente_a: [],
    frente_b: [],
    frente_c: [],
    ...loadedShortcuts,
  },
  frenteWorkspaces: {},
  history: [],
};

function loadJsonStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function saveJsonStorage(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Ignore storage quota errors
  }
}

function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function ensureFrenteWorkspace(frenteId) {
  if (!state.frenteWorkspaces[frenteId]) {
    state.frenteWorkspaces[frenteId] = {
      method: "GET",
      url: "",
      pathParams: {},
      pathParamMeta: {},
      queryParams: [],
      headersText: "{}",
      bodyText: "",
      lastProxyResult: null,
      lastAiResult: null,
    };
  }
  return state.frenteWorkspaces[frenteId];
}

function extractPathParams(rawUrl) {
  const matches = [];
  const regex = /\/:([a-zA-Z_][a-zA-Z0-9_]*)/g;
  let match;
  while ((match = regex.exec(rawUrl || "")) !== null) {
    if (!matches.includes(match[1])) {
      matches.push(match[1]);
    }
  }
  return matches;
}

function getFrenteById(frenteId) {
  return state.frentes.find((f) => f.id === frenteId);
}

function getBaseUrlForFrente(frenteId) {
  const saved = (state.baseUrls[frenteId] || "").trim();
  if (saved) return saved;
  const def = getFrenteById(frenteId);
  return (def?.defaultBaseUrl || "").trim();
}

function resolveRequestUrl(frenteId, rawUrl, pathParamsMap = {}) {
  const trimmed = (rawUrl || "").trim();
  if (!trimmed) return "";

  let urlWithBase = trimmed;
  if (!/^https?:\/\//i.test(trimmed)) {
    const base = getBaseUrlForFrente(frenteId);
    if (base) {
      urlWithBase = `${base.replace(/\/+$/, "")}/${trimmed.replace(/^\/+/, "")}`;
    }
  }

  return urlWithBase.replace(/\/:([a-zA-Z_][a-zA-Z0-9_]*)/g, (full, name) => {
    const value = (pathParamsMap[name] || "").trim();
    return value ? `/${encodeURIComponent(value)}` : full;
  });
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

// ── Navigation ──────────────────────────────────────────────
function updateSidebarNav() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.remove("active");
    if (state.activeView === "frente" && btn.dataset.frente === state.activeFrenteId) {
      btn.classList.add("active");
    } else if (state.activeView !== "frente" && btn.dataset.view === state.activeView) {
      btn.classList.add("active");
    }
  });

  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  if (state.activeView === "overview") $("view-overview").classList.add("active");
  if (state.activeView === "frente") $("view-frente").classList.add("active");
  if (state.activeView === "history") $("view-history").classList.add("active");
}

function openOverview() {
  state.activeView = "overview";
  renderOverview();
  updateSidebarNav();
}

function openFrente(frenteId) {
  saveCurrentFormToWorkspace();
  state.activeFrenteId = frenteId;
  state.activeView = "frente";
  renderFrenteView();
  updateSidebarNav();
}

function openHistory() {
  saveCurrentFormToWorkspace();
  state.activeView = "history";
  renderHistory();
  updateSidebarNav();
}

// ── Render: Overview ────────────────────────────────────────
function renderOverview() {
  const totalAttached = state.frentes.reduce((acc, f) => acc + f.endpoints.length, 0);
  const totalShortcuts = Object.values(state.localShortcuts).reduce(
    (acc, list) => acc + (Array.isArray(list) ? list.length : 0),
    0
  );

  $("overview-stats").innerHTML = `
    <div class="stat-card">
      <div class="stat-label">Frentes estruturadas</div>
      <div class="stat-value">${state.frentes.length}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">APIs anexadas no servidor</div>
      <div class="stat-value">${totalAttached}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">Atalhos locais de teste</div>
      <div class="stat-value">${totalShortcuts}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">Requisições nesta sessão</div>
      <div class="stat-value">${state.history.length}</div>
    </div>
  `;

  $("overview-frentes-grid").innerHTML = state.frentes
    .map((f) => {
      const shortcutsCount = (state.localShortcuts[f.id] || []).length;
      const base = getBaseUrlForFrente(f.id);
      return `
        <div class="frente-card" style="border-top-color:${escapeHtml(f.accentColor)};">
          <div>
            <span class="frente-badge">${escapeHtml(f.code)}</span>
            <h3>${escapeHtml(f.name)}</h3>
            <p class="lead">${escapeHtml(f.description)}</p>
            <div class="domains-row">
              ${f.plannedDomains
                .map((d) => `<span class="domain-tag">${escapeHtml(d)}</span>`)
                .join("")}
            </div>
          </div>
          <div>
            <div class="helper-text" style="margin-bottom:10px;">
              Endpoints anexados: <strong>${f.endpoints.length}</strong> · Atalhos locais: <strong>${shortcutsCount}</strong><br/>
              Base URL: <code>${escapeHtml(base || "não configurada")}</code>
            </div>
            <button class="btn-secondary open-frente-btn" data-frente-id="${escapeHtml(f.id)}">
              Abrir ${escapeHtml(f.code)}
            </button>
          </div>
        </div>
      `;
    })
    .join("");

  document.querySelectorAll(".open-frente-btn").forEach((btn) => {
    btn.addEventListener("click", () => openFrente(btn.dataset.frenteId));
  });

  state.frentes.forEach((f) => {
    const badge = $(`badge-${f.id}`);
    if (badge) badge.textContent = String(f.endpoints.length);
  });
  $("history-count").textContent = String(state.history.length);
}

// ── Render: Active Frente ───────────────────────────────────
function saveCurrentFormToWorkspace() {
  if (state.activeView !== "frente") return;
  const ws = ensureFrenteWorkspace(state.activeFrenteId);
  ws.method = $("req-method").value;
  ws.url = $("req-url").value;
  ws.headersText = $("req-headers").value;
  ws.bodyText = $("req-body").value;
  ws.queryParams = readQueryParamRows();
}

function renderFrenteView() {
  const frente = getFrenteById(state.activeFrenteId);
  if (!frente) return;
  const ws = ensureFrenteWorkspace(frente.id);

  $("frente-banner").style.borderLeftColor = frente.accentColor;
  $("frente-code-badge").textContent = frente.code;
  $("frente-title").textContent = frente.name;
  $("frente-description").textContent = frente.description;
  $("frente-domains").innerHTML = frente.plannedDomains
    .map((d) => `<span class="domain-tag">${escapeHtml(d)}</span>`)
    .join("");

  $("frente-base-url").value = getBaseUrlForFrente(frente.id);
  $("base-url-feedback").textContent = "";

  // Attached backend endpoints grouped by source
  if (frente.endpoints.length === 0) {
    $("attached-endpoints-list").innerHTML = `
      <div class="empty-box">
        Nenhuma API anexada ainda ao módulo desta frente. Quando você informar os endpoints e que eles pertencem a <strong>${escapeHtml(frente.code)}</strong>, eles aparecerão aqui automaticamente.
      </div>
    `;
  } else {
    const groups = new Map();
    for (const ep of frente.endpoints) {
      const groupName = ep.group || "Endpoints";
      if (!groups.has(groupName)) groups.set(groupName, []);
      groups.get(groupName).push(ep);
    }

    $("attached-endpoints-list").innerHTML = Array.from(groups.entries())
      .map(
        ([groupName, items]) => `
        <div>
          <div class="endpoint-group-title">${escapeHtml(groupName)} (${items.length})</div>
          <div class="endpoints-list">
            ${items
              .map(
                (ep) => `
              <div class="endpoint-chip attached-ep" data-ep-id="${escapeHtml(ep.id)}">
                <div class="endpoint-main">
                  <div class="endpoint-name">${escapeHtml(ep.name)}</div>
                  <div class="endpoint-path">${escapeHtml(ep.path)}</div>
                  ${ep.description ? `<div class="endpoint-desc">${escapeHtml(ep.description)}</div>` : ""}
                </div>
                <span class="method-tag">${escapeHtml(ep.method)}</span>
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      `
      )
      .join("");

    document.querySelectorAll(".attached-ep").forEach((el) => {
      el.addEventListener("click", () => {
        const ep = frente.endpoints.find((item) => item.id === el.dataset.epId);
        if (!ep) return;
        const pathParamMeta = {};
        for (const p of ep.params || []) {
          if (p.location === "path") {
            pathParamMeta[p.name] = p;
          }
        }
        loadEndpointIntoForm({
          method: ep.method,
          url: ep.path,
          pathParams: {},
          pathParamMeta,
          queryParams: (ep.params || [])
            .filter((p) => p.location === "query")
            .map((p) => ({ key: p.name, value: p.example || "" })),
          headersText: "{}",
          bodyText: ep.sampleBody ? JSON.stringify(ep.sampleBody, null, 2) : "",
        });
      });
    });
  }

  // Local shortcuts
  renderLocalShortcuts(frente.id);

  // Restore form state
  $("req-method").value = ws.method;
  $("req-url").value = ws.url;
  $("req-headers").value = ws.headersText;
  $("req-body").value = ws.bodyText;
  renderQueryParamRows(ws.queryParams);
  renderPathParamsBar();
  updateResolvedUrlPreview();
  hideRequestError();

  // Restore response state
  if (ws.lastProxyResult) {
    renderProxyResult(ws.lastProxyResult, ws.lastAiResult);
  } else {
    $("response-workspace").classList.add("hidden");
  }
}

function renderLocalShortcuts(frenteId) {
  const list = state.localShortcuts[frenteId] || [];
  if (list.length === 0) {
    $("local-shortcuts-list").innerHTML = `
      <div class="empty-box">
        Nenhum atalho salvo localmente ainda. Preencha uma URL abaixo e clique em <strong>Salvar atalho</strong> se quiser reutilizá-la depois.
      </div>
    `;
    return;
  }

  $("local-shortcuts-list").innerHTML = list
    .map(
      (item, idx) => `
      <div class="endpoint-chip">
        <div class="endpoint-main shortcut-load" data-idx="${idx}">
          <div class="endpoint-name">${escapeHtml(item.name)}</div>
          <div class="endpoint-path">${escapeHtml(item.url)}</div>
        </div>
        <span class="method-tag">${escapeHtml(item.method)}</span>
        <button class="btn-ghost shortcut-del" data-idx="${idx}" title="Remover atalho">✕</button>
      </div>
    `
    )
    .join("");

  document.querySelectorAll(".shortcut-load").forEach((el) => {
    el.addEventListener("click", () => {
      const item = list[Number(el.dataset.idx)];
      if (item) loadEndpointIntoForm(item);
    });
  });

  document.querySelectorAll(".shortcut-del").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const idx = Number(btn.dataset.idx);
      list.splice(idx, 1);
      state.localShortcuts[frenteId] = list;
      saveJsonStorage(STORAGE_SHORTCUTS_KEY, state.localShortcuts);
      renderLocalShortcuts(frenteId);
      renderOverview();
    });
  });
}

function loadEndpointIntoForm(item) {
  const ws = ensureFrenteWorkspace(state.activeFrenteId);
  ws.pathParams = { ...(item.pathParams || {}) };
  ws.pathParamMeta = { ...(item.pathParamMeta || {}) };
  $("req-method").value = item.method || "GET";
  $("req-url").value = item.url || "";
  $("req-headers").value = item.headersText || "{}";
  $("req-body").value = item.bodyText || "";
  renderQueryParamRows(item.queryParams || []);
  saveCurrentFormToWorkspace();
  renderPathParamsBar();
  updateResolvedUrlPreview();
  hideRequestError();
}

function renderPathParamsBar() {
  const container = $("path-params-bar");
  const ws = ensureFrenteWorkspace(state.activeFrenteId);
  const paramNames = extractPathParams($("req-url").value);

  if (paramNames.length === 0) {
    container.classList.add("hidden");
    container.innerHTML = "";
    return;
  }

  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="path-params-title">Parâmetros de caminho obrigatórios (:param)</div>
    <div class="path-params-grid">
      ${paramNames
        .map((name) => {
          const meta = ws.pathParamMeta?.[name];
          const placeholder = meta?.description || (meta?.example ? `Ex.: ${meta.example}` : `Valor para :${name}`);
          const value = ws.pathParams?.[name] || "";
          return `
            <div class="path-param-field">
              <label for="path-param-${escapeHtml(name)}">:${escapeHtml(name)}</label>
              <input
                id="path-param-${escapeHtml(name)}"
                type="text"
                class="path-param-input"
                data-param-name="${escapeHtml(name)}"
                placeholder="${escapeHtml(placeholder)}"
                value="${escapeHtml(value)}"
              />
            </div>
          `;
        })
        .join("")}
    </div>
  `;

  container.querySelectorAll(".path-param-input").forEach((inp) => {
    inp.addEventListener("input", () => {
      ws.pathParams[inp.dataset.paramName] = inp.value;
      updateResolvedUrlPreview();
    });
  });
}

function renderQueryParamRows(rows) {
  const container = $("query-params-list");
  if (!rows || rows.length === 0) {
    container.innerHTML = `<div class="helper-text">Nenhum parâmetro de query adicionado.</div>`;
    return;
  }

  container.innerHTML = rows
    .map(
      (row, idx) => `
      <div class="kv-row" data-row-idx="${idx}">
        <input type="text" class="kv-key" placeholder="chave" value="${escapeHtml(row.key)}" />
        <input type="text" class="kv-val" placeholder="valor" value="${escapeHtml(row.value)}" />
        <button type="button" class="btn-ghost kv-remove">Remover</button>
      </div>
    `
    )
    .join("");

  container.querySelectorAll(".kv-remove").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.closest(".kv-row").remove();
      if (container.querySelectorAll(".kv-row").length === 0) {
        renderQueryParamRows([]);
      }
      saveCurrentFormToWorkspace();
      updateResolvedUrlPreview();
    });
  });

  container.querySelectorAll("input").forEach((inp) => {
    inp.addEventListener("input", () => {
      saveCurrentFormToWorkspace();
      updateResolvedUrlPreview();
    });
  });
}

function readQueryParamRows() {
  return Array.from($("query-params-list").querySelectorAll(".kv-row")).map((row) => ({
    key: row.querySelector(".kv-key").value,
    value: row.querySelector(".kv-val").value,
  }));
}

function updateResolvedUrlPreview() {
  const ws = ensureFrenteWorkspace(state.activeFrenteId);
  const raw = $("req-url").value;
  const resolved = resolveRequestUrl(state.activeFrenteId, raw, ws.pathParams);
  const params = readQueryParamRows().filter((p) => p.key.trim());
  let suffix = "";
  if (params.length > 0) {
    const qs = new URLSearchParams();
    params.forEach((p) => qs.set(p.key.trim(), p.value));
    suffix = (resolved.includes("?") ? "&" : "?") + qs.toString();
  }
  $("resolved-url-preview").textContent = resolved
    ? `URL final: ${resolved}${suffix}`
    : "Informe uma URL completa (http://... ou https://...) ou defina a Base URL da frente.";
}

function showRequestError(message) {
  const el = $("req-error-banner");
  el.textContent = message;
  el.classList.remove("hidden");
}

function hideRequestError() {
  const el = $("req-error-banner");
  el.textContent = "";
  el.classList.add("hidden");
}

// ── Execute Proxy Request & Single-Request AI Reader ────────
async function sendApiRequest(alsoReadWithAi) {
  hideRequestError();
  saveCurrentFormToWorkspace();

  const frenteId = state.activeFrenteId;
  const ws = ensureFrenteWorkspace(frenteId);
  const resolvedUrl = resolveRequestUrl(frenteId, ws.url, ws.pathParams);

  const missingPathParams = extractPathParams(resolvedUrl);
  if (missingPathParams.length > 0) {
    showRequestError(
      `Preencha o(s) parâmetro(s) de caminho obrigatório(s) antes de enviar: ${missingPathParams
        .map((p) => `:${p}`)
        .join(", ")}`
    );
    return;
  }

  if (!resolvedUrl || !/^https?:\/\//i.test(resolvedUrl)) {
    showRequestError(
      "Informe uma URL completa começando com http:// ou https://, ou salve a Base URL desta frente acima para usar caminhos relativos."
    );
    return;
  }

  let parsedHeaders = {};
  try {
    const hRaw = (ws.headersText || "").trim();
    if (hRaw) {
      const obj = JSON.parse(hRaw);
      if (typeof obj !== "object" || obj === null || Array.isArray(obj)) {
        throw new Error("Headers devem ser um objeto JSON.");
      }
      for (const [k, v] of Object.entries(obj)) {
        parsedHeaders[k] = String(v);
      }
    }
  } catch (err) {
    showRequestError(`Headers JSON inválidos: ${err.message}`);
    return;
  }

  let parsedBody = undefined;
  const bodyRaw = (ws.bodyText || "").trim();
  if (ws.method !== "GET" && bodyRaw) {
    try {
      parsedBody = JSON.parse(bodyRaw);
    } catch {
      parsedBody = bodyRaw;
    }
  }

  const queryMap = {};
  for (const row of ws.queryParams) {
    if (row.key.trim()) {
      queryMap[row.key.trim()] = row.value;
    }
  }

  setRequestButtonsLoading(true);
  try {
    const res = await fetch("/api/proxy/request", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        frenteId,
        method: ws.method,
        url: resolvedUrl,
        headers: parsedHeaders,
        queryParams: queryMap,
        ...(parsedBody !== undefined ? { body: parsedBody } : {}),
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      showRequestError(data.error || `Erro HTTP ${res.status} ao chamar proxy.`);
      return;
    }

    ws.lastProxyResult = data;
    ws.lastAiResult = null;

    const historyEntry = {
      id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
      frenteId,
      requestSnapshot: {
        rawUrl: ws.url,
        pathParams: { ...(ws.pathParams || {}) },
        pathParamMeta: { ...(ws.pathParamMeta || {}) },
        queryParams: ws.queryParams.map((p) => ({ ...p })),
        headersText: ws.headersText,
        bodyText: ws.bodyText,
      },
      proxyResult: data,
      aiResult: null,
    };
    state.history.unshift(historyEntry);
    $("history-count").textContent = String(state.history.length);

    renderProxyResult(data, null);

    if (alsoReadWithAi) {
      await readCurrentResponseWithAi(historyEntry);
    }
  } catch (err) {
    showRequestError(`Falha ao comunicar com o servidor DataHub: ${err.message}`);
  } finally {
    setRequestButtonsLoading(false);
  }
}

async function readCurrentResponseWithAi(historyEntryRef = null) {
  const ws = ensureFrenteWorkspace(state.activeFrenteId);
  if (!ws.lastProxyResult) return;

  const proxyResult = ws.lastProxyResult;
  $("btn-read-ai").disabled = true;
  $("ai-mode-badge").textContent = "Lendo...";
  $("ai-output").innerHTML = `<p class="muted">Lendo exclusivamente o retorno desta requisição...</p>`;

  try {
    const res = await fetch("/api/ai/read", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        frenteId: proxyResult.frenteId,
        method: proxyResult.request.method,
        url: proxyResult.request.resolvedUrl,
        status: proxyResult.response.status,
        contentType: proxyResult.response.contentType,
        data: proxyResult.response.data,
      }),
    });

    const aiResult = await res.json();
    if (!res.ok) {
      $("ai-mode-badge").textContent = "Erro";
      $("ai-output").innerHTML = `<div class="error-banner">${escapeHtml(aiResult.error || "Erro ao ler resposta com IA.")}</div>`;
      return;
    }

    ws.lastAiResult = aiResult;
    if (historyEntryRef) {
      historyEntryRef.aiResult = aiResult;
    } else {
      const latest = state.history.find((h) => h.proxyResult === proxyResult);
      if (latest) latest.aiResult = aiResult;
    }

    renderAiReading(aiResult);
  } catch (err) {
    $("ai-mode-badge").textContent = "Erro";
    $("ai-output").innerHTML = `<div class="error-banner">${escapeHtml(err.message)}</div>`;
  } finally {
    $("btn-read-ai").disabled = false;
  }
}

function setRequestButtonsLoading(isLoading) {
  $("btn-send-only").disabled = isLoading;
  $("btn-send-and-read").disabled = isLoading;
  $("btn-send-only").textContent = isLoading ? "Enviando..." : "Enviar Requisição";
  $("btn-send-and-read").textContent = isLoading ? "Processando..." : "Enviar e Ler com IA";
}

function renderProxyResult(proxyResult, aiResult) {
  $("response-workspace").classList.remove("hidden");

  const r = proxyResult.response;
  const statusEl = $("resp-status-badge");
  statusEl.textContent = `${r.status} ${r.statusText || ""}`.trim();
  statusEl.className = `status-badge ${r.ok ? "status-ok" : "status-err"}`;

  $("resp-time-badge").textContent = `${r.durationMs} ms`;
  $("resp-size-badge").textContent = formatBytes(r.sizeBytes);
  $("resp-type-badge").textContent = r.contentType.split(";")[0];

  $("raw-filter").value = "";
  renderRawViewer(proxyResult);

  if (aiResult) {
    renderAiReading(aiResult);
  } else {
    $("ai-mode-badge").textContent = "Aguardando";
    $("ai-output").innerHTML = `
      <p class="muted">
        Resposta recebida. Clique em <strong>Ler apenas esta resposta com IA</strong> para ver a descrição fiel do conteúdo retornado por esta chamada.
      </p>
    `;
  }
}

function getFormattedRawText(proxyResult) {
  const r = proxyResult.response;
  if (r.isJson) {
    return JSON.stringify(r.data, null, 2);
  }
  return r.rawText || "(corpo vazio)";
}

function renderRawViewer(proxyResult) {
  const fullText = getFormattedRawText(proxyResult);
  const filter = ($("raw-filter").value || "").trim().toLowerCase();

  if (!filter) {
    $("raw-output").textContent = fullText;
    return;
  }

  const matchingLines = fullText
    .split("\n")
    .filter((line) => line.toLowerCase().includes(filter));

  $("raw-output").textContent =
    matchingLines.length > 0
      ? matchingLines.join("\n")
      : `Nenhuma linha contendo "${filter}".`;
}

function renderAiReading(aiResult) {
  const modeLabel =
    aiResult.mode === "gemini_ai"
      ? `Gemini AI · ${aiResult.model}`
      : "Inspetor Estrutural Local";
  $("ai-mode-badge").textContent = modeLabel;

  const rd = aiResult.reading || {};
  const fieldsRows = (rd.estrutura_e_campos || [])
    .map(
      (f) => `
      <tr>
        <td><code>${escapeHtml(f.campo)}</code></td>
        <td>${escapeHtml(f.descricao_conteudo)}</td>
      </tr>
    `
    )
    .join("");

  const itemsHtml =
    rd.itens_ou_registros && rd.itens_ou_registros.length
      ? `<ul>${rd.itens_ou_registros.map((i) => `<li>${escapeHtml(i)}</li>`).join("")}</ul>`
      : `<p class="muted">Nenhum registro detalhado encontrado no payload.</p>`;

  const notesHtml =
    rd.observacoes_do_payload && rd.observacoes_do_payload.length
      ? `
        <div class="ai-block ai-notes">
          <h4>Observações do Payload</h4>
          <ul>${rd.observacoes_do_payload.map((n) => `<li>${escapeHtml(n)}</li>`).join("")}</ul>
        </div>
      `
      : "";

  $("ai-output").innerHTML = `
    <div class="ai-block">
      <h4>1. O que esta resposta retornou</h4>
      <p>${escapeHtml(rd.resumo_factual || "")}</p>
    </div>
    <div class="ai-block">
      <h4>2. Estrutura e Campos</h4>
      ${
        fieldsRows
          ? `<table class="fields-table">
              <thead><tr><th>Campo</th><th>Conteúdo retornado</th></tr></thead>
              <tbody>${fieldsRows}</tbody>
            </table>`
          : `<p class="muted">Nenhum campo estruturado retornado.</p>`
      }
    </div>
    <div class="ai-block">
      <h4>3. Itens / Registros Encontrados</h4>
      ${itemsHtml}
    </div>
    ${notesHtml}
  `;
}

// ── Render: History ─────────────────────────────────────────
function renderHistory() {
  $("history-count").textContent = String(state.history.length);
  if (state.history.length === 0) {
    $("history-list").innerHTML = `
      <div class="empty-box">Nenhuma requisição feita nesta sessão ainda.</div>
    `;
    return;
  }

  $("history-list").innerHTML = state.history
    .map((entry, idx) => {
      const f = getFrenteById(entry.frenteId);
      const r = entry.proxyResult.response;
      return `
        <div class="history-item">
          <div class="history-meta">
            <div class="meta-pills">
              <span class="frente-badge">${escapeHtml(f?.code || entry.frenteId)}</span>
              <span class="method-tag">${escapeHtml(entry.proxyResult.request.method)}</span>
              <span class="status-badge ${r.ok ? "status-ok" : "status-err"}">${r.status}</span>
              <span class="meta-pill">${r.durationMs} ms</span>
              <span class="meta-pill">${entry.aiResult ? "Com leitura IA" : "Somente bruto"}</span>
            </div>
            <div class="history-url">${escapeHtml(entry.proxyResult.request.resolvedUrl)}</div>
          </div>
          <button class="btn-secondary history-reopen" data-idx="${idx}">Reabrir na frente</button>
        </div>
      `;
    })
    .join("");

  document.querySelectorAll(".history-reopen").forEach((btn) => {
    btn.addEventListener("click", () => {
      const entry = state.history[Number(btn.dataset.idx)];
      if (!entry) return;
      const ws = ensureFrenteWorkspace(entry.frenteId);
      ws.method = entry.proxyResult.request.method;
      ws.url = entry.requestSnapshot?.rawUrl ?? entry.proxyResult.request.resolvedUrl;
      ws.pathParams = entry.requestSnapshot?.pathParams
        ? { ...entry.requestSnapshot.pathParams }
        : {};
      ws.pathParamMeta = entry.requestSnapshot?.pathParamMeta
        ? { ...entry.requestSnapshot.pathParamMeta }
        : {};
      ws.queryParams = entry.requestSnapshot?.queryParams
        ? entry.requestSnapshot.queryParams.map((p) => ({ ...p }))
        : [];
      ws.headersText = entry.requestSnapshot?.headersText ?? "{}";
      ws.bodyText = entry.requestSnapshot?.bodyText ?? "";
      ws.lastProxyResult = entry.proxyResult;
      ws.lastAiResult = entry.aiResult;
      openFrente(entry.frenteId);
    });
  });
}

// ── Event Wiring & Init ─────────────────────────────────────
function wireEvents() {
  $("nav-overview").addEventListener("click", openOverview);
  $("nav-history").addEventListener("click", openHistory);
  document.querySelectorAll(".nav-item[data-frente]").forEach((btn) => {
    btn.addEventListener("click", () => openFrente(btn.dataset.frente));
  });

  $("btn-save-base-url").addEventListener("click", () => {
    const val = $("frente-base-url").value.trim();
    state.baseUrls[state.activeFrenteId] = val;
    saveJsonStorage(STORAGE_BASE_URLS_KEY, state.baseUrls);
    $("base-url-feedback").textContent = val
      ? `Base URL salva para esta frente: ${val}`
      : "Base URL limpa.";
    updateResolvedUrlPreview();
  });

  $("req-method").addEventListener("change", saveCurrentFormToWorkspace);
  $("req-url").addEventListener("input", () => {
    saveCurrentFormToWorkspace();
    renderPathParamsBar();
    updateResolvedUrlPreview();
  });
  $("req-headers").addEventListener("input", saveCurrentFormToWorkspace);
  $("req-body").addEventListener("input", saveCurrentFormToWorkspace);

  document.querySelectorAll(".subtab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".subtab").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".subpanel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      $(btn.dataset.subtab).classList.add("active");
    });
  });

  $("btn-add-param").addEventListener("click", () => {
    const rows = readQueryParamRows();
    rows.push({ key: "", value: "" });
    renderQueryParamRows(rows);
  });

  $("btn-save-shortcut").addEventListener("click", () => {
    saveCurrentFormToWorkspace();
    const ws = ensureFrenteWorkspace(state.activeFrenteId);
    const url = ws.url.trim();
    if (!url) {
      showRequestError("Informe uma URL ou caminho antes de salvar um atalho.");
      return;
    }
    const name = $("shortcut-name").value.trim() || `${ws.method} ${url}`;
    const list = state.localShortcuts[state.activeFrenteId] || [];
    list.push({
      name,
      method: ws.method,
      url,
      pathParams: { ...(ws.pathParams || {}) },
      pathParamMeta: { ...(ws.pathParamMeta || {}) },
      queryParams: ws.queryParams,
      headersText: ws.headersText,
      bodyText: ws.bodyText,
    });
    state.localShortcuts[state.activeFrenteId] = list;
    saveJsonStorage(STORAGE_SHORTCUTS_KEY, state.localShortcuts);
    $("shortcut-name").value = "";
    renderLocalShortcuts(state.activeFrenteId);
    renderOverview();
  });

  $("btn-send-only").addEventListener("click", () => sendApiRequest(false));
  $("btn-send-and-read").addEventListener("click", () => sendApiRequest(true));
  $("btn-read-ai").addEventListener("click", () => readCurrentResponseWithAi());

  $("raw-filter").addEventListener("input", () => {
    const ws = ensureFrenteWorkspace(state.activeFrenteId);
    if (ws.lastProxyResult) renderRawViewer(ws.lastProxyResult);
  });

  $("btn-copy-raw").addEventListener("click", async () => {
    const ws = ensureFrenteWorkspace(state.activeFrenteId);
    if (!ws.lastProxyResult) return;
    try {
      await navigator.clipboard.writeText(getFormattedRawText(ws.lastProxyResult));
      $("btn-copy-raw").textContent = "Copiado!";
      setTimeout(() => {
        $("btn-copy-raw").textContent = "Copiar";
      }, 1500);
    } catch {
      // Ignore clipboard failure
    }
  });

  $("btn-clear-history").addEventListener("click", () => {
    state.history = [];
    renderHistory();
  });
}

async function init() {
  wireEvents();
  try {
    const [healthRes, frentesRes] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/frentes"),
    ]);
    const health = await healthRes.json();
    const frentesData = await frentesRes.json();

    state.frentes = frentesData.frentes || [];
    state.aiConfigured = Boolean(health.ai?.configured);
    state.aiModel = health.ai?.model || "gemini-2.5-flash";

    $("server-status").textContent = "Servidor: online";
    $("ai-mode-status").textContent = state.aiConfigured
      ? `IA: ${state.aiModel} ativo`
      : "IA: inspetor local (sem GEMINI_API_KEY)";

    renderOverview();
  } catch (err) {
    $("server-status").textContent = "Servidor: offline";
    $("ai-mode-status").textContent = `Erro ao carregar: ${err.message}`;
  }
}

init();
