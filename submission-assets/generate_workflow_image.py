from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path(__file__).resolve().parent
OUT_PATH = OUT_DIR / "agent-workflow.png"

W, H = 1600, 1040
img = Image.new("RGB", (W, H), "#f6f4ef")
d = ImageDraw.Draw(img)

font_main = "C:/Windows/Fonts/simhei.ttf"
font_regular = "C:/Windows/Fonts/simsun.ttc"
title_font = ImageFont.truetype(font_main, 48)
h_font = ImageFont.truetype(font_main, 30)
body_font = ImageFont.truetype(font_regular, 22)
small_font = ImageFont.truetype(font_regular, 18)

ink = "#171717"
muted = "#66645e"
accent = "#146b5f"
line = "#d8d0c2"
surface = "#ffffff"


def multiline(x: int, y: int, text: str, font: ImageFont.FreeTypeFont, fill: str, line_gap: int = 8) -> None:
    for i, t in enumerate(text.split("\n")):
        d.text((x, y + i * (font.size + line_gap)), t, fill=fill, font=font)


d.text((70, 58), "企业报销/采购合规 Agent：长链推理与多 Agent 协作证明", fill=ink, font=title_font)
d.text((72, 126), "从申请上下文到政策检索、风险工具调用、审批路由、审计留痕和指标统计的完整闭环", fill=muted, font=body_font)

d.rounded_rectangle((70, 180, 1530, 365), radius=16, fill=surface, outline=line, width=2)
d.text((100, 208), "解决的核心痛点", fill=accent, font=h_font)
pains = [
    ("人工审核慢", "发票、预算、供应商、合同、金额阈值\n需要人工逐项核对"),
    ("口径不一致", "不同审核人对政策理解不同，\n结论难复盘"),
    ("指标难量化", "缺少自动通过率、违规拦截数、\n节省时间等可评估数据"),
]
x = 100
for idx, (head, body) in enumerate(pains, 1):
    d.text((x, 270), f"{idx:02d}  {head}", fill=ink, font=body_font)
    multiline(x, 305, body, small_font, muted, line_gap=4)
    x += 465

nodes = [
    ("Intake Agent", "采集申请上下文\n员工/部门/金额/票据/合同"),
    ("Policy Retriever", "检索政策条款\n票据/预算/供应商/阈值"),
    ("Risk Analyst", "调用合规工具\n重复发票/供应商/预算/合同"),
    ("Approval Router", "计算风险并路由\n自动通过或人工复核"),
    ("Audit Writer", "写入审计轨迹\n政策引用/发现/指标"),
]
start_x, y, w, h, gap = 70, 445, 260, 170, 35
for i, (head, body) in enumerate(nodes):
    x = start_x + i * (w + gap)
    d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=surface, outline=accent, width=3)
    d.text((x + 22, y + 24), head, fill=accent, font=h_font)
    multiline(x + 22, y + 80, body, small_font, muted, line_gap=8)
    if i < len(nodes) - 1:
        ax = x + w + 7
        ay = y + h // 2
        d.line((ax, ay, ax + gap - 14, ay), fill=accent, width=4)
        d.polygon([(ax + gap - 14, ay - 9), (ax + gap - 14, ay + 9), (ax + gap, ay)], fill=accent)

d.rounded_rectangle((70, 690, 1000, 910), radius=16, fill=surface, outline=line, width=2)
d.text((100, 720), "Risk Analyst 调用的合规工具", fill=accent, font=h_font)
checks = [
    ("重复发票", "invoice_id 是否已存在"),
    ("供应商风险", "approved / review / blocked"),
    ("预算校验", "部门余额是否足够"),
    ("合同要求", "采购 > 5,000 USD 需合同"),
    ("票据要求", "报销需可读票据"),
    ("金额阈值", "超标准进入复核"),
]
for i, (head, body) in enumerate(checks):
    col = i % 3
    row = i // 3
    cx = 100 + col * 285
    cy = 780 + row * 62
    d.ellipse((cx, cy + 3, cx + 16, cy + 19), fill=accent)
    d.text((cx + 28, cy), head, fill=ink, font=body_font)
    d.text((cx + 28, cy + 28), body, fill=muted, font=small_font)

d.rounded_rectangle((1030, 690, 1530, 910), radius=16, fill=surface, outline=line, width=2)
d.text((1060, 720), "可量化影响指标", fill=accent, font=h_font)
metrics = [
    ("自动通过率", "降低低风险单据人工处理"),
    ("人工复核率", "高风险单据保留人审"),
    ("违规项数量", "展示拦截风险"),
    ("平均处理耗时", "证明效率提升"),
    ("节省人工分钟数", "可换算 ROI"),
]
for i, (head, body) in enumerate(metrics):
    cy = 775 + i * 27
    d.text((1060, cy), f"• {head}", fill=ink, font=small_font)
    d.text((1215, cy), body, fill=muted, font=small_font)

d.text(
    (70, 970),
    "落地方式：当前 Demo 使用确定性规则引擎保证审核可解释、可测试、可复现；后续可接 ERP/OA/发票/采购系统，并在政策检索或解释生成层接入真实 LLM。",
    fill=muted,
    font=small_font,
)

img.save(OUT_PATH)
print(OUT_PATH)
