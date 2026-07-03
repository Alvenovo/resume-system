# 📄 Resume System — 中文简历自动解析与日文简历生成系统

基于 **Dify** LLM 工作流平台，实现中文简历（PDF/Word/图片）→ 自动解析 → 结构化提取 → 日文翻译 → 日本标准简历 PDF 生成的完整流水线。

---

## ✨ 功能特性

- 📤 **多格式支持**：PDF / DOCX / JPG / PNG，支持 OCR 扫描件识别
- 🔍 **智能解析**：基于规则引擎的结构化信息提取，覆盖80%+常见简历格式
- 🌐 **日文翻译**：商务日语（敬体）+ 职位本地化 + 日期格式转换（YYYY年MM月）
- 📄 **PDF生成**：符合日本企业标准的履歴書 + 職務経歴書（A4格式）
- 🔄 **Dify 集成**：完整可导入的 Dify Workflow JSON
- 🖥️ **Web 界面**：拖拽上传、分步操作、结果预览、一键下载
- 📡 **REST API**：8个标准 API 接口，可被外部系统调用

---

## 🏗️ 项目结构

```
resume-system/
├── backend/
│   ├── main.py              # FastAPI 主程序
│   └── config.py            # 配置文件
├── frontend/
│   └── index.html           # Web 前端界面
├── dify_workflow/
│   └── resume_workflow.json # Dify 工作流（可导入）
├── prompts/
│   ├── extraction_prompt.md # 信息抽取 Prompt
│   └── translation_prompt.md# 日文翻译 Prompt
├── services/
│   ├── resume_parser.py     # 简历解析引擎
│   ├── pdf_parser.py        # PDF/DOCX/OCR 文本提取
│   ├── translation_service.py # 翻译服务
│   └── pdf_generator.py     # 日文简历 PDF 生成
├── utils/
├── uploads/                 # 上传目录
├── outputs/                 # PDF 输出目录
├── requirements.txt
└── README.md
```

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- （可选）Tesseract OCR — 用于扫描件识别
- （可选）Dify 平台账号 — 用于 LLM 增强

### 安装

```bash
git clone <your-repo-url>
cd resume-system
pip install -r requirements.txt
```

### 配置（可选）

编辑 `backend/config.py`，填入 Dify API Key：

```python
DIFY_BASE_URL = "https://api.dify.ai/v1"
DIFY_API_KEY = "app-xxxxxxxxxxxx"
```

> 不配置 Dify 时，系统使用本地规则引擎和翻译映射表运行。

### 启动

```bash
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 5000
```

浏览器打开 **http://127.0.0.1:5000** 即可使用。

---

## 📡 API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/upload_resume` | 上传简历文件 |
| `POST` | `/api/parse_resume` | 解析为结构化 JSON |
| `POST` | `/api/translate_resume` | 翻译为日文 JSON |
| `POST` | `/api/generate_pdf` | 生成日文简历 PDF |
| `POST` | `/api/process_all` | 一键全流程处理 |
| `GET` | `/api/download/{file_id}` | 下载生成的 PDF |
| `GET` | `/api/status/{file_id}` | 查询处理状态 |
| `GET` | `/health` | 健康检查 |

### 快速测试

```bash
# 一键全流程
curl -X POST http://127.0.0.1:5000/api/process_all -F "file=@your_resume.pdf"

# 分步操作
curl -X POST http://127.0.0.1:5000/api/upload_resume -F "file=@your_resume.pdf"
curl -X POST http://127.0.0.1:5000/api/parse_resume -F "file_id=<返回的ID>"
curl -X POST http://127.0.0.1:5000/api/translate_resume -F "file_id=<返回的ID>"
curl -X POST http://127.0.0.1:5000/api/generate_pdf -F "file_id=<返回的ID>"
curl -O http://127.0.0.1:5000/api/download/<file_id>
```

---

## 🔧 Dify 工作流导入

1. 打开 Dify 控制台 → 创建应用 → 导入
2. 选择 `dify_workflow/resume_workflow.json`
3. 配置 LLM 节点模型（推荐 GPT-4o / Claude）
4. 发布，获取 API Key 填入 `backend/config.py`

### 工作流节点

```
开始(文件上传) → 文档文本提取 → LLM信息抽取 → LLM日文翻译 → 输出结果
```

---

## 📋 输出 JSON 结构

```json
{
  "basic_info": {
    "name": "氏名", "gender": "性別", "phone": "電話番号",
    "email": "メール", "address": "住所", "birth_date": "生年月日"
  },
  "education": [
    {"school": "学校", "major": "専攻", "degree": "学位",
     "start_date": "YYYY年MM月", "end_date": "YYYY年MM月"}
  ],
  "work_experience": [
    {"company": "会社", "position": "職位",
     "start_date": "YYYY年MM月", "end_date": "YYYY年MM月",
     "description": "業務内容"}
  ],
  "skills": ["スキル"],
  "certificates": [{"name": "資格名", "date": "取得日"}],
  "projects": [
    {"name": "プロジェクト", "role": "役割",
     "start_date": "YYYY年MM月", "end_date": "YYYY年MM月",
     "description": "概要"}
  ]
}
```

---

## 🛠️ 技术栈

| 层 | 技术 |
|----|------|
| 后端框架 | FastAPI + Uvicorn |
| 文档解析 | pdfplumber / python-docx / PyPDF2 |
| OCR（可选） | Tesseract + pytesseract |
| PDF生成 | ReportLab |
| LLM编排 | Dify Workflow |
| 前端 | HTML5 + Vanilla JS |
| 翻译引擎 | 本地映射表 + Dify LLM 双引擎 |

---

## 📄 许可证

MIT License
