const state = {
  requests: [],
  selectedRequest: null,
  lastReview: null,
};

const requestList = document.querySelector("#requestList");
const selectedTitle = document.querySelector("#selectedTitle");
const reviewBtn = document.querySelector("#reviewBtn");
const decisionSummary = document.querySelector("#decisionSummary");
const traceList = document.querySelector("#traceList");
const metricsGrid = document.querySelector("#metricsGrid");
const requestForm = document.querySelector("#requestForm");
const approvalBox = document.querySelector("#approvalBox");
const approvalNote = document.querySelector("#approvalNote");
const syncState = document.querySelector("#syncState");

document.querySelector("#refreshBtn").addEventListener("click", loadAll);
reviewBtn.addEventListener("click", runReview);
requestForm.addEventListener("submit", createRequest);
document.querySelector("#approveBtn").addEventListener("click", () => submitApproval("approved"));
document.querySelector("#rejectBtn").addEventListener("click", () => submitApproval("rejected"));

loadAll();

async function loadAll() {
  setSyncState("同步中...");
  const [requests, metrics] = await Promise.all([
    fetchJson("/api/requests"),
    fetchJson("/api/metrics"),
  ]);
  state.requests = requests;
  renderRequests();
  renderMetrics(metrics);
  setSyncState("数据已同步");
}

async function createRequest(event) {
  event.preventDefault();
  const form = new FormData(requestForm);
  const payload = {
    request_type: form.get("request_type"),
    employee_id: "E-DEMO",
    department: form.get("department"),
    category: form.get("category"),
    amount: Number(form.get("amount")),
    currency: "USD",
    supplier_id: form.get("supplier_id"),
    invoice_id: form.get("invoice_id"),
    description: form.get("description"),
    has_receipt: form.has("has_receipt"),
    has_contract: form.has("has_contract"),
  };
  const created = await fetchJson("/api/requests", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  state.selectedRequest = created;
  requestForm.invoice_id.value = `INV-DEMO-${Math.floor(Math.random() * 9000 + 1000)}`;
  await loadAll();
  selectRequest(created.id);
}

async function runReview() {
  if (!state.selectedRequest) return;
  reviewBtn.disabled = true;
  reviewBtn.textContent = "审核中...";
  const result = await fetchJson(`/api/requests/${state.selectedRequest.id}/review`, {
    method: "POST",
  });
  state.lastReview = result;
  renderDecision(result);
  renderTrace(result.trace);
  renderMetrics(await fetchJson("/api/metrics"));
  reviewBtn.disabled = false;
  reviewBtn.textContent = "重新审核";
}

async function submitApproval(status) {
  if (!state.lastReview) return;
  await fetchJson(`/api/reviews/${state.lastReview.review_id}/approval`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      status,
      approver: "Finance Lead",
      note: approvalNote.value,
    }),
  });
  approvalBox.classList.add("hidden");
  decisionSummary.querySelector(".status-pill").textContent = status === "approved" ? "已通过" : "已拒绝";
  renderMetrics(await fetchJson("/api/metrics"));
}

function renderRequests() {
  requestList.innerHTML = "";
  if (!state.requests.length) {
    requestList.innerHTML = '<div class="decision-empty">暂无申请。</div>';
    return;
  }

  state.requests.forEach((request) => {
    const button = document.createElement("button");
    button.className = "request-item";
    if (state.selectedRequest && state.selectedRequest.id === request.id) {
      button.classList.add("active");
    }
    button.innerHTML = `
      <strong>#${request.id} ${escapeHtml(request.description)}</strong>
      <div class="request-meta">
        <span>${typeLabel(request.request_type)} · ${request.department} · ${request.category}</span>
        <span>${formatMoney(request.amount)}</span>
      </div>
    `;
    button.addEventListener("click", () => selectRequest(request.id));
    requestList.appendChild(button);
  });
}

function selectRequest(id) {
  state.selectedRequest = state.requests.find((request) => request.id === id) || state.selectedRequest;
  state.lastReview = null;
  selectedTitle.textContent = `#${state.selectedRequest.id} ${state.selectedRequest.description}`;
  reviewBtn.disabled = false;
  reviewBtn.textContent = "开始审核";
  decisionSummary.className = "decision-empty";
  decisionSummary.textContent = "申请已选择，点击“开始审核”生成审核结论。";
  traceList.className = "trace-list empty-list";
  traceList.textContent = "暂无处理记录。";
  approvalBox.classList.add("hidden");
  renderRequests();
}

function renderDecision(result) {
  const decision = result.decision;
  const findings = decision.findings.length
    ? decision.findings.map((finding) => `<li><strong>${escapeHtml(finding.title)}</strong><p>${escapeHtml(finding.message)}</p></li>`).join("")
    : "<li><strong>未发现异常</strong><p>材料和规则检查均未发现需要人工复核的风险。</p></li>";
  const policies = decision.policy_citations
    .map((policy) => `<li><strong>${policy.code} ${escapeHtml(policy.title)}</strong><p>${escapeHtml(policy.text)}</p></li>`)
    .join("");

  decisionSummary.className = "decision-card";
  decisionSummary.innerHTML = `
    <div class="status-line">
      <span class="status-pill status-${decision.status}">${labelStatus(decision.status)}</span>
      <strong>风险分 ${decision.risk_score}/100</strong>
    </div>
    <div class="risk-meter" style="--risk: ${decision.risk_score}%"><span></span></div>
    <p>${escapeHtml(decision.rationale)}</p>
    <div class="decision-grid">
      <div>
        <h3>需关注事项</h3>
        <ul class="finding-list">${findings}</ul>
      </div>
      <div>
        <h3>政策依据</h3>
        <ul class="policy-list">${policies}</ul>
      </div>
    </div>
  `;

  if (decision.status === "manual_review") {
    approvalBox.classList.remove("hidden");
  } else {
    approvalBox.classList.add("hidden");
  }
}

function renderTrace(trace) {
  traceList.className = "trace-list";
  traceList.innerHTML = trace
    .map(
      (event, index) => `
      <div class="trace-event">
        <div>
          <small>${String(index + 1).padStart(2, "0")}</small>
          <strong>${traceLabel(event.agent)}</strong>
        </div>
        <div>
          <strong>${escapeHtml(actionLabel(event.action))}</strong>
          <p>${escapeHtml(outputLabel(event.agent, event.output))}</p>
        </div>
      </div>
    `
    )
    .join("");
}

function renderMetrics(metrics) {
  const items = [
    ["审核数", metrics.total_reviews],
    ["自动通过", `${metrics.auto_approval_rate}%`],
    ["人工复核", `${metrics.manual_review_rate}%`],
    ["拒绝", `${metrics.rejection_rate}%`],
    ["风险项", metrics.compliance_violations],
    ["平均耗时", `${metrics.avg_processing_ms}ms`],
    ["节省时间", `${metrics.estimated_minutes_saved}min`],
    ["政策引用", metrics.avg_policy_citations],
  ];
  metricsGrid.innerHTML = items
    .map(([label, value]) => `<div class="metric"><strong>${value}</strong><span>${label}</span></div>`)
    .join("");
}

async function fetchJson(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

function formatMoney(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);
}

function labelStatus(status) {
  return {
    auto_approved: "自动通过",
    manual_review: "待复核",
    rejected: "已拒绝",
  }[status] || status;
}

function typeLabel(type) {
  return {
    expense: "报销",
    procurement: "采购",
  }[type] || type;
}

function traceLabel(agent) {
  return {
    "Intake Agent": "受理",
    "Policy Retriever Agent": "政策匹配",
    "Risk Analyst Agent": "风险检查",
    "Approval Router Agent": "审批路由",
    "Audit Writer Agent": "归档",
  }[agent] || agent;
}

function actionLabel(action) {
  return {
    "Normalize request context": "读取申请材料",
    "Select relevant policy clauses": "匹配适用政策",
    "Run compliance tools": "执行规则检查",
    "Choose workflow route": "确定处理方式",
    "Write auditable explanation": "保存处理记录",
  }[action] || action;
}

function outputLabel(agent, output) {
  if (agent === "Intake Agent") return "已读取申请类型、部门、金额、供应商、票据和合同状态。";
  if (agent === "Policy Retriever Agent") return output.replace("Retrieved", "已匹配政策");
  if (agent === "Risk Analyst Agent") return output.replace("Found", "发现").replace("finding(s)", "项需关注内容").replace("risk score", "风险分");
  if (agent === "Approval Router Agent") return output.includes("Auto-approved") ? "风险低，系统建议自动通过。" : "存在需复核事项，已转入人工处理。";
  if (agent === "Audit Writer Agent") return "已保存审核结论、政策依据和处理记录。";
  return output;
}

function setSyncState(text) {
  syncState.textContent = text;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
