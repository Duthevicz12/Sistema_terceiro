from fastapi import APIRouter, UploadFile, File, Query
from fastapi.responses import JSONResponse, Response
from ..controladores.grade_controlador import (
    upload_dados, obter_dados_cadastrados, gerar_nova_grade,
    listar_execucoes, obter_execucao, exportar_grade_csv
)

router = APIRouter()

@router.post("/grades/upload")
async def upload_grades(
    professores: UploadFile = File(None),
    turmas: UploadFile = File(None),
    disciplinas: UploadFile = File(None),
    salas: UploadFile = File(None),
    restricoes: UploadFile = File(None)
):
    pastas = {}
    arquivos = {
        'professores': professores,
        'turmas': turmas,
        'disciplinas': disciplinas,
        'salas': salas,
        'restricoes': restricoes
    }
    for chave, arquivo in arquivos.items():
        if arquivo and arquivo.filename:
            conteudo = await arquivo.read()
            pastas[chave] = conteudo.decode('utf-8', errors='replace')

    resultado = upload_dados(pastas)
    status = 200 if resultado['sucesso'] else 422
    return JSONResponse(status_code=status, content=resultado)

@router.get("/grades/dados")
def obter_dados():
    return obter_dados_cadastrados()

@router.post("/grades/gerar")
def gerar_grade_rota():
    resultado = gerar_nova_grade()
    status = 200 if resultado['sucesso'] else 422
    return JSONResponse(status_code=status, content=resultado)

@router.get("/grades/execucoes")
def listar_execucoes_rota():
    return listar_execucoes()

@router.get("/grades/execucoes/{execucao_id}")
def obter_execucao_rota(execucao_id: int):
    resultado = obter_execucao(execucao_id)
    if not resultado['sucesso']:
        return JSONResponse(status_code=404, content=resultado)
    return resultado

@router.get("/grades/exportar/{execucao_id}")
def exportar_csv_rota(execucao_id: int):
    csv_content = exportar_grade_csv(execucao_id)
    if csv_content is None:
        return JSONResponse(status_code=404, content={'sucesso': False, 'mensagem': 'Grade não encontrada'})
    return Response(
        content=csv_content,
        media_type='text/csv',
        headers={'Content-Disposition': f'attachment; filename=grade_{execucao_id}.csv'}
    )
