import csv
import io

DIAS_SEMANA = ['segunda', 'terca', 'quarta', 'quinta', 'sexta']
TURNOS = {'manha': range(1, 7), 'tarde': range(7, 13), 'noite': range(13, 19)}

def _ler_csv(conteudo: str):
    arquivo = io.StringIO(conteudo)
    leitor = csv.DictReader(arquivo, skipinitialspace=True)
    return [dict(linha) for linha in leitor]

def parse_professores(conteudo: str):
    linhas = _ler_csv(conteudo)
    dados = []
    erros = []
    for i, linha in enumerate(linhas, start=2):
        nome = linha.get('nome', '').strip()
        if not nome:
            erros.append(f"Linha {i}: nome do professor obrigatório")
            continue
        try:
            carga_min = int(linha.get('carga_minima', 20))
            carga_max = int(linha.get('carga_maxima', 40))
        except ValueError:
            erros.append(f"Linha {i}: cargas devem ser números inteiros")
            continue
        dados.append({'nome': nome, 'carga_minima': carga_min, 'carga_maxima': carga_max})
    return {'dados': dados, 'erros': erros}

def parse_turmas(conteudo: str):
    linhas = _ler_csv(conteudo)
    dados = []
    erros = []
    for i, linha in enumerate(linhas, start=2):
        nome = linha.get('nome', '').strip()
        ano = linha.get('ano', '').strip()
        turno = linha.get('turno', 'manha').strip().lower()
        if not nome or not ano:
            erros.append(f"Linha {i}: nome e ano são obrigatórios")
            continue
        if turno not in TURNOS:
            erros.append(f"Linha {i}: turno inválido '{turno}' (use: manha, tarde, noite)")
            continue
        try:
            qtd = int(linha.get('qtd_alunos', 40))
        except ValueError:
            erros.append(f"Linha {i}: qtd_alunos deve ser número inteiro")
            continue
        dados.append({'nome': nome, 'ano': ano, 'turno': turno, 'qtd_alunos': qtd})
    return {'dados': dados, 'erros': erros}

def parse_salas(conteudo: str):
    linhas = _ler_csv(conteudo)
    dados = []
    erros = []
    for i, linha in enumerate(linhas, start=2):
        nome = linha.get('nome', '').strip()
        if not nome:
            erros.append(f"Linha {i}: nome da sala obrigatório")
            continue
        try:
            capacidade = int(linha.get('capacidade', 40))
        except ValueError:
            erros.append(f"Linha {i}: capacidade deve ser número inteiro")
            continue
        dados.append({'nome': nome, 'capacidade': capacidade})
    return {'dados': dados, 'erros': erros}

def parse_disciplinas(conteudo: str):
    linhas = _ler_csv(conteudo)
    dados = []
    erros = []
    for i, linha in enumerate(linhas, start=2):
        nome = linha.get('nome', '').strip()
        prof = linha.get('professor', '').strip()
        turma = linha.get('turma', '').strip()
        try:
            aulas = int(linha.get('aulas_semanais', 4))
        except ValueError:
            erros.append(f"Linha {i}: aulas_semanais deve ser número inteiro")
            continue
        if not nome:
            erros.append(f"Linha {i}: nome da disciplina obrigatório")
            continue
        if not prof:
            erros.append(f"Linha {i}: professor obrigatório")
            continue
        if not turma:
            erros.append(f"Linha {i}: turma obrigatória")
            continue
        dados.append({'nome': nome, 'professor': prof, 'turma': turma, 'aulas_semanais': aulas})
    return {'dados': dados, 'erros': erros}

def parse_restricoes(conteudo: str):
    linhas = _ler_csv(conteudo)
    dados = []
    erros = []
    for i, linha in enumerate(linhas, start=2):
        tipo = linha.get('tipo', '').strip().lower()
        if tipo not in ('professor_dia', 'sala_fixa'):
            erros.append(f"Linha {i}: tipo inválido '{tipo}' (use: professor_dia, salas_fixa)")
            continue
        professor = linha.get('professor', '').strip()
        turma = linha.get('turma', '').strip()
        sala = linha.get('sala', '').strip()
        dia = linha.get('dia_semana', '').strip().lower()
        dados.append({
            'tipo': tipo,
            'professor': professor,
            'turma': turma,
            'sala': sala,
            'dia_semana': dia
        })
    return {'dados': dados, 'erros': erros}
