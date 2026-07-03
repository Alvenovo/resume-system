# -*- coding: utf-8 -*-
"""日文简历PDF生成器 v3.0"""

import os, re
from datetime import datetime
from typing import Dict, Any
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_FONT = "Helvetica"
for name, path in [
    ("SimSun", "C:\\Windows\\Fonts\\simsun.ttc"),
    ("SimHei", "C:\\Windows\\Fonts\\simhei.ttf"),
    ("MSMincho", "C:\\Windows\\Fonts\\msmincho.ttc"),
]:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path))
            _FONT = name
            break
        except: pass


def _f(v, d="該当なし"):
    return v if v else d


def generate_resume_pdf(data: Dict[str, Any], output_path: str):
    doc = SimpleDocTemplate(output_path, pagesize=A4,
        leftMargin=15*mm, rightMargin=15*mm, topMargin=12*mm, bottomMargin=12*mm)

    basic = data.get("basic_info", {})
    today = datetime.now().strftime("%Y年%m月%d日")

    s_title = ParagraphStyle("t", fontName=_FONT, fontSize=16, leading=22, alignment=TA_CENTER, spaceAfter=3*mm)
    s_sec = ParagraphStyle("s", fontName=_FONT, fontSize=11, leading=16, backColor=HexColor("#E8E8E8"), borderPadding=3, spaceBefore=3*mm, spaceAfter=1*mm)
    s_norm = ParagraphStyle("n", fontName=_FONT, fontSize=9, leading=14)
    s_small = ParagraphStyle("sm", fontName=_FONT, fontSize=8, leading=11)
    s_header = ParagraphStyle("h", fontName=_FONT, fontSize=9, leading=13, backColor=HexColor("#D0D0D0"))

    story = []

    # ===== 履歴書 =====
    story.append(Paragraph("履 歴 書", s_title))
    story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#999999")))
    story.append(Paragraph(f"作成日: {today}", s_small))
    story.append(Spacer(1, 2*mm))

    name2 = _f(basic.get("name"))
    birth2 = _f(_jp_date(basic.get("birth_date", "")))
    gender2 = _f(basic.get("gender"), "該当なし")
    phone2 = _f(basic.get("phone"))
    email2 = _f(basic.get("email"))
    addr2 = _f(basic.get("address"))
    school2 = _f(basic.get("school"))
    edu_lvl = _f(basic.get("education_level"))

    info_rows = [
        ["氏名", name2, "性別", gender2],
        ["生年月日", birth2, "電話番号", phone2],
        ["メール", email2, "現住所", addr2],
        ["学校", school2, "学歴", edu_lvl],
    ]
    story.append(_kv_table(info_rows, [30*mm, 50*mm, 30*mm, 65*mm]))
    story.append(Spacer(1, 3*mm))

    # 学歴
    story.append(Paragraph("■ 学歴", s_sec))
    edu = data.get("education", [])
    if edu:
        edu_data = [["期間", "学校名", "専攻", "学位"]]
        for e in edu:
            period = f"{_jp_date(e.get('start_date',''))} ～ {_jp_date(e.get('end_date','')) or '現在'}"
            edu_data.append([period, _f(e.get("school")), _f(e.get("major")), _f(e.get("degree"))])
        story.append(_data_table(edu_data, [32*mm, 55*mm, 48*mm, 40*mm], s_header))
    else:
        story.append(Paragraph("該当なし", s_small))

    # 職歴
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph("■ 職歴・活動", s_sec))
    work = data.get("work_experience", [])
    if work and not (len(work) == 1 and work[0].get("company") == "該当なし"):
        w_data = [["期間", "組織名", "役割", "内容"]]
        for w in work:
            period = f"{_jp_date(w.get('start_date',''))} ～ {_jp_date(w.get('end_date','')) or '現在'}"
            w_data.append([period, _f(w.get("company")), _f(w.get("position")), _truncate(_f(w.get("description")), 200)])
        story.append(_data_table(w_data, [30*mm, 42*mm, 35*mm, 68*mm], s_header))
    else:
        story.append(Paragraph("該当なし", s_small))

    # スキル
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph("■ スキル", s_sec))
    skills = data.get("skills", [])
    if skills and skills != ["該当なし"]:
        story.append(Paragraph("、".join(skills), s_norm))
    else:
        story.append(Paragraph("該当なし", s_small))

    # 資格
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph("■ 資格・免許", s_sec))
    certs = data.get("certificates", [])
    if certs and not (len(certs) == 1 and certs[0].get("name") == "該当なし"):
        c_names = [c["name"] if isinstance(c, dict) else str(c) for c in certs]
        story.append(Paragraph("、".join(c_names[:20]), s_norm))
    else:
        story.append(Paragraph("該当なし", s_small))

    # プロジェクト
    projects = data.get("projects", [])
    if projects and not (len(projects) == 1 and projects[0].get("name") == "該当なし"):
        story.append(Spacer(1, 2*mm))
        story.append(Paragraph("■ プロジェクト経験", s_sec))
        p_data = [["期間", "プロジェクト名", "役割", "概要"]]
        for p in projects:
            period = f"{_jp_date(p.get('start_date',''))} ～ {_jp_date(p.get('end_date','')) or '現在'}"
            p_data.append([period, _f(p.get("name")), _f(p.get("role")), _truncate(_f(p.get("description")), 200)])
        story.append(_data_table(p_data, [30*mm, 42*mm, 35*mm, 68*mm], s_header))

    # ===== 第2页 =====
    story.append(PageBreak())
    story.append(Paragraph("職 務 経 歴 書", s_title))
    story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#999999")))
    story.append(Paragraph(f"氏名: {name2}", s_norm))
    story.append(Paragraph(f"作成日: {today}", s_small))
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph("■ 職務要約", s_sec))
    story.append(Paragraph(_build_summary(data), s_norm))
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph("■ 活かせる経験・知識", s_sec))
    all_kw = set(skills) if skills != ["該当なし"] else set()
    for c in certs:
        n = c["name"] if isinstance(c, dict) else str(c)
        if n != "該当なし":
            all_kw.add(n)
    if all_kw:
        story.append(Paragraph("、".join(sorted(all_kw)[:20]), s_norm))
    else:
        story.append(Paragraph("該当なし", s_norm))

    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("■ 自己PR", s_sec))
    se = data.get("self_evaluation", "")
    if se:
        if isinstance(se, list):
            se = se[0] if se else ""
        story.append(Paragraph(_truncate(str(se), 500), s_norm))
    else:
        story.append(Paragraph("誠実に業務に取り組み、チームワークを大切にしています。", s_norm))

    doc.build(story)
    return output_path


def _kv_table(rows, widths):
    td = []
    for r in rows:
        tr = [Paragraph(str(c), ParagraphStyle("kv", fontName=_FONT, fontSize=9, leading=13)) for c in r]
        td.append(tr)
    t = Table(td, colWidths=widths)
    t.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.5, HexColor("#CCCCCC")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("LEFTPADDING", (0,0), (-1,-1), 4),
        ("BACKGROUND", (0,0), (0,-1), HexColor("#F5F5F5")),
        ("BACKGROUND", (2,0), (2,-1), HexColor("#F5F5F5")),
    ]))
    return t


def _data_table(data, widths, hstyle):
    td = []
    for i, row in enumerate(data):
        s = hstyle if i == 0 else ParagraphStyle("dn", fontName=_FONT, fontSize=8, leading=11)
        td.append([Paragraph(str(c), s) for c in row])
    t = Table(td, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.5, HexColor("#CCCCCC")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("LEFTPADDING", (0,0), (-1,-1), 4),
        ("BACKGROUND", (0,0), (-1,0), HexColor("#D0D0D0")),
    ]))
    return t


def _jp_date(d: str) -> str:
    if not d: return ""
    d = str(d).strip()
    if "年" in d: return d
    m = re.match(r'(\d{4})[.\-/](\d{1,2})', d)
    if m: return f"{m.group(1)}年{int(m.group(2)):02d}月"
    return d


def _truncate(text: str, maxlen: int) -> str:
    if len(text) <= maxlen: return text
    return text[:maxlen-3] + "..."


def _build_summary(data: Dict) -> str:
    parts = []
    edu = data.get("education", [])
    work = data.get("work_experience", [])
    proj = data.get("projects", [])
    skills = data.get("skills", [])
    if edu: parts.append(f"{edu[0].get('school','')}にて{edu[0].get('major','')}専攻。")
    if work and not (len(work)==1 and work[0].get("company")=="該当なし"):
        parts.append(f"{len(work)}件の組織活動経験あり。")
    if proj and not (len(proj)==1 and proj[0].get("name")=="該当なし"):
        parts.append(f"{len(proj)}件のプロジェクトに参加。")
    if skills and skills!=["該当なし"]: parts.append(f"得意分野: {', '.join(skills[:5])}。")
    return " ".join(parts) if parts else "該当なし"


def generate_resume_pdf_bytes(data: Dict) -> bytes:
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        tmp = f.name
    try:
        generate_resume_pdf(data, tmp)
        with open(tmp, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(tmp): os.remove(tmp)
