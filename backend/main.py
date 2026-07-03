# -*- coding: utf-8 -*-
"""FastAPI 后端 - 简历解析 & 日文翻译"""

import sys, os, json, uuid, traceback
from datetime import datetime
from typing import Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from backend.config import (
    UPLOAD_DIR, OUTPUT_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE,
    DIFY_BASE_URL, DIFY_API_KEY,
)
from services.pdf_parser import extract_text
from services.resume_parser import parse_resume
from services.translation_service import translate_resume_locally
from services.pdf_generator import generate_resume_pdf

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

resume_store: Dict[str, Dict[str, Any]] = {}

def uid(): return uuid.uuid4().hex[:16]

def err(e, prefix="处理失败"):
    """统一错误返回，打印完整 traceback 到终端"""
    print(f"\n{'='*60}", flush=True)
    traceback.print_exc()
    print(f"{'='*60}\n", flush=True)
    return JSONResponse({"status": "error", "message": f"{prefix}: {str(e)}"}, status_code=500)

# ===== 前端页面 =====
@app.get("/", response_class=HTMLResponse)
async def root():
    fp = r"D:\初面题\resume-system\frontend\index.html"
    try:
        with open(fp, encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except:
        return HTMLResponse("<h1>前端页面未找到</h1><p>请确认 frontend/index.html 存在</p>")

@app.get("/health")
async def health():
    return {"status": "ok"}

# ===== 上传 =====
@app.post("/api/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    try:
        ext = os.path.splitext(file.filename or ".pdf")[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValueError(f"不支持的文件类型: {ext}，支持: {ALLOWED_EXTENSIONS}")

        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise ValueError(f"文件过大 ({len(content)//1024//1024}MB)，上限 {MAX_FILE_SIZE//1024//1024}MB")

        fid = uid()
        path = os.path.join(UPLOAD_DIR, f"{fid}{ext}")
        with open(path, "wb") as f:
            f.write(content)

        resume_store[fid] = {
            "file_id": fid, "original_filename": file.filename,
            "file_path": path, "file_type": ext,
            "upload_time": datetime.now().isoformat(), "status": "uploaded"
        }
        return {"file_id": fid, "original_filename": file.filename, "status": "uploaded"}
    except Exception as e:
        return err(e, "上传失败")

# ===== 解析 =====
@app.post("/api/parse_resume")
async def parse_resume_api(file_id: str = Form(...), use_ocr: bool = Form(False)):
    try:
        if file_id not in resume_store:
            raise ValueError("file_id 不存在，请重新上传")
        rec = resume_store[file_id]
        fp = rec.get("file_path")
        if not fp or not os.path.exists(fp):
            raise ValueError("文件已丢失，请重新上传")

        # 提取文本
        text = extract_text(fp, use_ocr=use_ocr)
        if not text or len(text.strip()) < 10:
            raise ValueError("无法提取文字，文件可能是纯图片（请勾选OCR重试）或空白文件")

        # 解析
        data = parse_resume(text)
        rec["resume_text"] = text
        rec["parsed_data"] = data
        rec["status"] = "parsed"

        return {"file_id": file_id, "status": "parsed", "parsed_data": data, "text_length": len(text)}
    except Exception as e:
        return err(e, "解析失败")

# ===== 翻译 =====
@app.post("/api/translate_resume")
async def translate_resume_api(file_id: str = Form(...)):
    try:
        if file_id not in resume_store:
            raise ValueError("file_id 不存在")
        rec = resume_store[file_id]
        data = rec.get("parsed_data")
        if not data:
            raise ValueError("未解析，请先解析简历")

        translated = translate_resume_locally(data)
        rec["translated_data"] = translated
        rec["status"] = "translated"
        return {"file_id": file_id, "status": "translated", "translated_data": translated}
    except Exception as e:
        return err(e, "翻译失败")

# ===== 生成PDF =====
@app.post("/api/generate_pdf")
async def generate_pdf_api(file_id: str = Form(...), use_translated: bool = Form(True)):
    try:
        if file_id not in resume_store:
            raise ValueError("file_id 不存在")
        rec = resume_store[file_id]
        data = rec.get("translated_data") or rec.get("parsed_data")
        if not data:
            raise ValueError("请先解析简历")

        pdf_name = f"{file_id}.pdf"
        pdf_path = os.path.join(OUTPUT_DIR, pdf_name)
        generate_resume_pdf(data, pdf_path)

        rec["pdf_path"] = pdf_path
        rec["pdf_filename"] = pdf_name
        rec["status"] = "completed"
        return {"file_id": file_id, "status": "completed", "pdf_filename": pdf_name}
    except Exception as e:
        return err(e, "PDF生成失败")

# ===== 下载 =====
@app.get("/api/download/{file_id}")
async def download_pdf(file_id: str):
    if file_id not in resume_store:
        raise HTTPException(404, "file_id 不存在")
    rec = resume_store[file_id]
    fp = rec.get("pdf_path")
    if not fp or not os.path.exists(fp):
        raise HTTPException(404, "PDF未生成")
    name = os.path.splitext(rec.get("original_filename", "resume"))[0] + "_日文履歴書.pdf"
    return FileResponse(fp, filename=name, media_type="application/pdf")

# ===== 一键全流程 =====
@app.post("/api/process_all")
async def process_all(file: UploadFile = File(...), use_ocr: bool = Form(False)):
    try:
        # 上传
        ext = os.path.splitext(file.filename or ".pdf")[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValueError(f"不支持的文件类型: {ext}")
        content = await file.read()
        fid = uid()
        path = os.path.join(UPLOAD_DIR, f"{fid}{ext}")
        with open(path, "wb") as f:
            f.write(content)

        # 解析
        text = extract_text(path, use_ocr=use_ocr)
        if not text or len(text.strip()) < 10:
            raise ValueError("无法提取文字，请勾选OCR后重试")
        parsed = parse_resume(text)

        # 翻译
        translated = translate_resume_locally(parsed)

        # PDF
        pdf_name = f"{fid}.pdf"
        pdf_path = os.path.join(OUTPUT_DIR, pdf_name)
        generate_resume_pdf(translated, pdf_path)

        resume_store[fid] = {
            "file_id": fid, "original_filename": file.filename,
            "file_path": path, "file_type": ext, "status": "completed",
            "parsed_data": parsed, "self_evaluation": parsed.get("self_evaluation", []), "translated_data": translated,
            "pdf_path": pdf_path, "pdf_filename": pdf_name,
        }

        return {
            "file_id": fid, "status": "completed",
            "parsed_data": parsed, "self_evaluation": parsed.get("self_evaluation", []), "translated_data": translated,
            "pdf_filename": pdf_name,
        }
    except Exception as e:
        return err(e, "全流程处理失败")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=5001)

