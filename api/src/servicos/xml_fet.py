import subprocess
import shutil
import os
from pathlib import Path

FET_EXECUTAVEIS = ['fet', 'fet-cl', 'fet-cli']

def encontrar_fet_binario():
    for nome in FET_EXECUTAVEIS:
        caminho = shutil.which(nome)
        if caminho:
            return caminho
    return None

def gerar_xml_fet(dados_gerais):
    professores = dados_gerais.get('professores', [])
    turmas = dados_gerais.get('turmas', [])
    disciplinas = dados_gerais.get('disciplinas', [])
    salas = dados_gerais.get('salas', [])

    dias = ['Segunda', 'Terca', 'Quarta', 'Quinta', 'Sexta']
    periodos_manha = [f'{i}o_periodo' for i in range(1, 7)]
    periodos_tarde = [f'{i}o_periodo' for i in range(7, 13)]
    periodos_noite = [f'{i}o_periodo' for i in range(13, 19)]

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<!DOCTYPE fet>\n'
    xml += '<fet version="6.8.5">\n'

    xml += '  <hours>\n'
    xml += '    <number>18</number>\n'
    for i in range(1, 19):
        xml += f'    <name>{i}o periodo</name>\n'
    xml += '  </hours>\n'

    xml += '  <days>\n'
    xml += f'    <number>{len(dias)}</number>\n'
    for d in dias:
        xml += f'    <name>{d}</name>\n'
    xml += '  </days>\n'

    xml += '  <subjects>\n'
    xml += f'    <number>{len(disciplinas)}</number>\n'
    for disc in disciplinas:
        nome = disc.get('nome', 'disciplina').replace('&', '&amp;')
        xml += f'    <name>{nome}</name>\n'
    xml += '  </subjects>\n'

    xml += '  <teachers>\n'
    xml += f'    <number>{len(professores)}</number>\n'
    for prof in professores:
        nome = prof.get('nome', 'professor').replace('&', '&amp;')
        xml += f'    <name>{nome}</name>\n'
    xml += '  </teachers>\n'

    xml += '  <classes>\n'
    xml += f'    <number>{len(turmas)}</number>\n'
    for turma in turmas:
        nome = turma.get('nome', 'turma').replace('&', '&amp;')
        xml += f'    <name>{nome}</name>\n'
    xml += '  </classes>\n'

    xml += '  <rooms>\n'
    xml += f'    <number>{len(salas)}</number>\n'
    for sala in salas:
        nome = sala.get('nome', 'sala').replace('&', '&amp;')
        xml += f'    <name>{nome}</name>\n'
    xml += '  </rooms>\n'

    xml += '  <time_constraints>\n'
    xml += '  </time_constraints>\n'
    xml += '  <space_constraints>\n'
    xml += '  </space_constraints>\n'

    xml += '</fet>\n'
    return xml

def executar_fet(caminho_xml, timeout_segundos=120):
    binario = encontrar_fet_binario()
    if not binario:
        return {'sucesso': False, 'mensagem': 'Executável FET não encontrado no sistema'}
    try:
        resultado = subprocess.run(
            [binario, '--inputfile', caminho_xml],
            capture_output=True,
            text=True,
            timeout=timeout_segundos
        )
        if resultado.returncode == 0:
            return {'sucesso': True, 'mensagem': 'FET executado com sucesso'}
        else:
            return {'sucesso': False, 'mensagem': f'Erro FET: {resultado.stderr}'}
    except subprocess.TimeoutExpired:
        return {'sucesso': False, 'mensagem': f'FET excedeu timeout de {timeout_segundos}s'}
    except Exception as e:
        return {'sucesso': False, 'mensagem': f'Erro ao executar FET: {str(e)}'}
