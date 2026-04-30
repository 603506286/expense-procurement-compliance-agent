# 企业报销/采购合规 Agent

这是一个可本地运行的全栈 MVP，用于展示企业报销和采购合规审核的 Agent 项目案例。它强调三个评审关心点：真实业务痛点、长链/多 Agent 逻辑流、可量化指标。

## 解决的核心痛点

- 人工审核慢：财务和采购需要反复检查发票、预算、供应商、合同和金额阈值。
- 规则口径不一致：不同审核人对政策理解不同，审批结论难复盘。
- 审计证据不足：传统流程常只有最终结论，没有完整的政策引用、工具检查和审批轨迹。
- 指标难呈现：很难直观看到自动通过率、人工复核率、违规拦截数和节省时间。

## 核心逻辑流

系统包含一个 Coordinator 和五个 specialist agent：

1. Intake Agent：标准化申请上下文。
2. Policy Retriever Agent：根据类型、部门、类别检索相关政策。
3. Risk Analyst Agent：调用规则工具检查重复发票、供应商风险、预算、合同、票据、金额阈值。
4. Approval Router Agent：根据风险分决定自动通过或人工复核。
5. Audit Writer Agent：写入审计轨迹、政策引用和指标数据。

默认实现使用确定性规则引擎，不依赖真实大模型，所以适合评审现场稳定演示。后续可以在 Policy Retriever 或 Audit Writer 层接入 OpenAI API，但合规判断仍建议保留规则引擎作为权威来源。

## 指标

仪表盘会展示：

- 审核总数
- 自动通过率
- 人工复核率
- 拒绝率
- 违规项数量
- 平均处理耗时
- 估算节省人工分钟数
- 平均政策引用数

## 运行

推荐使用 Codex 工作区 Python：

```powershell
& 'C:\Users\ht\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pip install -r requirements.txt
& 'C:\Users\ht\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

打开：

```text
http://127.0.0.1:8000
```

## 测试

```powershell
& 'C:\Users\ht\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

## 目录

```text
app/
  api/routes.py          API 路由
  core/agents.py         多 Agent 编排
  core/policy_engine.py  合规规则引擎
  core/metrics.py        指标计算
  db/database.py         SQLite schema、种子数据和持久化
  static/                单页 Web UI
tests/                   后端行为测试
docs/superpowers/        设计说明和实施计划
```
