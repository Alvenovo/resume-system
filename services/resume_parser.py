# -*- coding: utf-8 -*-
"""简历解析器 v2.0 - 增强版，支持学生简历/工作简历多种格式"""

import re
from typing import Dict, Any, List


def parse_resume(text: str) -> Dict[str, Any]:
    """
    从简历文本中提取结构化信息。
    支持常见中文简历格式：表格式 / 分隔线式 / 列表式
    """
    result = {
        "basic_info": {},
        "education": [],
        "work_experience": [],
        "skills": [],
        "certificates": [],
        "projects": [],
        "self_evaluation": [],
    }

    full = text
    lines = [l.strip() for l in full.split("\n") if l.strip()]

    # ===== 1. 基本信息 =====
    _extract_basic_info(full, result["basic_info"])

    # ===== 2. 教育经历 =====
    _extract_education(full, result["education"])

    # ===== 3. 项目经验 =====
    _extract_projects(full, result["projects"])

    # ===== 4. 工作经历 / 校园经历 =====
    _extract_work(full, result["work_experience"])

    # ===== 5. 技能 & 证书 =====
    _extract_skills_certs(full, result["skills"], result["certificates"])

    # ===== 6. 自我评价 =====
    _extract_self_eval(full, result["self_evaluation"])

    return result


def _extract_basic_info(full: str, info: dict):
    """提取基本信息：姓名、出生年月、电话、邮箱、学历、籍贯等"""
    # 姓名（通常在开头）
    first_line = full.strip().split("\n")[0].strip()
    if first_line.endswith("个人简历") or first_line.endswith("簡歷") or first_line.endswith("履歴"):
        # 第二行可能是名字
        for line in full.split("\n")[1:5]:
            line = line.strip()
            if not line or len(line) > 30:
                continue
            # 排除英文标题
            if re.match(r'^[A-Z][a-z]+\s+[a-z]+', line):
                continue
            if 2 <= len(line) <= 6 and re.match(r'^[\u4e00-\u9fff]+$', line):
                info["name"] = line
                break

    # 从"姓 名 ：xxx"格式提取
    m = re.search(r'姓\s*名\s*[：:]\s*([^\s，,。]{2,4})', full)
    if m:
        info["name"] = m.group(1).strip()

    # 出生年月
    m = re.search(r'出生年月\s*[：:]\s*([\d.]+)', full)
    if m:
        info["birth_date"] = m.group(1).strip().replace(".", "-")

    # 年龄
    m = re.search(r'年龄\s*[：:]\s*(\d+)', full)
    if m:
        info["age"] = m.group(1)

    # 性别
    m = re.search(r'性别\s*[：:]\s*(男|女)', full)
    if m:
        info["gender"] = m.group(1)

    # 手机号
    m = re.search(r'(?:电话|手機|手机|電\s*話|TEL|Tel)\s*[：:]\s*([+\d\-\s]{8,18})', full)
    if not m:
        # 11位手机号
        m = re.search(r'(1[3-9]\d)\s*[\s\-]?\s*(\d{4})\s*[\s\-]?\s*(\d{4})', full)
    if m:
        phone = re.sub(r'\s+', '', m.group(0))
        info["phone"] = phone

    # 邮箱
    m = re.search(r'(?:邮箱|郵箱|メール|E-?mail|Email)\s*[：:]\s*([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})', full)
    if not m:
        m = re.search(r'([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})', full)
    if m:
        info["email"] = m.group(1).strip()

    # 学历
    m = re.search(r'(?:学历|學\s*歷|学\s*历)\s*[：:]\s*(.{2,10})', full)
    if m:
        info["education_level"] = m.group(1).strip()

    # 学校
    m = re.search(r'(?:就读院校|毕业院校|院校|学校)\s*[：:]\s*(.{2,30})', full)
    if m:
        info["school"] = m.group(1).strip()

    # 籍贯
    m = re.search(r'(?:籍贯|籍\s*貫)\s*[：:]\s*(.{2,20})', full)
    if m:
        info["address"] = m.group(1).strip()

    # 身高
    m = re.search(r'身\s*高\s*[：:]\s*(\d+)\s*cm', full)
    if m:
        info["height"] = m.group(1) + "cm"

    # 民族
    m = re.search(r'民\s*族\s*[：:]\s*(\S+)', full)
    if m:
        info["nation"] = m.group(1).strip()

    # 政治面貌
    m = re.search(r'政治面貌\s*[：:]\s*(.{2,10})', full)
    if m:
        info["political_status"] = m.group(1).strip()


def _extract_education(full: str, edu_list: list):
    """提取教育经历"""
    # 找到教育章节
    section = _get_section(full, ["教育背景", "教育经历", "教育", "学歴", "学历"])
    if not section:
        # 回退：全文中找学校+时间段
        patterns = [
            r'(\d{4}\.\d{1,2})[\s\-~～]+(\d{4}\.\d{1,2}|至今|現在)[\s]+(.{2,30}?)\s+(.{2,40}?)(?:（(.{2,10})）)?',
            r'(\d{4}\.\d{1,2})[\s\-~～]+(\d{4}\.\d{1,2}|至今|現在)[\s]*[|｜]?\s*(.{2,30}?)[|｜]?\s*(.{2,40}?)',
        ]
        for pat in patterns:
            for m in re.findall(pat, section if section else full):
                edu_list.append({
                    "start_date": _normalize_date(m[0]),
                    "end_date": _normalize_date(m[1]) if m[1] not in ("至今", "現在") else "",
                    "school": m[2].strip(),
                    "major": m[3].strip() if len(m) > 3 else "",
                    "degree": m[4].strip() if len(m) > 4 else "",
                })
            if edu_list:
                return

    if not section:
        return

    # 解析教育section中的每一行
    for line in section.split("\n"):
        line = line.strip()
        if not line or len(line) < 10:
            continue
        # 匹配: 2023.09-2027.06 学校 专业（学历）
        m = re.match(r'(\d{4}\.\d{1,2})[\s\-~～]+(\d{4}\.\d{1,2}|至今|現在)[\s]+(.{2,40}?)\s+(.{2,40})', line)
        if m:
            school = m.group(3).strip()
            major = m.group(4).strip()
            degree = ""
            dm = re.search(r'[（(](.{2,6})[）)]', major)
            if dm:
                degree = dm.group(1)
                major = major[:dm.start()].strip()
            edu_list.append({
                "start_date": _normalize_date(m.group(1)),
                "end_date": _normalize_date(m.group(2)) if m.group(2) not in ("至今", "現在") else "",
                "school": school,
                "major": major,
                "degree": degree or "本科",
            })


def _extract_projects(full: str, proj_list: list):
    """提取项目经验"""
    section = _get_section(full, ["项目经验", "项目经历", "項目経験", "Projects", "主要项目"])
    if not section:
        return

    # 按项目块分割
    # 项目格式: 日期 项目名 角色\n描述
    blocks = re.split(r'\n(?=\d{4}[.\-]\d{1,2})', section)
    for block in blocks:
        block = block.strip()
        if len(block) < 10:
            continue
        lines = block.split("\n")
        title_line = lines[0].strip() if lines else ""

        # 解析标题行: 日期~日期 项目名 角色
        m = re.match(r'(\d{4}[.\-]\d{1,2})\s*[~～\-]\s*(\d{4}[.\-]\d{1,2}|至今|現在)\s+(.{2,30}?)\s+(.{2,15})', title_line)
        if not m:
            continue

        desc = ""
        if len(lines) > 1:
            desc = " ".join(l.strip() for l in lines[1:] if l.strip())

        proj_list.append({
            "name": m.group(3).strip(),
            "role": m.group(4).strip(),
            "start_date": _normalize_date(m.group(1)),
            "end_date": _normalize_date(m.group(2)) if m.group(2) not in ("至今", "現在") else "",
            "description": desc[:300] if desc else title_line,
        })


def _extract_work(full: str, work_list: list):
    """提取工作/实习/校园经历"""
    section = _get_section(full, ["工作经历", "工作经验", "实习经历", "校园经历", "校園經歷",
                                    "職歴", "Work Experience", "经历", "經歷"])
    if not section:
        return

    # 分离校园经历
    campus_section = _get_section(full, ["校园经历", "校園經歷"])
    work_section = _get_section(full, ["工作经历", "工作经验", "实习经历", "職歴"])

    for sec in [work_section, campus_section]:
        if not sec:
            continue
        blocks = re.split(r'\n(?=\d{4}[.\-]\d{1,2})', sec)
        for block in blocks:
            block = block.strip()
            if len(block) < 10:
                continue
            lines = block.split("\n")
            title_line = lines[0].strip()

            m = re.match(r'(\d{4}[.\-]\d{1,2})\s*[~～\-]\s*(\d{4}[.\-]\d{1,2}|至今|現在)\s+(.{2,30}?)\s+(.{2,15})', title_line)
            if not m:
                continue

            desc = ""
            if len(lines) > 1:
                desc = " ".join(l.strip() for l in lines[1:] if l.strip())

            work_list.append({
                "company": m.group(3).strip(),
                "position": m.group(4).strip(),
                "start_date": _normalize_date(m.group(1)),
                "end_date": _normalize_date(m.group(2)) if m.group(2) not in ("至今", "現在") else "",
                "description": desc[:300] if desc else title_line,
            })


def _extract_skills_certs(full: str, skills: list, certs: list):
    """提取技能和证书"""
    section = _get_section(full, ["技能证书", "技能", "证书", "資格", "Skills", "Certificates"])
    if not section:
        section = full

    # 技能关键词库
    skill_kw = [
        "Python", "Java", "JavaScript", "TypeScript", "Go", "Rust", "C++", "C#",
        "PHP", "Ruby", "Swift", "Kotlin", "SQL", "HTML", "CSS",
        "React", "Vue.js", "Vue", "Angular", "Node.js", "Django", "Flask", "Spring",
        "MySQL", "PostgreSQL", "MongoDB", "Redis",
        "Docker", "Kubernetes", "AWS", "Linux", "Git",
        "机器学习", "深度学习", "AIGC", "TensorFlow", "PyTorch", "OpenAI",
        "前端开发", "后端开发", "小程序",
        "Word", "Excel", "PPT", "Pr", "剪映",
    ]
    found = set()
    for kw in skill_kw:
        if kw.lower() in section.lower():
            found.add(kw)
    skills[:] = sorted(found)

    # 证书 - 精确匹配并去重
    seen = set()
    cert_patterns = [
        r'(普通话[^\n，。,；]{0,10}证书)',
        r'(日语[^\n，。,；]{0,15}证书)',
        r'(英语[^\n，。,；]{0,10}(?:证书)?)',
        r'(N\d[^\n，。,；]{0,5})',
        r'(蓝桥杯[^\n，。,；]{0,15})',
        r'(数学建模[^\n，。,；]{0,10})',
        r'(大学生[^\n，。,；]{0,20}(?:竞赛|奖))',
        r'(AWS[^\n，。,；]{0,20})',
        r'(PMP[^\n，。,；]{0,20})',
    ]
    for pat in cert_patterns:
        for m in re.findall(pat, section):
            name = m.strip().rstrip(",，。.")
            if name and len(name) > 2 and name not in seen:
                seen.add(name)
                certs.append({"name": name, "date": ""})
def _extract_self_eval(full: str, result: list):
    """提取自我评价"""
    section = _get_section(full, ["自我评价", "自我介紹", "自己PR", "Self Evaluation"])
    if section:
        # 清理序号
        section = re.sub(r'^\d+[.、．]\s*', '', section, flags=re.MULTILINE)
        result.append(section.strip()[:500])


def _get_section(full: str, keywords: List[str]) -> str:
    """找到简历中某个章节的文本"""
    stop_words = [
        "基本信息", "教育背景", "教育经历", "工作经历", "项目经验", "项目经历",
        "技能证书", "技能", "证书", "校园经历", "自我评价", "自我介紹",
        "Basic Information", "Education", "Work Experience", "Projects",
        "Skills", "Certificates", "Self Evaluation",
    ]

    lines = full.split("\n")
    start = -1
    for i, line in enumerate(lines):
        for kw in keywords:
            if kw in line and len(line.strip()) < 20:
                start = i
                break
        if start >= 0:
            break

    if start < 0:
        return ""

    end = len(lines)
    for i in range(start + 1, len(lines)):
        line = lines[i].strip()
        if len(line) < 20 and any(kw in line for kw in stop_words if kw not in keywords):
            end = i
            break

    return "\n".join(lines[start + 1:end]).strip()


def _normalize_date(d: str) -> str:
    """标准化日期: 2023.09 -> 2023年09月"""
    d = d.strip()
    # 2023.09
    m = re.match(r'(\d{4})\.(\d{1,2})', d)
    if m:
        return f"{m.group(1)}年{int(m.group(2)):02d}月"
    # 2023-09
    m = re.match(r'(\d{4})-(\d{1,2})', d)
    if m:
        return f"{m.group(1)}年{int(m.group(2)):02d}月"
    # 已有年月
    if "年" in d:
        return d
    return d


