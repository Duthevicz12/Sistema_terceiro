import random
import json
from copy import deepcopy

DIAS = ['segunda', 'terca', 'quarta', 'quinta', 'sexta']
PERIODOS_POR_DIA = 6

def _chave_slot(dia_idx, periodo):
    return f"{dia_idx}_{periodo}"

def _gerar_slots_disponiveis(turno):
    if turno == 'manha':
        return [(d, p) for d in range(len(DIAS)) for p in range(1, 7)]
    elif turno == 'tarde':
        return [(d, p) for d in range(len(DIAS)) for p in range(7, 13)]
    else:
        return [(d, p) for d in range(len(DIAS)) for p in range(13, 19)]

def gerar_grade(professores, turmas, disciplinas, salas, restricoes=None):
    if restricoes is None:
        restricoes = []

    turma_mapa = {t['nome']: t for t in turmas}
    prof_mapa = {p['nome']: p for p in professores}
    sala_mapa = {s['nome']: s for s in salas}

    restricoes_prof_dia = {}
    restricoes_sala_fixa = []
    for r in restricoes:
        if r['tipo'] == 'professor_dia':
            chave = r.get('professor', '')
            dia = r.get('dia_semana', '').lower()
            if chave and dia in DIAS:
                restricoes_prof_dia.setdefault(chave, set()).add(dia)
        elif r['tipo'] == 'sala_fixa':
            restricoes_sala_fixa.append(r)

    sessoes = []
    for d in disciplinas:
        turma_nome = sanitizar_simple(d['turma'])
        prof_nome = sanitizar_simple(d['professor'])
        turma_info = turma_mapa.get(turma_nome, {})
        prof_info = prof_mapa.get(prof_nome, {})
        turno = turma_info.get('turno', 'manha')
        slots = _gerar_slots_disponiveis(turno)
        for i in range(d['aulas_semanais']):
            sessoes.append({
                'disciplina': d['nome'],
                'professor': prof_nome,
                'turma': turma_nome,
                'turno': turno,
                'slots': slots,
                'ordem': i
            })

    random.shuffle(sessoes)

    # salas por turma
    salas_por_turma = {}
    for r in restricoes_sala_fixa:
        turma_n = sanitizar_simple(r.get('turma', ''))
        sala_n = sanitizar_simple(r.get('sala', ''))
        if turma_n and sala_n:
            salas_por_turma.setdefault(turma_n, []).append(sala_n)

    ocupacao_turma = {}
    ocupacao_prof = {}
    ocupacao_sala = {}
    resultado = []

    def resolver(idx):
        if idx == len(sessoes):
            return True
        s = sessoes[idx]
        slots_candidatos = list(s['slots'])
        random.shuffle(slots_candidatos)

        turma = s['turma']
        prof = s['professor']

        slots_fixos = salas_por_turma.get(turma, [])
        salas_candidatas = [sn for sn in slots_fixos if sn in sala_mapa]
        if not salas_candidatas:
            salas_candidatas = list(sala_mapa.keys())

        for dia, periodo in slots_candidatos:
            dia_nome = DIAS[dia]
            if prof in restricoes_prof_dia and dia_nome in restricoes_prof_dia[prof]:
                continue
            ck_t = _chave_slot(dia, periodo)
            ck_p = _chave_slot(dia, periodo)

            if turma in ocupacao_turma and ck_t in ocupacao_turma[turma]:
                continue
            if prof in ocupacao_prof and ck_p in ocupacao_prof[prof]:
                continue

            sala_escolhida = None
            for sn in salas_candidatas:
                ck_s = f"{sn}_{dia}_{periodo}"
                if sn not in ocupacao_sala or ck_s not in ocupacao_sala[sn]:
                    sala_escolhida = sn
                    break
            if sala_escolhida is None:
                continue

            ocupacao_turma.setdefault(turma, set()).add(ck_t)
            ocupacao_prof.setdefault(prof, set()).add(ck_p)
            ck_sala = f"{sala_escolhida}_{dia}_{periodo}"
            ocupacao_sala.setdefault(sala_escolhida, set()).add(ck_sala)

            resultado.append({
                'disciplina': s['disciplina'],
                'professor': prof,
                'turma': turma,
                'sala': sala_escolhida,
                'dia_semana': dia_nome,
                'periodo': periodo
            })

            if resolver(idx + 1):
                return True

            ocupacao_turma[turma].discard(ck_t)
            ocupacao_prof[prof].discard(ck_p)
            ocupacao_sala[sala_escolhida].discard(ck_sala)
            resultado.pop()

        return False

    sucesso = resolver(0)

    if not sucesso:
        # fallback greedy parcial — aceita o que conseguiu
        pass

    return {
        'sucesso': sucesso,
        'mensagem': 'Grade completa gerada com sucesso' if sucesso else 'Grade parcial (conflitos não resolvidos)',
        'atribuicoes': resultado,
        'estatisticas': {
            'total_sessoes': len(sessoes),
            'atribuidas': len(resultado),
            'professores': len(professores),
            'turmas': len(turmas),
            'salas': len(salas),
            'disciplinas': len(disciplinas)
        }
    }

def sanitizar_simple(texto):
    if not texto:
        return ""
    return str(texto).strip().lower()

def converter_para_tabela_grade(atribuicoes):
    tabela = {}
    for a in atribuicoes:
        turma = a['turma']
        dia = a['dia_semana']
        periodo = a['periodo']
        tabela.setdefault(turma, {}).setdefault(dia, {})[periodo] = {
            'disciplina': a['disciplina'],
            'professor': a['professor'],
            'sala': a['sala']
        }
    return tabela
