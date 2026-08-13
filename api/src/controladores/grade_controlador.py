import json
from ..config.conexao_banco import obter_conexao
from ..servicos.parser_csv import parse_professores, parse_turmas, parse_disciplinas, parse_salas, parse_restricoes
from ..servicos.validacao import validar_dados_gerais, validar_e_sanitizar_lista
from ..servicos.motor_grade import gerar_grade, converter_para_tabela_grade
from ..servicos.xml_fet import gerar_xml_fet, executar_fet
from pathlib import Path

def _salvar_tabela(conexao, tabela, colunas, dados):
    cursor = conexao.cursor()
    col_names = ', '.join(colunas)
    placeholders = ', '.join(['?'] * len(colunas))
    sql = f'INSERT INTO {tabela} ({col_names}) VALUES ({placeholders})'
    for item in dados:
        valores = tuple(item[c] for c in colunas)
        cursor.execute(sql, valores)
    conexao.commit()

def _carregar_dados(conexao):
    cursor = conexao.cursor()
    cursor.execute('SELECT * FROM professores')
    professores = cursor.fetchall()
    cursor.execute('SELECT * FROM turmas')
    turmas = cursor.fetchall()
    cursor.execute('SELECT * FROM disciplinas')
    disciplinas = cursor.fetchall()
    cursor.execute('SELECT * FROM salas')
    salas = cursor.fetchall()
    cursor.execute('SELECT * FROM restricoes')
    restricoes = cursor.fetchall()
    return professores, turmas, disciplinas, salas, restricoes

def upload_dados(pastas):
    resultados = {}
    todos_erros = []

    if 'professores' in pastas:
        r = parse_professores(pastas['professores'])
        resultados['professores'] = r
        todos_erros.extend(r['erros'])
    if 'turmas' in pastas:
        r = parse_turmas(pastas['turmas'])
        resultados['turmas'] = r
        todos_erros.extend(r['erros'])
    if 'salas' in pastas:
        r = parse_salas(pastas['salas'])
        resultados['salas'] = r
        todos_erros.extend(r['erros'])
    if 'disciplinas' in pastas:
        r = parse_disciplinas(pastas['disciplinas'])
        resultados['disciplinas'] = r
        todos_erros.extend(r['erros'])
    if 'restricoes' in pastas:
        r = parse_restricoes(pastas['restricoes'])
        resultados['restricoes'] = r
        todos_erros.extend(r['erros'])

    if todos_erros:
        return {'sucesso': False, 'erros': todos_erros, 'detalhes': resultados}

    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()

        if 'professores' in resultados:
            cursor.execute('DELETE FROM professores')
            for p in resultados['professores']['dados']:
                cursor.execute(
                    'INSERT INTO professores (nome, carga_minima, carga_maxima) VALUES (?, ?, ?)',
                    (p['nome'], p['carga_minima'], p['carga_maxima'])
                )

        if 'turmas' in resultados:
            cursor.execute('DELETE FROM turmas')
            for t in resultados['turmas']['dados']:
                cursor.execute(
                    'INSERT INTO turmas (nome, ano, turno, qtd_alunos) VALUES (?, ?, ?, ?)',
                    (t['nome'], t['ano'], t['turno'], t['qtd_alunos'])
                )

        if 'salas' in resultados:
            cursor.execute('DELETE FROM salas')
            for s in resultados['salas']['dados']:
                cursor.execute(
                    'INSERT INTO salas (nome, capacidade) VALUES (?, ?)',
                    (s['nome'], s['capacidade'])
                )

        cursor.execute('SELECT id, nome FROM professores')
        map_prof = {r['nome']: r['id'] for r in cursor.fetchall()}
        cursor.execute('SELECT id, nome FROM turmas')
        map_turma = {r['nome']: r['id'] for r in cursor.fetchall()}

        if 'disciplinas' in resultados:
            cursor.execute('DELETE FROM disciplinas')
            for d in resultados['disciplinas']['dados']:
                prof_id = map_prof.get(d['professor'], 0)
                turma_id = map_turma.get(d['turma'], 0)
                cursor.execute(
                    'INSERT INTO disciplinas (nome, professor_id, turma_id, aulas_semanais) VALUES (?, ?, ?, ?)',
                    (d['nome'], prof_id, turma_id, d['aulas_semanais'])
                )

        if 'restricoes' in resultados:
            cursor.execute('DELETE FROM restricoes')
            for r in resultados['restricoes']['dados']:
                prof_id = map_prof.get(r['professor'], None)
                turma_id = map_turma.get(r['turma'], None)
                cursor.execute(
                    'INSERT INTO restricoes (tipo, professor_id, turma_id, sala_id, dia_semana) VALUES (?, ?, ?, ?, ?)',
                    (r['tipo'], prof_id, turma_id, None, r['dia_semana'])
                )

        conexao.commit()
    finally:
        conexao.close()

    return {'sucesso': True, 'mensagem': 'Dados importados com sucesso'}

def obter_dados_cadastrados():
    conexao = obter_conexao()
    try:
        professores, turmas, disciplinas, salas, restricoes = _carregar_dados(conexao)
    finally:
        conexao.close()

    cursor_disc = []
    conexao2 = obter_conexao()
    try:
        cursor = conexao2.cursor()
        cursor.execute('''
            SELECT d.id, d.nome, p.nome as professor, t.nome as turma, d.aulas_semanais
            FROM disciplinas d
            LEFT JOIN professores p ON d.professor_id = p.id
            LEFT JOIN turmas t ON d.turma_id = t.id
        ''')
        cursor_disc = cursor.fetchall()
    finally:
        conexao2.close()

    return {
        'sucesso': True,
        'dados': {
            'professores': professores,
            'turmas': turmas,
            'disciplinas': cursor_disc,
            'salas': salas,
            'restricoes': restricoes
        }
    }

def gerar_nova_grade():
    conexao = obter_conexao()
    try:
        professores, turmas, disciplinas, salas, restricoes = _carregar_dados(conexao)
    finally:
        conexao.close()

    if not professores:
        return {'sucesso': False, 'mensagem': 'Nenhum professor cadastrado'}
    if not turmas:
        return {'sucesso': False, 'mensagem': 'Nenhuma turma cadastrada'}
    if not disciplinas:
        return {'sucesso': False, 'mensagem': 'Nenhuma disciplina cadastrada'}
    if not salas:
        return {'sucesso': False, 'mensagem': 'Nenhuma sala cadastrada'}

    profs = [dict(p) for p in professores]
    turmas_list = [dict(t) for t in turmas]
    discs = []
    for d in disciplinas:
        d_dict = dict(d)
        # resolver nomes
        conexao2 = obter_conexao()
        try:
            cursor = conexao2.cursor()
            cursor.execute('SELECT nome FROM professores WHERE id = ?', (d['professor_id'],))
            row = cursor.fetchone()
            d_dict['professor'] = row['nome'] if row else ''
            cursor.execute('SELECT nome FROM turmas WHERE id = ?', (d['turma_id'],))
            row = cursor.fetchone()
            d_dict['turma'] = row['nome'] if row else ''
        finally:
            conexao2.close()
        discs.append(d_dict)

    salas_list = [dict(s) for s in salas]
    restr_list = []
    for r in restricoes:
        r_dict = dict(r)
        conexao2 = obter_conexao()
        try:
            cursor = conexao2.cursor()
            cursor.execute('SELECT nome FROM professores WHERE id = ?', (r.get('professor_id', 0),))
            row = cursor.fetchone()
            r_dict['professor'] = row['nome'] if row else ''
            cursor.execute('SELECT nome FROM turmas WHERE id = ?', (r.get('turma_id', 0),))
            row = cursor.fetchone()
            r_dict['turma'] = row['nome'] if row else ''
        finally:
            conexao2.close()
        restr_list.append(r_dict)

    resultado_motor = gerar_grade(profs, turmas_list, discs, salas_list, restr_list)
    tabela = converter_para_tabela_grade(resultado_motor['atribuicoes'])

    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            'INSERT INTO execucoes (status, resumo, resultado_json) VALUES (?, ?, ?)',
            ('sucesso' if resultado_motor['sucesso'] else 'erro',
             resultado_motor['mensagem'],
             json.dumps(tabela, ensure_ascii=False))
        )
        execucao_id = cursor.lastrowid
        conexao.commit()
    finally:
        conexao.close()

    return {
        'sucesso': True,
        'execucao_id': execucao_id,
        'mensagem': resultado_motor['mensagem'],
        'tabela': tabela,
        'estatisticas': resultado_motor['estatisticas']
    }

def listar_execucoes():
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute('SELECT id, criada_em, status, resumo FROM execucoes ORDER BY id DESC LIMIT 50')
        execucoes = cursor.fetchall()
    finally:
        conexao.close()
    return {'sucesso': True, 'dados': execucoes}

def obter_execucao(execucao_id):
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute('SELECT * FROM execucoes WHERE id = ?', (execucao_id,))
        execucao = cursor.fetchone()
    finally:
        conexao.close()

    if not execucao:
        return {'sucesso': False, 'mensagem': 'Execução não encontrada'}

    tabela = {}
    if execucao.get('resultado_json'):
        try:
            tabela = json.loads(execucao['resultado_json'])
        except json.JSONDecodeError:
            pass

    return {
        'sucesso': True,
        'dados': {
            'id': execucao['id'],
            'criada_em': execucao['criada_em'],
            'status': execucao['status'],
            'resumo': execucao['resumo'],
            'tabela': tabela
        }
    }

def exportar_grade_csv(execucao_id):
    resultado = obter_execucao(execucao_id)
    if not resultado['sucesso']:
        return None

    tabela = resultado['dados']['tabela']
    linhas_csv = ['Turma,Dia,Periodo,Disciplina,Professor,Sala']
    for turma, dias in sorted(tabela.items()):
        for dia, periodos in dias.items():
            for periodo, info in sorted(periodos.items()):
                linha = f'"{turma}","{dia}",{periodo},"{info["disciplina"]}","{info["professor"]}","{info["sala"]}"'
                linhas_csv.append(linha)

    return '\n'.join(linhas_csv)
