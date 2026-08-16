/**
 * Model Fusion Command Center - Frontend Single Page Application Controller (app.js)
 * Interacts with server.py REST APIs to render pipeline state, VSA slices,
 * 3-Zone Evaluation Matrix, CodeUltra rules, LanceDB memory, Grill-Me, and API Keys.
 */

const API_BASE = "";

// Global App State
const state = {
  activeTab: "pipeline",
  slices: [],
  config: null,
  archetypes: null,
  lancedb: null,
  harnessState: null,
  csrfToken: ""
};

// Model Presets Library
let MODEL_PRESETS = [
  { group: "OpenRouter (Thinking & Cloud Models)", models: [
    "thinkingmachines/inkling",
    "google/gemini-3.6-flash-thinking",
    "google/gemini-3.5-flash-lite-thinking",
    "openai/gpt-5.6-luna-thinking",
    "openai/gpt-5.6-terra-thinking",
    "openai/gpt-5.6-sol-thinking",
    "anthropic/claude-5-sonnet-thinking",
    "anthropic/claude-4.8-opus-thinking",
    "anthropic/claude-4.5-haiku-thinking",
    "anthropic/claude-5-fable-thinking",
    "mistralai/mistral-4-small-thinking",
    "mistralai/devstral-2-thinking",
    "mistralai/codestral-thinking",
    "moonshotai/kimi-k3-thinking",
    "moonshotai/kimi-k3",
    "zhipuai/glm-5.2-thinking",
    "zhipuai/glm-5.2",
    "laguna/laguna-xs-2.1-thinking",
    "laguna/laguna-xs-2.1",
    "laguna/laguna-s-2.1-thinking",
    "laguna/laguna-s-2.1",
    "deepseek/deepseek-r1",
    "qwen/qwen-2.5-coder-32b-instruct"
  ]},
  { group: "Google Gemini (Native Thinking & Fast)", models: [
    "gemini-3.6-flash-thinking",
    "gemini-3.5-flash-lite-thinking",
    "gemini-2.0-flash",
    "gemini-1.5-pro"
  ]},
  { group: "OpenAI (Native GPT-5.6 Thinking & o-Series)", models: [
    "gpt-5.6-luna-thinking",
    "gpt-5.6-terra-thinking",
    "gpt-5.6-sol-thinking",
    "gpt-4o",
    "o3-mini"
  ]},
  { group: "Anthropic Claude (Native Thinking)", models: [
    "claude-5-sonnet-thinking",
    "claude-4.8-opus-thinking",
    "claude-4.5-haiku-thinking",
    "claude-5-fable-thinking",
    "claude-3-5-sonnet-latest"
  ]},
  { group: "Mistral AI (Native Thinking & Devstral)", models: [
    "mistral-4-small-thinking",
    "devstral-2-thinking",
    "codestral-thinking",
    "mistral-large-2411"
  ]},
  { group: "RunPod Hosted Models (Serverless / Pod)", models: [
    "runpod/vllm-deepseek-r1",
    "runpod/vllm-qwen2.5-coder-32b",
    "runpod/vllm-llama-3.3-70b",
    "runpod/custom-endpoint"
  ]},
  { group: "Local GGUF (llama.cpp / GPU)", models: [
    "deepseek-r1-14b.gguf",
    "qwen2.5-coder-14b.gguf",
    "llama-3.1-8b-instruct.gguf"
  ]}
];

// Initialization
document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initEvents();
  fetchInitialData();
  startLogPolling();
});

// Helper for Secure Authenticated POST Requests with CSRF Token
async function postApi(path, payload = {}) {
  const headers = {
    "Content-Type": "application/json"
  };
  if (state.csrfToken) {
    headers["X-CSRF-Token"] = state.csrfToken;
  }
  return fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers,
    body: JSON.stringify(payload)
  });
}

// Tab Navigation Controller
function initTabs() {
  const navItems = document.querySelectorAll(".nav-item");
  navItems.forEach((item) => {
    item.addEventListener("click", () => {
      const tabKey = item.getAttribute("data-tab");
      switchTab(tabKey);
    });
  });
}

function switchTab(tabKey) {
  state.activeTab = tabKey;
  
  // Update sidebar menu highlight
  document.querySelectorAll(".nav-item").forEach((item) => {
    item.classList.toggle("active", item.getAttribute("data-tab") === tabKey);
  });

  // Update visible pane
  document.querySelectorAll(".tab-pane").forEach((pane) => {
    pane.classList.toggle("active", pane.id === `tab-${tabKey}`);
  });

  // Trigger tab-specific refresh
  if (tabKey === "slices") renderSlices();
  if (tabKey === "matrix") renderMatrixTab();
  if (tabKey === "codeultra") renderCodeUltraTab();
  if (tabKey === "hardware") renderHardwareTab();
  if (tabKey === "memory") renderMemoryTab();
  if (tabKey === "apikeys") renderApiKeysTab();
  if (tabKey === "okf") renderOKFTab();
}

// Initial Data Fetching
async function fetchInitialData() {
  try {
    await fetchStatus();
    await fetchModels();
    await fetchSlices();
    await fetchArchetypes();
    await fetchConfig();
  } catch (err) {
    console.error("[!] Error fetching initial data:", err);
  }
}

async function fetchModels() {
  try {
    const res = await fetch(`${API_BASE}/api/models`);
    if (!res.ok) return;
    const data = await res.json();
    if (data.model_presets) {
      MODEL_PRESETS = data.model_presets;
    }
  } catch (err) {
    console.error("Models fetch failed:", err);
  }
}

async function fetchStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/status`);
    if (!res.ok) return;
    const data = await res.json();

    // Fetch CSRF token securely via dedicated route
    try {
      const csrfRes = await fetch(`${API_BASE}/api/csrf`);
      if (csrfRes.ok) {
        const csrfData = await csrfRes.json();
        if (csrfData.csrf_token) {
          state.csrfToken = csrfData.csrf_token;
        }
      }
    } catch (csrfErr) {
      console.warn("CSRF token fetch failed:", csrfErr);
    }
    
    // Update Header Pills
    if (data.vram_status) {
      document.getElementById("val-vram").textContent = `${data.vram_status.used_vram_gb} GB / ${data.vram_status.total_vram_gb} GB`;
      document.getElementById("val-engine").textContent = data.vram_status.active_model;
    }
    if (data.slices_summary) {
      document.getElementById("val-slices").textContent = `${data.slices_summary.completed} / ${data.slices_summary.total} Done`;
    }
  } catch (err) {
    console.error("Status fetch failed:", err);
  }
}

async function fetchSlices() {
  try {
    const res = await fetch(`${API_BASE}/api/slices`);
    if (!res.ok) return;
    const data = await res.json();
    state.slices = data.slices || [];
    renderSlices();
    updateMatrixDropdown();
  } catch (err) {
    console.error("Slices fetch failed:", err);
  }
}

async function fetchArchetypes() {
  try {
    const res = await fetch(`${API_BASE}/api/archetypes`);
    if (!res.ok) return;
    state.archetypes = await res.json();
  } catch (err) {
    console.error("Archetypes fetch failed:", err);
  }
}

async function fetchConfig() {
  try {
    const res = await fetch(`${API_BASE}/api/config`);
    if (!res.ok) return;
    const data = await res.json();
    state.config = data.config;
    const langSelect = document.getElementById("select-global-lang");
    if (langSelect && data.config && data.config.language) {
      langSelect.value = data.config.language;
    }

    const pDirInput = document.getElementById("input-project-dir");
    const pDirHeader = document.getElementById("val-project-dir");
    const pDirAbs = document.getElementById("val-abs-project-dir");

    const activePdir = (data.config && data.config.project_dir) ? data.config.project_dir : ".";
    if (pDirInput) pDirInput.value = activePdir;
    if (pDirHeader) pDirHeader.textContent = activePdir;
    if (pDirAbs) pDirAbs.textContent = data.abs_project_dir || activePdir;
  } catch (err) {
    console.error("Config fetch failed:", err);
  }
}

// Global Event Listeners Initializer
function initEvents() {
  // Global Run Button
  document.getElementById("btn-global-run")?.addEventListener("click", () => {
    runSlice(null);
  });

  // Project Directory Save Listener
  document.getElementById("btn-save-project-dir")?.addEventListener("click", async () => {
    const inputEl = document.getElementById("input-project-dir");
    const newDir = inputEl ? inputEl.value.trim() : ".";
    if (!state.config) state.config = {};
    state.config.project_dir = newDir || ".";
    try {
      const res = await postApi("/api/config", { config: state.config });
      if (res.ok) {
        alert(`Ziel-Projektordner erfolgreich auf '${newDir}' festgelegt.`);
        await fetchConfig();
        await fetchSlices();
      }
    } catch (err) {
      alert("Fehler beim Speichern des Projektordners: " + err);
    }
  });

  // HuggingFace Model Downloader Listener
  document.getElementById("btn-download-hf-model")?.addEventListener("click", handleHfModelDownload);

  // Language Selector Listener
  document.getElementById("select-global-lang")?.addEventListener("change", async (e) => {
    const newLang = e.target.value;
    if (state.config) {
      state.config.language = newLang;
      try {
        await postApi("/api/config", { config: state.config });
      } catch (err) {
        console.error("Failed to update language:", err);
      }
    }
  });

  // Modal Handlers
  document.getElementById("btn-open-add-slice-modal")?.addEventListener("click", () => {
    document.getElementById("modal-add-slice")?.classList.add("open");
  });

  document.getElementById("btn-close-slice-modal")?.addEventListener("click", closeModal);
  document.getElementById("btn-cancel-slice")?.addEventListener("click", closeModal);

  document.getElementById("btn-save-slice")?.addEventListener("click", async () => {
    const name = document.getElementById("new-slice-name").value.trim();
    const desc = document.getElementById("new-slice-desc").value.trim();
    if (!name) return alert("Please enter a slice name!");

    try {
      const res = await postApi("/api/slices/add", { name, description: desc });
      if (res.ok) {
        closeModal();
        await fetchSlices();
        document.getElementById("new-slice-name").value = "";
        document.getElementById("new-slice-desc").value = "";
      }
    } catch (err) {
      alert("Failed to add slice: " + err);
    }
  });

  // Clear Terminal
  document.getElementById("btn-clear-logs")?.addEventListener("click", () => {
    const term = document.getElementById("terminal-output");
    if (term) term.innerHTML = `<div class="log-line system">[SYSTEM] Console output cleared.</div>`;
  });

  // Simulator Test Button
  document.getElementById("btn-test-gate")?.addEventListener("click", testPredictiveGate);

  // Matrix Slice Select
  document.getElementById("select-matrix-slice")?.addEventListener("change", (e) => {
    loadMatrixSpec(e.target.value);
  });

  // Grill-Me Run
  document.getElementById("btn-run-grill")?.addEventListener("click", runGrillMe);
  document.getElementById("btn-generate-slices-grill")?.addEventListener("click", generateSlicesFromGrill);

  // Sonar Threat Research Run
  document.getElementById("btn-run-research")?.addEventListener("click", runThreatResearch);

  // Save Role Configs Button
  document.getElementById("btn-save-config")?.addEventListener("click", saveHardwareConfig);

  // Save API Keys Button
  document.getElementById("btn-save-apikeys")?.addEventListener("click", saveApiKeys);
}

function closeModal() {
  document.getElementById("modal-add-slice")?.classList.remove("open");
}

// Render Slice Cards
function renderSlices() {
  const container = document.getElementById("slice-cards-container");
  if (!container) return;

  if (state.slices.length === 0) {
    container.innerHTML = `<p style="color:var(--text-muted)">No active development slices found in <code>docs/active_task.md</code>.</p>`;
    return;
  }

  container.innerHTML = state.slices.map(s => `
    <div class="slice-card">
      <div class="slice-card-header">
        <span class="slice-name">${escapeHtml(s.name)}</span>
        <span class="slice-status-badge ${s.completed ? 'badge-done' : 'badge-open'}">
          ${s.completed ? 'COMPLETED' : 'OPEN'}
        </span>
      </div>
      <p class="slice-desc">${escapeHtml(s.description)}</p>
      <div class="slice-actions">
        <button class="btn btn-secondary btn-sm btn-toggle-slice" data-name="${escapeHtml(s.name)}" data-completed="${s.completed}">
          ${s.completed ? 'Mark Open' : 'Mark Done'}
        </button>
        <button class="btn btn-primary btn-sm btn-run-single-slice" data-name="${escapeHtml(s.name)}">
          Run Harness Slice
        </button>
        <button class="btn btn-danger btn-sm btn-delete-slice" data-name="${escapeHtml(s.name)}" title="Slice löschen">
          Löschen
        </button>
      </div>
    </div>
  `).join('');

  // Attach card event listeners
  document.querySelectorAll(".btn-toggle-slice").forEach(btn => {
    btn.addEventListener("click", async () => {
      const name = btn.getAttribute("data-name");
      const currentDone = btn.getAttribute("data-completed") === "true";
      await toggleSlice(name, !currentDone);
    });
  });

  document.querySelectorAll(".btn-run-single-slice").forEach(btn => {
    btn.addEventListener("click", () => {
      const name = btn.getAttribute("data-name");
      runSlice(name);
    });
  });

  document.querySelectorAll(".btn-delete-slice").forEach(btn => {
    btn.addEventListener("click", async () => {
      const name = btn.getAttribute("data-name");
      if (confirm(`Möchtest du die Slice "${name}" wirklich löschen?`)) {
        await deleteSlice(name);
      }
    });
  });
}

async function toggleSlice(name, completed) {
  try {
    await postApi("/api/slices/toggle", { name, completed });
    await fetchSlices();
    await fetchStatus();
  } catch (err) {
    console.error("Toggle slice failed:", err);
  }
}

async function deleteSlice(name) {
  try {
    const res = await postApi("/api/slices/delete", { name });
    const data = await res.json();
    if (data.success) {
      await fetchSlices();
      await fetchStatus();
    } else {
      alert(`Fehler beim Löschen von Slice "${name}".`);
    }
  } catch (err) {
    console.error("Delete slice failed:", err);
  }
}

// Run Slice Harness Process
async function runSlice(name) {
  switchTab("pipeline");
  try {
    const res = await postApi("/api/run", { slice: name });
    const data = await res.json();
    if (!res.ok) alert(data.error || "Execution failed");
  } catch (err) {
    alert("Error starting harness: " + err);
  }
}

// Log Polling for Live Terminal
function startLogPolling() {
  setInterval(async () => {
    try {
      const res = await fetch(`${API_BASE}/api/logs`);
      if (!res.ok) return;
      const data = await res.json();
      state.harnessState = data;
      renderLogs(data);
    } catch (err) {
      // Silent error during poll
    }
  }, 1500);
}

function renderLogs(data) {
  const term = document.getElementById("terminal-output");
  if (!term) return;
  
  const logs = data.logs || [];
  if (logs.length === 0) return;

  let queueHeader = "";
  if (data.gpu_queue) {
    const q = data.gpu_queue;
    const activeJobs = (data.jobs || []).filter(j => j.is_running).length;
    if (activeJobs > 0 || q.gpu_busy) {
      queueHeader = `<div class="log-line system" style="color: #60a5fa; font-weight: bold; border-bottom: 1px dashed rgba(255,255,255,0.1); padding-bottom: 4px; margin-bottom: 8px;">` +
        `⚡ Parallel Jobs Active: ${activeJobs} | Cloud APIs: Parallel | llama.cpp GPU Queue: ${q.gpu_busy ? '🔒 BUSY' : '🟢 IDLE'} (${q.queued_waiters} waiting)` +
        `</div>`;
    }
  }

  term.innerHTML = queueHeader + logs.map(l => {
    let cls = "log-line";
    if (l.includes("[SYSTEM]")) cls += " system";
    if (l.includes("[ERROR]") || l.includes("[EXCEPTION]")) cls += " error";
    if (l.includes("[GPU Queue]")) cls += " warning";
    if (l.includes("[GPU Lock Acquired]")) cls += " success";
    return `<div class="${cls}">${escapeHtml(l)}</div>`;
  }).join('');

  term.scrollTop = term.scrollHeight;
}

// 3-Zone Evaluation Matrix Handler
function updateMatrixDropdown() {
  const select = document.getElementById("select-matrix-slice");
  if (!select) return;
  select.innerHTML = state.slices.map(s => `
    <option value="${escapeHtml(s.name)}">${escapeHtml(s.name)}</option>
  `).join('');
  if (state.slices.length > 0) {
    loadMatrixSpec(state.slices[0].name);
  }
}

function renderMatrixTab() {
  const select = document.getElementById("select-matrix-slice");
  if (select && select.value) {
    loadMatrixSpec(select.value);
  }
}

async function loadMatrixSpec(sliceName) {
  const filenameEl = document.getElementById("spec-filename");
  const contentEl = document.getElementById("matrix-spec-content");
  if (filenameEl) filenameEl.textContent = `${sliceName}.md`;

  try {
    const res = await fetch(`${API_BASE}/api/slice_spec?name=${encodeURIComponent(sliceName)}`);
    if (!res.ok) return;
    const data = await res.json();
    if (contentEl) contentEl.textContent = data.content;
  } catch (err) {
    if (contentEl) contentEl.textContent = "Failed to load matrix spec file.";
  }
}

// CodeUltra Gate Simulator & Rule Display
function renderCodeUltraTab() {
  const container = document.getElementById("contracts-grid-container");
  if (!container || !state.archetypes) return;

  const rules = state.archetypes.archetypes || [];

  container.innerHTML = rules.map(r => `
    <div class="contract-rule-card">
      <h4 style="color:var(--accent-cyan);">${escapeHtml(r.name)}</h4>
      <div style="font-size:0.8rem;color:var(--text-secondary);">
        <strong>Core Criteria:</strong> ${r.core.map(c => `<span class="rule-code">[${escapeHtml(c)}]</span>`).join(' ')}
      </div>
      <div style="font-size:0.8rem;color:var(--text-muted);margin-top:4px;">
        <strong>Full Criteria:</strong> ${r.full.map(c => `<span style="color:var(--accent-violet);">[${escapeHtml(c)}]</span>`).join(' ')}
      </div>
    </div>
  `).join('');
}

async function testPredictiveGate() {
  const filepath = document.getElementById("sim-filepath").value.trim();
  const tier = document.getElementById("sim-tier").value;
  const resultBox = document.getElementById("sim-result");

  if (!filepath || !resultBox) return;

  try {
    const res = await postApi("/api/classify_file", { filepath, tier });
    const data = await res.json();
    resultBox.innerHTML = `
      <div style="color:var(--accent-emerald);font-weight:700;margin-bottom:8px;">
        Matched Archetypes: ${data.archetypes.join(', ')}
      </div>
      <pre style="white-space:pre-wrap;line-height:1.5;">${escapeHtml(data.predictive_gate_md)}</pre>
    `;
  } catch (err) {
    resultBox.innerHTML = `<span style="color:var(--accent-rose)">Failed to test predictive gate.</span>`;
  }
}

const ROLE_DESCRIPTIONS = {
  brainstorming: {
    title: "1. Brainstorming & Grill-Me",
    job: "Anforderungs-Analyse & Vorab-Befragung",
    desc: "Erstellt initiale Anforderungen und führt das interaktive 'Grill-Me'-Interview durch, um architektonische Unklarheiten und Sicherheitsannahmen zu klären, bevor Code generiert wird."
  },
  arch_draft_a: {
    title: "2. Architecture Draft A",
    job: "Erster Architektur-Entwurf (Cloud API)",
    desc: "Generiert den ersten unabhängigen Architektur-Entwurf (Klassenstruktur, VSA-Slices, Zod-Schemas). Nutzt meist ein schnelles Cloud-Modell wie Gemini 2.0 Flash."
  },
  arch_draft_b: {
    title: "3. Architecture Draft B",
    job: "Zweiter Architektur-Entwurf (Local GPU)",
    desc: "Erzeugt einen zweiten, völlig unabhängigen Architektur-Entwurf. Nutzt bevorzugt ein lokales Reasoning-Modell (wie DeepSeek-R1-14B), um Ausrichtungs-Bias (Model Alignment Bias) zu verhindern (Double-Fusion Prinzip)."
  },
  arch_judge: {
    title: "4. Architecture Judge & Fusion",
    job: "Architektur-Richter & Fusions-Engine",
    desc: "Vergleicht Entwurf A und Entwurf B streng anonymisiert, führt die stärksten Entwurfsmuster beider Modelle zusammen und erstellt die finale Slice-Spezifikation."
  },
  codemonkey: {
    title: "5. CodeMonkey (Implementation)",
    job: "Code-Generierungs-Agent",
    desc: "Der Entwickler-Agent. Generiert den exakten TypeScript-Code (Handlers, Schemas, Repositories) unter strikter Beachtung aller abgeleiteten Predictive Review Gates."
  },
  vitest_runner: {
    title: "6. Vitest Test Runner",
    job: "Automatisierte Regressionstests",
    desc: "Führt Unit- und Integrationstests aus. Tritt ein Fehler auf, wird das Testlog automatisch an CodeMonkey zur Selbstkorrektur zurückgeführt."
  },
  review_draft_a: {
    title: "7. Review Draft A",
    job: "Erster Sicherheits-Auditor",
    desc: "Prüft den geschriebenen Code unabhängig gegen den CodeUltra Review Contract auf Schwachstellen (CWE, OWASP 2025, IDOR, Injection)."
  },
  review_draft_b: {
    title: "8. Review Draft B",
    job: "Zweiter Sicherheits-Auditor",
    desc: "Bietet eine zweite unabhängige Sicherheits-Überprüfung (meist lokal auf DeepSeek-R1), um Halluzinationen bei Audits zu vermeiden."
  },
  review_judge: {
    title: "9. Review Judge & Fusion",
    job: "Lead Security Review Judge",
    desc: "Führt die Audits von Review A und B anonymisiert zusammen, dedupliziert Befunde, bewertet CWE/CVSS-Scores und erteilt die [DECISION: PASS] oder [DECISION: FAIL] Freigabe."
  },
  fallback_auditor: {
    title: "10. Fallback Escalation Auditor",
    job: "Eskalations-Auditor bei Fehlschlägen",
    desc: "Wird automatisch aufgerufen, wenn der Security-Review-Loop nach 2 Versuchen fehlschlägt. Schaltet auf ein Hochleistungs-Modell (z. B. Claude 3.5 Sonnet über OpenRouter), um tiefe Fix-Empfehlungen zu liefern."
  }
};

function openRoleInfoModal(roleId) {
  const info = ROLE_DESCRIPTIONS[roleId] || {
    title: roleId,
    job: "Pipeline Rolle",
    desc: "Keine detaillierte Beschreibung verfügbar."
  };

  let modal = document.getElementById("modal-role-info");
  if (!modal) {
    modal = document.createElement("div");
    modal.id = "modal-role-info";
    modal.className = "modal-backdrop";
    document.body.appendChild(modal);
  }

  modal.innerHTML = `
    <div class="modal-card" style="width: 480px; max-width: 90vw; background: var(--bg-surface); border: 1px solid var(--accent-cyan); border-radius: 16px; padding: 24px; box-shadow: 0 10px 30px rgba(0,0,0,0.6);">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom: 12px;">
        <div>
          <span style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; color:var(--accent-cyan); display:block; margin-bottom:4px;">
            ${escapeHtml(info.job)}
          </span>
          <h3 style="margin:0; font-size:1.15rem; color:var(--text-primary);">${escapeHtml(info.title)}</h3>
        </div>
        <button onclick="document.getElementById('modal-role-info').classList.remove('open')" class="btn-close" style="background:none; border:none; color:var(--text-muted); font-size:1.5rem; cursor:pointer; padding:0 4px;">&times;</button>
      </div>
      <p style="font-size:0.9rem; line-height:1.6; color:var(--text-secondary); margin-bottom:20px; background:var(--bg-card); padding:14px; border-radius:8px; border:1px solid var(--border-subtle);">
        ${escapeHtml(info.desc)}
      </p>
      <div style="display:flex; justify-content:flex-end;">
        <button onclick="document.getElementById('modal-role-info').classList.remove('open')" class="btn btn-primary" style="padding: 8px 18px; font-weight:600;">Verstanden</button>
      </div>
    </div>
  `;

  modal.classList.add("open");
}

// Hardware & Role Configuration Tab
function renderHardwareTab() {
  const container = document.getElementById("roles-config-container");
  if (!container || !state.config) return;

  const roles = state.config.roles || {};
  container.innerHTML = Object.keys(roles).map(roleId => {
    const r = roles[roleId];
    
    if (roleId === "vitest_runner") {
      return `
        <div class="role-cfg-card" data-role="${roleId}">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:6px;">
              <h4 style="font-family:var(--font-mono);color:var(--accent-cyan);margin:0;">${roleId}</h4>
              <button type="button" class="role-info-btn" data-role="${roleId}" title="Wofür ist diese Rolle da?">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                  <circle cx="12" cy="12" r="10"></circle>
                  <line x1="12" y1="16" x2="12" y2="12"></line>
                  <line x1="12" y1="8" x2="12.01" y2="8"></line>
                </svg>
              </button>
            </div>
            <span class="step-status status-done">COMMAND</span>
          </div>
          <div class="form-group">
            <label>Test Runner Command</label>
            <input type="text" class="form-input role-model-input" value="${escapeHtml(r.model_id || 'npx vitest run')}">
          </div>
        </div>
      `;
    }

    const isLocal = r.execution_type === "local";
    const route = r.provider_route || "native";

    return `
      <div class="role-cfg-card" data-role="${roleId}">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
          <div style="display:flex;align-items:center;gap:6px;">
            <h4 style="font-family:var(--font-mono);color:var(--accent-cyan);margin:0;">${roleId}</h4>
            <button type="button" class="role-info-btn" data-role="${roleId}" title="Wofür ist diese Rolle da?">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="16" x2="12" y2="12"></line>
                <line x1="12" y1="8" x2="12.01" y2="8"></line>
              </svg>
            </button>
          </div>
          <span class="step-status ${isLocal ? 'status-done' : 'status-active'}">
            ${isLocal ? 'LOCAL GPU' : 'CLOUD API'}
          </span>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
          <div class="form-group">
            <label>Execution Type</label>
            <select class="form-select role-exec-type" data-role="${roleId}">
              <option value="api" ${r.execution_type === 'api' ? 'selected' : ''}>Cloud API</option>
              <option value="local" ${r.execution_type === 'local' ? 'selected' : ''}>Local (llama.cpp)</option>
            </select>
          </div>

          <div class="form-group">
            <label>Provider Route</label>
            <select class="form-select role-provider-route" data-role="${roleId}">
              <option value="openrouter" ${route === 'openrouter' ? 'selected' : ''}>OpenRouter API</option>
              <option value="nebius" ${route === 'nebius' ? 'selected' : ''}>🇪🇺 Nebius AI Studio (EU/DSGVO)</option>
              <option value="scaleway" ${route === 'scaleway' ? 'selected' : ''}>🇪🇺 Scaleway AI (EU/DSGVO)</option>
              <option value="genesis_cloud" ${route === 'genesis_cloud' ? 'selected' : ''}>🇪🇺 Genesis Cloud GPU (EU/DSGVO)</option>
              <option value="runpod" ${route === 'runpod' ? 'selected' : ''}>RunPod Hosted API</option>
              <option value="native" ${route === 'native' ? 'selected' : ''}>Native Provider API</option>
              <option value="llama_server" ${route === 'llama_server' ? 'selected' : ''}>Local Llama Server</option>
            </select>
          </div>
        </div>

        <div class="form-group">
          <label>Select Model (Dropdown or Custom)</label>
          <select class="form-select role-model-select" data-role="${escapeHtml(roleId)}">
            ${MODEL_PRESETS.map(grp => `
              <optgroup label="${escapeHtml(grp.group)}">
                ${grp.models.map(m => `<option value="${escapeHtml(m)}" ${r.model_id === m ? 'selected' : ''}>${escapeHtml(m)}</option>`).join('')}
              </optgroup>
            `).join('')}
            <option value="custom" ${!MODEL_PRESETS.some(g => g.models.includes(r.model_id)) ? 'selected' : ''}>-- Custom Model ID --</option>
          </select>
        </div>

        <div class="form-group">
          <label>Model ID / GGUF Path</label>
          <input type="text" class="form-input role-model-input" value="${escapeHtml(r.model_id || '')}" placeholder="Model ID string or GGUF path">
        </div>

        <div style="display:flex;align-items:center;justify-content:space-between;margin-top:10px;padding-top:8px;border-top:1px solid var(--border-subtle);">
          <label style="cursor:pointer;display:flex;align-items:center;gap:6px;margin:0;font-size:0.8rem;color:var(--accent-purple, #a855f7);font-weight:600;">
            <input type="checkbox" class="role-ut-checkbox" data-role="${roleId}" ${r.ultra_thinking === true ? 'checked' : ''}>
            🧠 Ultra-Thinking Mode
          </label>
          <span style="font-size:0.75rem;color:var(--text-muted);">
            ${r.ultra_thinking === true ? 'Explicitly Enabled' : 'Auto (Global Mode)'}
          </span>
        </div>
      </div>
    `;
  }).join('');

  const vramSelect = document.getElementById("select-vram-optimization");
  if (vramSelect) {
    vramSelect.value = state.config.vram_swap_optimization || "disabled";
  }

  // Populate Ultra-Thinking settings
  const utModeSelect = document.getElementById("select-ultra-thinking-mode");
  const utMaxItersSelect = document.getElementById("select-ut-max-iters");
  const utTokenLimitInput = document.getElementById("input-ut-token-limit");
  const utCfg = state.config.ultra_thinking || {};

  if (utModeSelect) {
    if (typeof utCfg === "boolean") {
      utModeSelect.value = utCfg ? "part_a_and_judge" : "disabled";
    } else {
      utModeSelect.value = utCfg.mode || (utCfg.enabled ? "part_a_and_judge" : "disabled");
    }
  }
  if (utMaxItersSelect) {
    utMaxItersSelect.value = (utCfg.max_iterations || 3).toString();
  }
  if (utTokenLimitInput) {
    utTokenLimitInput.value = (utCfg.token_limit || 8000).toString();
  }

  document.querySelectorAll(".role-info-btn").forEach(btn => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const roleId = btn.getAttribute("data-role");
      openRoleInfoModal(roleId);
    });
  });

  document.querySelectorAll(".role-model-select").forEach(sel => {
    sel.addEventListener("change", () => {
      const card = sel.closest(".role-cfg-card");
      const input = card.querySelector(".role-model-input");
      if (sel.value !== "custom") {
        input.value = sel.value;
      }
    });
  });
}

// Save Updated Role Configurations
async function saveHardwareConfig() {
  if (!state.config) return;
  const newRoles = { ...state.config.roles };

  document.querySelectorAll(".role-cfg-card").forEach(card => {
    const roleId = card.getAttribute("data-role");
    if (!roleId) return;

    if (roleId === "vitest_runner") {
      const cmdInput = card.querySelector(".role-model-input");
      if (newRoles[roleId]) newRoles[roleId].model_id = cmdInput.value.trim();
      return;
    }

    const execType = card.querySelector(".role-exec-type").value;
    const route = card.querySelector(".role-provider-route").value;
    const modelInput = card.querySelector(".role-model-input").value.trim();
    const utCheck = card.querySelector(".role-ut-checkbox");
    const roleUT = utCheck ? (utCheck.checked ? true : undefined) : undefined;

    let providerName = "gemini";
    let apiKeyEnv = "GEMINI_API_KEY";

    if (route === "openrouter") {
      providerName = "openrouter";
      apiKeyEnv = "OPENROUTER_API_KEY";
    } else if (route === "nebius") {
      providerName = "nebius";
      apiKeyEnv = "NEBIUS_API_KEY";
    } else if (route === "scaleway") {
      providerName = "scaleway";
      apiKeyEnv = "SCALEWAY_API_KEY";
    } else if (route === "genesis_cloud") {
      providerName = "genesis_cloud";
      apiKeyEnv = "GENESIS_CLOUD_API_KEY";
    } else if (route === "runpod") {
      providerName = "runpod";
      apiKeyEnv = "RUNPOD_API_KEY";
    } else if (execType === "local") {
      providerName = "local";
      apiKeyEnv = "";
    } else if (modelInput.includes("claude")) {
      providerName = "anthropic";
      apiKeyEnv = "ANTHROPIC_API_KEY";
    } else if (modelInput.includes("gpt") || modelInput.includes("o3")) {
      providerName = "openai";
      apiKeyEnv = "OPENAI_API_KEY";
    }

    newRoles[roleId] = {
      execution_type: execType,
      provider_route: route,
      provider_name: providerName,
      model_id: modelInput,
      api_key_env: apiKeyEnv,
      gguf_path: execType === "local" ? (modelInput.includes("/") ? modelInput : `./models/${modelInput}`) : "",
      ...(roleUT !== undefined ? { ultra_thinking: roleUT } : {})
    };
  });

  state.config.roles = newRoles;
  state.config.vram_swap_optimization = document.getElementById("select-vram-optimization")?.value || "disabled";
  state.config.language = document.getElementById("select-global-lang")?.value || "en";

  const utMode = document.getElementById("select-ultra-thinking-mode")?.value || "disabled";
  const utMaxIters = parseInt(document.getElementById("select-ut-max-iters")?.value || "3", 10);
  const utTokenLimit = parseInt(document.getElementById("input-ut-token-limit")?.value || "8000", 10);

  state.config.ultra_thinking = {
    enabled: utMode !== "disabled",
    mode: utMode,
    max_iterations: utMaxIters,
    token_limit: utTokenLimit
  };

  try {
    const res = await postApi("/api/config", { config: state.config });
    if (res.ok) {
      alert("Configuration successfully saved to .harness_config.json!");
      await fetchConfig();
    }
  } catch (err) {
    alert("Failed to save config: " + err);
  }
}

// HuggingFace Model Downloader Handlers
let hfDownloadPollInterval = null;

async function handleHfModelDownload() {
  const urlInput = document.getElementById("input-hf-url");
  const url = urlInput ? urlInput.value.trim() : "";
  if (!url) {
    alert("Please enter a Hugging Face GGUF URL or repository path!");
    return;
  }

  const btn = document.getElementById("btn-download-hf-model");
  if (btn) btn.disabled = true;

  try {
    const res = await postApi("/api/models/download", { url });
    const data = await res.json();

    if (!res.ok) {
      alert("Download error: " + (data.error || "Failed to start download"));
      if (btn) btn.disabled = false;
      return;
    }

    const container = document.getElementById("hf-download-progress-container");
    if (container) container.style.display = "block";

    if (hfDownloadPollInterval) clearInterval(hfDownloadPollInterval);
    hfDownloadPollInterval = setInterval(pollHfDownloadStatus, 1000);
    pollHfDownloadStatus();

  } catch (err) {
    alert("Error starting download: " + err);
    if (btn) btn.disabled = false;
  }
}

async function pollHfDownloadStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/models/download_status`);
    if (!res.ok) return;
    const status = await res.json();

    const filenameEl = document.getElementById("hf-download-filename");
    const badgeEl = document.getElementById("hf-download-status-badge");
    const barFillEl = document.getElementById("hf-download-bar-fill");
    const statsEl = document.getElementById("hf-download-stats");
    const percentEl = document.getElementById("hf-download-percent");
    const btn = document.getElementById("btn-download-hf-model");

    if (filenameEl) filenameEl.textContent = status.filename || "Downloading GGUF file...";

    if (status.status === "downloading") {
      if (badgeEl) {
        badgeEl.className = "step-status status-active";
        badgeEl.textContent = "Downloading...";
      }
      if (barFillEl) barFillEl.style.width = `${status.percent || 0}%`;
      if (statsEl) statsEl.textContent = `${status.downloaded_mb || 0} MB / ${status.total_mb || 0} MB (${status.speed_mbs || 0} MB/s)`;
      if (percentEl) percentEl.textContent = `${status.percent || 0}%`;
    } else if (status.status === "completed") {
      if (hfDownloadPollInterval) {
        clearInterval(hfDownloadPollInterval);
        hfDownloadPollInterval = null;
      }
      if (badgeEl) {
        badgeEl.className = "step-status status-done";
        badgeEl.textContent = "COMPLETED";
      }
      if (barFillEl) barFillEl.style.width = "100%";
      if (percentEl) percentEl.textContent = "100%";
      if (statsEl) statsEl.textContent = `${status.downloaded_mb || 0} MB downloaded successfully.`;
      if (btn) btn.disabled = false;

      // Refresh available models and re-render Hardware tab dropdowns
      await fetchModels();
      renderHardwareTab();
      alert(`[OK] Model '${status.filename}' successfully downloaded and added to model dropdowns!`);
    } else if (status.status === "error") {
      if (hfDownloadPollInterval) {
        clearInterval(hfDownloadPollInterval);
        hfDownloadPollInterval = null;
      }
      if (badgeEl) {
        badgeEl.className = "step-status status-failed";
        badgeEl.textContent = "FAILED";
      }
      if (statsEl) statsEl.textContent = "Error: " + (status.error_msg || "Download failed");
      if (btn) btn.disabled = false;
    }
  } catch (err) {
    console.error("Error polling HF download status:", err);
  }
}

// LanceDB Memory Tab
async function renderMemoryTab() {
  const codeTableBody = document.querySelector("#table-code-state tbody");
  const lessonsTableBody = document.querySelector("#table-lessons tbody");

  try {
    const res = await fetch(`${API_BASE}/api/lancedb`);
    if (!res.ok) return;
    const data = await res.json();

    if (codeTableBody) {
      codeTableBody.innerHTML = (data.tables.code_state || []).map(row => `
        <tr>
          <td><code>${escapeHtml(row.file)}</code></td>
          <td>${escapeHtml(row.slice)}</td>
          <td>v${row.version}</td>
          <td><span style="color:var(--accent-emerald);font-weight:600;">${row.upsert}</span></td>
        </tr>
      `).join('');
    }

    if (lessonsTableBody) {
      lessonsTableBody.innerHTML = (data.tables.lessons_learned || []).map(row => `
        <tr>
          <td><strong>${escapeHtml(row.slice)}</strong></td>
          <td>${escapeHtml(row.lesson)}</td>
          <td><span style="color:var(--accent-cyan);">${escapeHtml(row.cwe)}</span></td>
        </tr>
      `).join('');
    }
  } catch (err) {
    console.error("Failed to render LanceDB tab:", err);
  }
}

let latestGrillData = null;

// Grill-Me Auditor
async function runGrillMe() {
  const topic = document.getElementById("grill-topic").value.trim();
  const desc = document.getElementById("grill-desc").value.trim();
  const box = document.getElementById("grill-questions-box");
  const genBtn = document.getElementById("btn-generate-slices-grill");
  const resBox = document.getElementById("grill-slices-result-box");

  if (genBtn) genBtn.style.display = "none";
  if (resBox) resBox.innerHTML = "";

  if (!topic && !desc) {
    box.innerHTML = `<p style="color:var(--accent-amber);padding:10px;background:rgba(245,158,11,0.1);border-radius:6px;">⚠️ Bitte gib links einen Projektnamen oder eine kurze Beschreibung deiner Anwendung ein.</p>`;
    return;
  }

  box.innerHTML = `<p style="color:var(--accent-cyan);">Generating Grill-Me questions with Gemini 3.6 Flash...</p>`;

  try {
    const res = await postApi("/api/grill_me", { topic, description: desc });
    const data = await res.json();
    latestGrillData = data;

    box.innerHTML = `
      <div style="font-weight:700;color:var(--accent-emerald);margin-bottom:8px;">
        Auditor: ${escapeHtml(data.auditor)}
      </div>
      ${data.dynamic_stop_eval ? `<div style="font-size:0.85rem;color:var(--accent-cyan);margin-bottom:12px;background:rgba(6,182,212,0.1);padding:6px 10px;border-radius:4px;">[ADAPTIVE EVALUATION] ${escapeHtml(data.dynamic_stop_eval)}</div>` : ''}
      <div style="display:flex;flex-direction:column;gap:10px;">
        ${data.questions.map(q => `<div style="background:var(--bg-surface);padding:10px;border-radius:6px;border-left:3px solid var(--accent-amber);">${escapeHtml(q)}</div>`).join('')}
      </div>
    `;

    if (genBtn) genBtn.style.display = "block";
  } catch (err) {
    box.innerHTML = `<p style="color:var(--accent-rose);">Failed to execute Grill-Me interrogation.</p>`;
  }
}

async function generateSlicesFromGrill() {
  const topic = document.getElementById("grill-topic").value.trim();
  const desc = document.getElementById("grill-desc").value.trim();
  const resBox = document.getElementById("grill-slices-result-box");
  const btn = document.getElementById("btn-generate-slices-grill");

  if (!resBox) return;
  resBox.innerHTML = `<p style="color:var(--accent-cyan);">Decomposing Grill-Me insights into VSA feature slices...</p>`;
  if (btn) btn.disabled = true;

  try {
    const questions = latestGrillData ? latestGrillData.questions : [];
    const res = await postApi("/api/grill_me/generate_slices", {
      topic,
      description: desc,
      questions: questions,
      auto_add: true
    });
    const data = await res.json();
    if (data.success && data.slices) {
      resBox.innerHTML = `
        <div style="background:rgba(16,185,129,0.1);border:1px solid var(--accent-emerald);padding:12px;border-radius:6px;">
          <div style="font-weight:700;color:var(--accent-emerald);margin-bottom:8px;">
            ✨ Auto-Generated & Added ${data.added_count} Slices to Active Tasks!
          </div>
          <ul style="margin:0;padding-left:18px;display:flex;flex-direction:column;gap:6px;">
            ${data.slices.map(s => `<li><code style="color:var(--accent-cyan);">${escapeHtml(s.name)}</code> - ${escapeHtml(s.description)}</li>`).join('')}
          </ul>
        </div>
      `;
      fetchSlices();
    } else {
      resBox.innerHTML = `<p style="color:var(--accent-rose);">Failed to generate slices.</p>`;
    }
  } catch (err) {
    resBox.innerHTML = `<p style="color:var(--accent-rose);">Error generating slices from Grill-Me.</p>`;
  } finally {
    if (btn) btn.disabled = false;
  }
}

// Sonar Threat Research & Live Contract Audit
async function runThreatResearch() {
  const modelSelect = document.getElementById("research-model-select");
  const topicText = document.getElementById("research-topic");
  const box = document.getElementById("research-output-box");
  const btn = document.getElementById("btn-run-research");

  if (!box) return;
  const modelId = modelSelect ? modelSelect.value : "perplexity/sonar-deep-research";
  const topic = topicText ? topicText.value.trim() : "";

  if (!topic) {
    alert("Please enter a research topic or technology focus.");
    return;
  }

  if (btn) btn.disabled = true;
  box.innerHTML = `
    <div style="padding:16px;text-align:center;">
      <div style="color:var(--accent-cyan);font-weight:700;font-size:1.1rem;margin-bottom:8px;">
        🔍 Executing Web Research via <code>${escapeHtml(modelId)}</code>...
      </div>
      <p style="color:var(--text-muted);font-size:0.9rem;">
        Scanning recent CVEs, zero-days, OWASP updates, and attack vectors across OpenRouter... Please wait 15–45 seconds.
      </p>
    </div>
  `;

  try {
    const res = await postApi("/api/research_threats", { model_id: modelId, topic });
    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.error || `Server returned ${res.status}`);
    }
    const data = await res.json();
    if (btn) btn.disabled = false;

    const sonarReport = data.sonar_report || "";
    const evalData = data.evaluation || {};
    const additions = evalData.proposed_additions || [];
    const question = evalData.question_to_user || "Do you want to adopt the proposed contract additions and index them into LanceDB?";

    window._lastResearchData = data;

    box.innerHTML = `
      <div style="margin-bottom:14px;display:flex;align-items:center;justify-content:space-between;">
        <span class="slice-status-badge badge-done">RESEARCH COMPLETED</span>
        <span style="font-size:0.85rem;color:var(--text-muted);">Model: <code>${escapeHtml(data.model_used)}</code></span>
      </div>

      <div style="background:var(--bg-surface);padding:14px;border-radius:8px;margin-bottom:14px;border:1px solid var(--border-color);">
        <h4 style="color:var(--accent-emerald);margin-top:0;margin-bottom:8px;">1. Perplexity Sonar Web Research Summary</h4>
        <div style="font-size:0.9rem;line-height:1.5;white-space:pre-wrap;color:var(--text-main);">${escapeHtml(evalData.research_summary || sonarReport.substring(0, 1000))}</div>
      </div>

      <div style="background:var(--bg-surface);padding:14px;border-radius:8px;margin-bottom:14px;border:1px solid var(--border-color);">
        <h4 style="color:var(--accent-cyan);margin-top:0;margin-bottom:8px;">2. LLM Contract Coverage Assessment</h4>
        <div style="font-size:0.9rem;line-height:1.5;white-space:pre-wrap;color:var(--text-main);">${escapeHtml(evalData.contract_coverage_analysis || "No coverage issues flagged.")}</div>
      </div>

      ${additions.length > 0 ? `
        <div style="background:rgba(245, 158, 11, 0.1);padding:14px;border-radius:8px;margin-bottom:14px;border:1px solid rgba(245, 158, 11, 0.3);">
          <h4 style="color:var(--accent-amber);margin-top:0;margin-bottom:8px;">3. Proposed Criteria Additions (${additions.length})</h4>
          <div style="display:flex;flex-direction:column;gap:10px;margin-bottom:14px;">
            ${additions.map(item => `
              <div style="background:var(--bg-card);padding:10px;border-radius:6px;border-left:3px solid var(--accent-amber);">
                <div style="font-weight:700;color:var(--accent-amber);">[${escapeHtml(item.id || 'F-VULN')}] ${escapeHtml(item.name || '')}</div>
                <div style="font-size:0.8rem;color:var(--text-muted);margin:4px 0;">
                  CWE: <code>${escapeHtml(item.cwe || 'N/A')}</code> | OWASP: <code>${escapeHtml(item.owasp || 'N/A')}</code> | Tier: <code>${escapeHtml(item.tier || 'Full')}</code> | Archetype: <code>${escapeHtml(item.archetype || 'General')}</code>
                </div>
                <div style="font-size:0.85rem;color:var(--text-main);">${escapeHtml(item.preventive_rule || item.description || '')}</div>
              </div>
            `).join('')}
          </div>
        </div>
      ` : ''}

      <div style="background:var(--bg-surface);padding:16px;border-radius:8px;border:1px solid var(--accent-emerald);text-align:center;">
        <p style="font-weight:600;color:var(--accent-emerald);margin-top:0;margin-bottom:12px;">
          ❓ ${escapeHtml(question)}
        </p>
        <button id="btn-apply-research-contract" class="btn btn-primary" style="background:var(--accent-emerald);border-color:var(--accent-emerald);color:#000;font-weight:700;padding:10px 20px;">
          ✅ Approve & Apply to review-contract.md + LanceDB
        </button>
        <div id="contract-apply-status" style="margin-top:8px;"></div>
      </div>
    `;

    document.getElementById("btn-apply-research-contract")?.addEventListener("click", applyResearchContractUpdate);

  } catch (err) {
    if (btn) btn.disabled = false;
    box.innerHTML = `
      <div style="color:var(--accent-rose);padding:14px;background:rgba(244,63,94,0.1);border-radius:6px;">
        ⚠️ Threat Research Error: ${escapeHtml(err.message)}
      </div>
    `;
  }
}

async function applyResearchContractUpdate() {
  const statusEl = document.getElementById("contract-apply-status");
  const btn = document.getElementById("btn-apply-research-contract");
  if (!window._lastResearchData) return;

  const evalData = window._lastResearchData.evaluation || {};
  const additions = evalData.proposed_additions || [];
  const markdownDiff = evalData.markdown_diff_proposal || "";

  if (btn) btn.disabled = true;
  if (statusEl) statusEl.innerHTML = `<span style="color:var(--accent-cyan);">Updating review-contract.md and indexing into LanceDB...</span>`;

  try {
    const res = await postApi("/api/apply_contract_update", {
      update_markdown: markdownDiff,
      proposed_additions: additions,
      store_in_lancedb: true
    });
    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    const data = await res.json();
    if (statusEl) {
      statusEl.innerHTML = `<div style="color:#10b981;font-weight:700;margin-top:8px;">✅ ${escapeHtml(data.message)}</div>`;
    }
  } catch (err) {
    if (btn) btn.disabled = false;
    if (statusEl) {
      statusEl.innerHTML = `<div style="color:var(--accent-rose);margin-top:8px;">Failed to apply update: ${escapeHtml(err.message)}</div>`;
    }
  }
}

// API Keys Tab Handler (Strict Confidentiality - Plaintext keys are never sent in GET responses)
async function renderApiKeysTab() {
  try {
    const res = await fetch(`${API_BASE}/api/keys`);
    if (!res.ok) return;
    const data = await res.json();
    const keys = data.keys || {};

    const providers = ["openrouter", "gemini", "anthropic", "openai", "mistral", "moonshot", "runpod", "genesis_cloud", "nebius", "scaleway"];
    providers.forEach(p => {
      const envKey = `${p.toUpperCase()}_API_KEY`;
      const info = keys[envKey];
      const input = document.getElementById(`key-${p}`);
      const badge = document.getElementById(`badge-${p}`);

      if (info && input) {
        if (info.masked) {
          input.value = info.masked;
        } else {
          input.value = "";
        }

        if (badge) {
          if (info.configured) {
            badge.className = "key-status-badge badge-valid";
            badge.textContent = "ENCRYPTED & VAULTED";
          } else {
            badge.className = "key-status-badge badge-missing";
            badge.textContent = "Not Configured";
          }
        }
      }
    });

    ["runpod", "nebius", "scaleway", "genesis_cloud"].forEach(p => {
      const urlInput = document.getElementById(`url-${p}`);
      const envKey = `${p.toUpperCase()}_BASE_URL`;
      if (urlInput && keys[envKey]) {
        urlInput.value = keys[envKey].masked ? keys[envKey].masked : "";
      }
    });

    // Attach Test Key listeners
    document.querySelectorAll(".btn-test-key").forEach(btn => {
      btn.onclick = async () => {
        const provider = btn.getAttribute("data-provider");
        const input = document.getElementById(`key-${provider}`);
        const keyVal = input ? input.value.trim() : "";

        btn.disabled = true;
        btn.textContent = "Testing...";

        try {
          const testRes = await postApi("/api/test_key", { provider, key: keyVal });
          const testData = await testRes.json();
          btn.disabled = false;
          btn.textContent = "Test Key";

          const badge = document.getElementById(`badge-${provider}`);
          if (testData.valid) {
            alert(testData.message);
            if (badge) {
              badge.className = "key-status-badge badge-valid";
              badge.textContent = "VALID";
            }
          } else {
            alert(testData.message);
            if (badge) {
              badge.className = "key-status-badge badge-invalid";
              badge.textContent = "FAILED";
            }
          }
        } catch (err) {
          btn.disabled = false;
          btn.textContent = "Test Key";
          alert("Key test error: " + err);
        }
      };
    });

    // Attach Delete Key listeners
    document.querySelectorAll(".btn-delete-key").forEach(btn => {
      btn.onclick = async () => {
        const provider = btn.getAttribute("data-provider");
        const envKey = `${provider.toUpperCase()}_API_KEY`;

        if (!confirm(`Möchtest du den API Key für ${provider.toUpperCase()} wirklich löschen?`)) {
          return;
        }

        btn.disabled = true;
        btn.textContent = "Löschen...";

        try {
          const res = await postApi("/api/keys/delete", { provider, key: envKey });
          const data = await res.json();
          btn.disabled = false;
          btn.textContent = "Löschen";

          if (res.ok && data.success) {
            const input = document.getElementById(`key-${provider}`);
            if (input) input.value = "";
            const urlInput = document.getElementById(`url-${provider}`);
            if (urlInput) urlInput.value = "";
            const badge = document.getElementById(`badge-${provider}`);
            if (badge) {
              badge.className = "key-status-badge badge-missing";
              badge.textContent = "Not Configured";
            }
            alert(data.message || `API Key für ${provider.toUpperCase()} wurde erfolgreich gelöscht.`);
          } else {
            alert("Fehler beim Löschen des API Keys: " + (data.error || "Unbekannter Fehler"));
          }
        } catch (err) {
          btn.disabled = false;
          btn.textContent = "Löschen";
          alert("Fehler beim Löschen des API Keys: " + err);
        }
      };
    });

  } catch (err) {
    console.error("Failed to render API keys tab:", err);
  }
}

// Save All API Keys to Encrypted Local Vault
async function saveApiKeys() {
  const payload = {};
  const providers = ["openrouter", "gemini", "anthropic", "openai", "mistral", "moonshot", "runpod", "genesis_cloud", "nebius", "scaleway"];

  providers.forEach(p => {
    const input = document.getElementById(`key-${p}`);
    const val = input ? input.value.trim() : "";
    if (!val) {
      payload[`${p.toUpperCase()}_API_KEY`] = "";
    } else if (!val.includes("...") && !val.startsWith("***")) {
      payload[`${p.toUpperCase()}_API_KEY`] = val;
    }
  });

  ["runpod", "nebius", "scaleway", "genesis_cloud"].forEach(p => {
    const urlInput = document.getElementById(`url-${p}`);
    const urlVal = urlInput ? urlInput.value.trim() : "";
    if (!urlVal) {
      payload[`${p.toUpperCase()}_BASE_URL`] = "";
    } else if (!urlVal.includes("...") && !urlVal.startsWith("***")) {
      payload[`${p.toUpperCase()}_BASE_URL`] = urlVal;
    }
  });

  if (Object.keys(payload).length === 0) {
    return alert("Keine neuen API-Keys oder Änderungen eingegeben.");
  }

  try {
    const res = await postApi("/api/keys", { keys: payload });
    if (res.ok) {
      alert("API Keys erfolgreich im lokalen Tresor aktualisiert (AES-256-CTR + HMAC).");
      await renderApiKeysTab();
    } else {
      const errData = await res.json();
      alert("Fehler beim Speichern der API Keys: " + (errData.error || "Unbekannter Fehler"));
    }
  } catch (err) {
    alert("Fehler beim Speichern der API Keys: " + err);
  }
}

// Utility Helpers
function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

// Render OKF Knowledge Graph Tab
async function renderOKFTab() {
  const metricsDiv = document.getElementById("okf-metrics");
  const nodesDiv = document.getElementById("okf-nodes-list");
  if (!metricsDiv || !nodesDiv) return;

  try {
    const res = await fetch(`${API_BASE}/api/okf`);
    if (!res.ok) return;
    const data = await res.json();

    metricsDiv.innerHTML = `
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px;">
        <div style="background:rgba(255,255,255,0.03);padding:8px;border-radius:4px;border:1px solid var(--border-color);">
          <small style="color:var(--text-secondary);">Total Nodes</small>
          <div style="font-size:1.2rem;font-weight:bold;color:var(--accent-cyan);">${data.total_nodes || 0}</div>
        </div>
        <div style="background:rgba(255,255,255,0.03);padding:8px;border-radius:4px;border:1px solid var(--border-color);">
          <small style="color:var(--text-secondary);">Graph Edges</small>
          <div style="font-size:1.2rem;font-weight:bold;color:var(--accent-purple);">${data.total_edges || 0}</div>
        </div>
      </div>
      <p style="margin:4px 0;"><strong>Standard:</strong> OKF v0.2</p>
      <p style="margin:4px 0;"><strong>Root:</strong> <code>/docs/okf/index.md</code></p>
    `;

    if (data.nodes && data.nodes.length > 0) {
      nodesDiv.innerHTML = data.nodes.map(n => `
        <div style="background:rgba(255,255,255,0.02);padding:8px;border-radius:4px;border:1px solid var(--border-color);font-size:0.82rem;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
            <strong style="color:var(--accent-cyan);">${escapeHtml(n.label)}</strong>
            <span style="background:var(--accent-purple);color:#fff;padding:1px 5px;border-radius:3px;font-size:0.68rem;">${escapeHtml(n.type)}</span>
          </div>
          <div style="color:var(--text-secondary);font-size:0.78rem;">${escapeHtml(n.path)}</div>
        </div>
      `).join("");
    } else {
      nodesDiv.innerHTML = "<p style='color:var(--text-secondary);'>No concept nodes found.</p>";
    }

    const iframe = document.getElementById("okf-frame");
    if (iframe) iframe.src = `${API_BASE}/api/okf/visualizer?t=${Date.now()}`;
  } catch (err) {
    console.error("OKF render error:", err);
  }
}

// Bind OKF Refresh Button
document.addEventListener("DOMContentLoaded", () => {
  const btnRefresh = document.getElementById("btn-refresh-okf");
  if (btnRefresh) {
    btnRefresh.addEventListener("click", () => {
      renderOKFTab();
    });
  }
});
