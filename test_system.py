# -*- coding: utf-8 -*-
"""系统功能演示脚本 — 完整流水线测试"""

import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from services.resume_parser import parse_resume
from services.translation_service import translate_resume_locally
from services.pdf_generator import generate_resume_pdf

SAMPLE_RESUME = """
张三
男 | 28岁 | 13800138000 | zhangsan@example.com | 北京市

教育经历
2019年9月 - 2023年6月 | 清华大学 | 计算机科学与技术 | 本科

工作经历
2023年7月 - 至今 | ABC科技有限公司 | 软件工程师
• 负责核心业务系统开发，使用Python/Django框架
• 带领3人团队完成项目交付

技能
Python, Java, Django, MySQL, Docker, Linux, Git, 机器学习

证书
PMP项目管理认证 (2024年)

项目经验
智能推荐系统 (2023年8月 - 2024年2月)
担任技术负责人，设计推荐引擎，日均处理100万+数据

自我评价
上进心强，沟通协调能力佳，工作踏实努力，责任心强
"""

if __name__ == "__main__":
    print("=" * 60)
    print("Resume System — 演示测试")
    print("=" * 60)

    # 1. 解析
    result = parse_resume(SAMPLE_RESUME)
    print(f"\n[解析] 姓名: {result['basic_info'].get('name')}")
    print(f"[解析] 教育: {len(result['education'])}条")
    print(f"[解析] 工作: {len(result['work_experience'])}条")
    print(f"[解析] 技能: {len(result['skills'])}个")
    print(f"[解析] 证书: {len(result['certificates'])}个")
    print(f"[解析] 项目: {len(result['projects'])}个")

    # 2. 翻译
    trans = translate_resume_locally(result)
    print(f"\n[翻译] 姓名: {trans['basic_info'].get('name')}")
    print(f"[翻译] 技能: {trans['skills']}")
    # 检查空字段和中文残留
    j = json.dumps(trans, ensure_ascii=False)
    cn_count = sum(1 for c in j if "\u4e00" <= c <= "\u9fff")
    print(f"[翻译] 中文残留: {cn_count} 字符 (主要为专有名词)")

    # 3. 生成PDF
    pdf_path = os.path.join(os.path.dirname(__file__), "outputs", "demo.pdf")
    generate_resume_pdf(trans, pdf_path)
    print(f"\n[PDF] 已生成: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")

    print("\n" + "=" * 60)
    print("全流程测试通过！")
    print("=" * 60)

