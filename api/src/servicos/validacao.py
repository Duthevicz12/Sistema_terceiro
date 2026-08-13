import html
import re

def sanitizar(texto: str) -> str:
    if not texto:
        return ""
    return html.escape(str(texto).strip())

def validar_dados_gerais(professores, turmas, disciplinas, salas):
    erros = []

    nomes_prof = {}
    for p in professores:
        nome = sanitizar(p['nome'])
        if nome in nomes_prof:
            erros.append(f"Professor duplicado: '{nome}'")
        else:
            nomes_prof[nome] = True

    nomes_turmas = {}
    for t in turmas:
        nome = sanitizar(t['nome'])
        if nome in nomes_turmas:
            erros.append(f"Turma duplicada: '{nome}'")
        else:
            nomes_turmas[nome] = True

    nomes_salas = {}
    for s in salas:
        nome = sanitizar(s['nome'])
        if nome in nomes_salas:
            erros.append(f"Sala duplicada: '{nome}'")
        else:
            nomes_salas[nome] = True

    for d in disciplinas:
        prof_nome = sanitizar(d['professor'])
        turma_nome = sanitizar(d['turma'])
        if prof_nome not in nomes_prof:
            erros.append(f"Disciplina '{d['nome']}': professor '{prof_nome}' não encontrado nos professores")
        if turma_nome not in nomes_turmas:
            erros.append(f"Disciplina '{d['nome']}': turma '{turma_nome}' não encontrada nas turmas")
        if d['aulas_semanais'] < 1 or d['aulas_semanais'] > 12:
            erros.append(f"Disciplina '{d['nome']}': aulas_semanais {d['aulas_semanais']} fora do intervalo (1-12)")

    return erros

def validar_e_sanitizar_lista(dados, campos_obrigatorios):
    sanitizados = []
    for i, item in enumerate(dados):
        limpo = {}
        for campo in campos_obrigatorios:
            val = item.get(campo, '')
            limpo[campo] = sanitizar(val) if isinstance(val, str) else val
        for campo in item:
            if campo not in campos_obrigatorios:
                val = item[campo]
                limpo[campo] = sanitizar(val) if isinstance(val, str) else val
        sanitizados.append(limpo)
    return sanitizados
