import os
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

caminho_env = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=caminho_env)

from .rotas.grade_rotas import router as grade_router

app = FastAPI(title="AutoFET - Sistema de Geracao de Grades Escolares")

origem_permitida = os.getenv("ORIGEM_PERMITIDA", "*")
origens = [origem_permitida] if origem_permitida != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origens,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(grade_router, prefix="/api")

@app.get("/api/health")
def health_check():
    return {"sucesso": True, "mensagem": "API AutoFET funcionando!"}

# ----------------------------------------------------------------------
# Frontend estático em HTML5 + CSS3 (servido diretamente da pasta frontend/)
# ----------------------------------------------------------------------
caminho_frontend = Path(__file__).resolve().parent.parent.parent / 'frontend'

caminho_css = caminho_frontend / 'css'
caminho_js = caminho_frontend / 'js'
caminho_assets = caminho_frontend / 'assets'

if caminho_css.exists():
    app.mount("/css", StaticFiles(directory=str(caminho_css)), name="css")

if caminho_js.exists():
    app.mount("/js", StaticFiles(directory=str(caminho_js)), name="js")

if caminho_assets.exists():
    app.mount("/assets", StaticFiles(directory=str(caminho_assets)), name="assets")

@app.get("/", include_in_schema=False)
def servir_pagina_inicial():
    index_path = caminho_frontend / "index.html"
    if index_path.is_file():
        return FileResponse(index_path)
    return JSONResponse(status_code=404, content={"erro": "Pagina nao encontrada"})

@app.get("/{full_path:path}", include_in_schema=False)
async def servir_frontend_ou_fallback(request: Request, full_path: str):
    if full_path.startswith("api"):
        return JSONResponse(status_code=404, content={"detalhe": "Rota nao encontrada"})
    caminho_arquivo = caminho_frontend / full_path
    if full_path and caminho_arquivo.is_file():
        return FileResponse(caminho_arquivo)
    index_path = caminho_frontend / "index.html"
    if index_path.is_file():
        return FileResponse(index_path)
    return {"erro": "Pagina nao encontrada"}