/* ========================================================================
   app.js — Interações da página: tabs de código, carregamento de dados,
   geração de grade, modal de visualização e notificações (toast)
   Frontend do AutoFET em HTML5 + CSS3 + JavaScript puro
   ======================================================================== */

'use strict';

/* ---------- Estado global compartilhado com validacao_form.js ---------- */
window.estadoGlobal = {
  dadosCadastrados: null,
  execucoes: [],
  gradeModal: null,
  visualizacaoModal: 'turma',
  selecionadaModal: ''
};

/* ---------- Snippets de código exibidos no Hero ---------- */
const SNIPPETS = {
  python: `from fastapi import FastAPI, UploadFile
from servicos.motor_grade import gerar_grade

app = FastAPI(title="AutoFET API")

@app.post("/api/grades/gerar")
def gerar_grade_escolar():
    # Le dados do SQLite e gera a grade
    resultado = gerar_grade(
        professores, turmas,
        disciplinas, salas
    )
    return {"tabela": resultado}

# Motor com backtracking para
# resolver conflitos de horarios
# e alocacao de salas`,
  frontend: `<!-- frontend/index.html (HTML5 semantico) -->
<header class="cabecalho">
  <a href="#topo" class="marca">
    <span class="marca-nome">AutoFET</span>
  </a>
  <nav class="nav-principal">
    <a href="#importacao" class="botao-destaque">
      Importar CSVs
    </a>
  </nav>
</header>

/* frontend/css/estilos.css (CSS3 puro)
   Dark Glassmorphism com variaveis */
:root {
  --vidro: rgba(15, 23, 42, 0.75);
  --desfoque: blur(16px);
  --gradiente-marca:
    linear-gradient(to right,
      #c084fc, #22d3ee, #34d399);
}`,
};

/* Nomes de arquivo exibidos na barra da janela de código */
const NOMES_ARQUIVO = {
  python: 'api/src/servicos/motor_grade.py',
  frontend: 'frontend/index.html',
};

/* ---------- Referências aos elementos do DOM ---------- */
const $ = (seletor) => document.querySelector(seletor);

const elementos = {
  codigoExibido: $('#codigo-exibido'),
  nomeArquivo: $('#nome-arquivo'),
  abaPython: $('#aba-python'),
  abaFrontend: $('#aba-frontend'),

  painelDados: $('#painel-dados'),
  totalProfessores: $('#total-professores'),
  totalTurmas: $('#total-turmas'),
  totalDisciplinas: $('#total-disciplinas'),
  totalSalas: $('#total-salas'),

  botaoGerar: $('#botao-gerar'),
  textoBotaoGerar: $('#texto-botao-gerar'),
  spinnerGerar: $('#spinner-gerar'),
  painelResultado: $('#painel-resultado'),
  botaoVisualizar: $('#botao-visualizar'),
  gridEstatisticas: $('#grid-estatisticas'),
  resultadoMensagem: $('#resultado-mensagem'),

  painelHistorico: $('#painel-historico'),
  listaExecucoes: $('#lista-execucoes'),

  modal: $('#modal-grade'),
  modalTitulo: $('#modal-titulo'),
  modalBadge: $('#modal-badge'),
  modalSubtitulo: $('#modal-subtitulo'),
  modoTurma: $('#modo-turma'),
  modoProfessor: $('#modo-professor'),
  botaoFecharModal: $('#botao-fechar-modal'),
  botaoFecharRodape: $('#botao-fechar-rodape'),
  chipsGrade: $('#chips-grade'),
  tabelaWrapper: $('#tabela-wrapper'),
  corpoTabelaGrade: $('#corpo-tabela-grade'),
  botaoExportarCsv: $('#botao-exportar-csv'),

  toast: $('#toast'),
};

/* ========================================================================
   TOAST (notificação flutuante)
   ======================================================================== */
let temporizadorToast = null;

function exibirToast(tipo, mensagem) {
  clearTimeout(temporizadorToast);
  elementos.toast.textContent = mensagem;
  elementos.toast.className = 'toast ' + (tipo === 'sucesso' ? 'toast-sucesso' : 'toast-erro');
  elementos.toast.hidden = false;
  temporizadorToast = setTimeout(() => {
    elementos.toast.hidden = true;
  }, 4000);
}
window.exibirToast = exibirToast;

/* ========================================================================
   TABS DO HERO (Python | HTML/CSS)
   ======================================================================== */
function alternarAba(aba) {
  elementos.codigoExibido.textContent = SNIPPETS[aba];
  elementos.nomeArquivo.textContent = NOMES_ARQUIVO[aba];

  elementos.abaPython.classList.remove('ativa-python');
  elementos.abaFrontend.classList.remove('ativa-frontend');

  if (aba === 'python') {
    elementos.abaPython.classList.add('ativa-python');
  } else {
    elementos.abaFrontend.classList.add('ativa-frontend');
  }
}

/* ========================================================================
   DADOS CADASTRADOS (GET /api/grades/dados)
   ======================================================================== */
async function carregarDados() {
  try {
    const resposta = await fetch('/api/grades/dados');
    const dados = await resposta.json();
    if (!dados.sucesso) return;

    window.estadoGlobal.dadosCadastrados = dados.dados;
    elementos.totalProfessores.textContent = (dados.dados.professores || []).length;
    elementos.totalTurmas.textContent = (dados.dados.turmas || []).length;
    elementos.totalDisciplinas.textContent = (dados.dados.disciplinas || []).length;
    elementos.totalSalas.textContent = (dados.dados.salas || []).length;
    elementos.painelDados.hidden = false;

    const temDisciplinas = (dados.dados.disciplinas || []).length > 0;
    elementos.botaoGerar.disabled = !temDisciplinas;
    elementos.botaoGerar.title = temDisciplinas
      ? 'Gerar a grade escolar com os dados importados'
      : 'Importe disciplinas antes de gerar a grade';
  } catch {
    /* servidor indisponível — mantém estado vazio */
  }
}
window.carregarDados = carregarDados;

/* ========================================================================
   HISTÓRICO DE EXECUÇÕES (GET /api/grades/execucoes)
   ======================================================================== */
async function carregarExecucoes() {
  try {
    const resposta = await fetch('/api/grades/execucoes');
    const dados = await resposta.json();
    if (!dados.sucesso) return;

    window.estadoGlobal.execucoes = dados.dados || [];
    renderizarExecucoes();
  } catch {
    /* servidor indisponível */
  }
}
window.carregarExecucoes = carregarExecucoes;

function renderizarExecucoes() {
  const execucoes = window.estadoGlobal.execucoes;
  elementos.painelHistorico.hidden = execucoes.length === 0;
  if (execucoes.length === 0) return;

  elementos.listaExecucoes.innerHTML = execucoes.map((execucao) => {
    const sucesso = execucao.status === 'sucesso';
    const classeStatus = sucesso ? 'status-sucesso' : 'status-erro';
    return `
      <div class="item-execucao">
        <div class="execucao-info">
          <span class="status-dot ${classeStatus}"></span>
          <span class="execucao-id">#${execucao.id}</span>
          <span class="execucao-data">${execucao.criada_em}</span>
          <span class="execucao-resumo">${execucao.resumo}</span>
        </div>
        <div class="execucao-acoes">
          <a href="/api/grades/exportar/${execucao.id}" class="botao-secundario">CSV</a>
          <button type="button" class="botao-secundario roxo" data-execucao-id="${execucao.id}">Ver Grade</button>
        </div>
      </div>
    `;
  }).join('');

  elementos.listaExecucoes.querySelectorAll('[data-execucao-id]').forEach((botao) => {
    botao.addEventListener('click', () => visualizarGradePorExecucao(Number(botao.dataset.execucaoId)));
  });
}

async function visualizarGradePorExecucao(execucaoId) {
  try {
    const resposta = await fetch(`/api/grades/execucoes/${execucaoId}`);
    const dados = await resposta.json();
    if (dados.sucesso) {
      abrirModalGrade(dados.dados);
    } else {
      exibirToast('erro', 'Erro ao carregar grade');
    }
  } catch {
    exibirToast('erro', 'Erro ao carregar grade');
  }
}

/* ========================================================================
   GERAR GRADE (POST /api/grades/gerar)
   ======================================================================== */
async function gerarGrade() {
  elementos.botaoGerar.disabled = true;
  elementos.textoBotaoGerar.textContent = 'Gerando grade...';
  elementos.spinnerGerar.hidden = false;

  try {
    const resposta = await fetch('/api/grades/gerar', { method: 'POST' });
    const dados = await resposta.json();

    if (dados.sucesso) {
      exibirToast('sucesso', dados.mensagem || 'Grade gerada com sucesso!');
      window.estadoGlobal.gradeModal = {
        id: dados.execucao_id,
        resumo: dados.mensagem,
        tabela: dados.tabela || {}
      };
      renderizarResultado(dados);
      await carregarExecucoes();
    } else {
      exibirToast('erro', dados.mensagem || 'Erro ao gerar a grade');
    }
  } catch {
    exibirToast('erro', 'Erro ao conectar com a API em http://localhost:3000');
  } finally {
    elementos.textoBotaoGerar.textContent = '⚙️ Gerar Grade Escolar';
    elementos.spinnerGerar.hidden = true;
    const temDisciplinas = window.estadoGlobal.dadosCadastrados && window.estadoGlobal.dadosCadastrados.disciplinas.length > 0;
    elementos.botaoGerar.disabled = !temDisciplinas;
  }
}

function renderizarResultado(dados) {
  elementos.painelResultado.hidden = false;
  elementos.resultadoMensagem.textContent = dados.mensagem || '';

  const estatisticas = dados.estatisticas || {};
  const itens = [
    { rotulo: 'Sessoes', valor: estatisticas.total_sessoes, cor: '' },
    { rotulo: 'Atribuidas', valor: estatisticas.atribuidas, cor: 'verde' },
    { rotulo: 'Professores', valor: estatisticas.professores, cor: 'roxo' },
    { rotulo: 'Turmas', valor: estatisticas.turmas, cor: 'ciano' },
    { rotulo: 'Salas', valor: estatisticas.salas, cor: 'ambar' },
  ];

  elementos.gridEstatisticas.innerHTML = itens.map((item) => `
    <div class="cartao-estatistica">
      <p class="valor">${item.valor ?? 0}</p>
      <p class="rotulo">${item.rotulo}</p>
    </div>
  `).join('');
}

/* ========================================================================
   MODAL DE GRADE (visualização por turma/professor)
   ======================================================================== */
const DIAS = ['segunda', 'terca', 'quarta', 'quinta', 'sexta'];

function corPorDisciplina(nome) {
  let hash = 0;
  for (let i = 0; i < (nome || '').length; i++) {
    hash = ((hash << 5) - hash) + nome.charCodeAt(i);
    hash |= 0;
  }
  return Math.abs(hash) % 8;
}

function formatarPeriodo(periodo) {
  const num = parseInt(periodo, 10);
  return isNaN(num) ? `${periodo}h` : `${num}h`;
}

function abrirModalGrade(grade) {
  window.estadoGlobal.gradeModal = grade;
  window.estadoGlobal.visualizacaoModal = 'turma';
  window.estadoGlobal.selecionadaModal = '';

  const id = grade.id;
  elementos.modalTitulo.innerHTML = 'Grade Escolar' + (id
    ? '<span class="badge-secundario">#' + id + '</span>'
    : '');
  elementos.modalBadge.hidden = true;
  elementos.modalSubtitulo.textContent = grade.resumo || 'Visualizacao da grade gerada';

  ativarModo('turma');
  renderizarModal();
  elementos.modal.hidden = false;
  elementos.modal.setAttribute('aria-hidden', 'false');
}
window.abrirModalGrade = abrirModalGrade;

function fecharModalGrade() {
  elementos.modal.hidden = true;
  elementos.modal.setAttribute('aria-hidden', 'true');
}

function ativarModo(modo) {
  elementos.modoTurma.classList.remove('ativo-turma', 'ativo-professor');
  elementos.modoProfessor.classList.remove('ativo-turma', 'ativo-professor');
  if (modo === 'turma') {
    elementos.modoTurma.classList.add('ativo-turma');
  } else {
    elementos.modoProfessor.classList.add('ativo-professor');
  }
}

function renderizarModal() {
  const grade = window.estadoGlobal.gradeModal;
  const tabela = (grade && grade.tabela) || {};
  const chaves = Object.keys(tabela).sort();

  if (chaves.length === 0) {
    elementos.chipsGrade.hidden = true;
    elementos.tabelaWrapper.hidden = true;
    elementos.corpoTabelaGrade.innerHTML = '';
    document.querySelector('.numero-config').textContent = 'Nenhuma grade disponivel';
    return;
  }

  document.querySelector('.numero-config').textContent = '';

  const selecionadaAtual = window.estadoGlobal.selecionadaModal || chaves[0] || '';

  /* Chips de seleção (turmas/professores) */
  elementos.chipsGrade.hidden = false;
  elementos.chipsGrade.innerHTML = chaves.map((chave) => {
    const ativa = selecionadaAtual === chave;
    return `<button type="button" class="chip ${ativa ? 'chip-ativo' : 'chip-inativo'}" data-chave="${chave}">${chave}</button>`;
  }).join('');

  elementos.chipsGrade.querySelectorAll('.chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      window.estadoGlobal.selecionadaModal = chip.dataset.chave;
      renderizarModal();
    });
  });

  /* Períodos disponíveis para a entidade selecionada */
  const dados = tabela[selecionadaAtual] || {};
  const periodos = new Set();
  Object.values(dados).forEach((dias) => {
    Object.keys(dias).forEach((p) => periodos.add(parseInt(p, 10)));
  });
  const periodosOrdenados = [...periodos].sort((a, b) => a - b);

  if (periodosOrdenados.length === 0) {
    elementos.tabelaWrapper.hidden = true;
    return;
  }

  elementos.tabelaWrapper.hidden = false;
  elementos.corpoTabelaGrade.innerHTML = periodosOrdenados.map((periodo) => {
    const celulas = DIAS.map((dia) => {
      const celula = dados[dia] ? dados[dia][periodo] : null;
      if (!celula) {
        return `<td><div class="celula-vazia">—</div></td>`;
      }
      const cor = corPorDisciplina(celula.disciplina);
      return `
        <td>
          <div class="cartao-disciplina disc-${cor}">
            <span class="disc-nome">${celula.disciplina}</span>
            <span class="disc-detalhe">${celula.professor}</span>
            <span class="disc-sala">${celula.sala}</span>
          </div>
        </td>`;
    }).join('');
    return `<tr><td class="celula-periodo">${formatarPeriodo(periodo)}</td>${celulas}</tr>`;
  }).join('');

  /* Botão de exportação CSV no rodapé do modal */
  if (grade.id) {
    elementos.botaoExportarCsv.href = `/api/grades/exportar/${grade.id}`;
    elementos.botaoExportarCsv.hidden = false;
  } else {
    elementos.botaoExportarCsv.hidden = true;
  }
}

/* ========================================================================
   INICIALIZAÇÃO
   ======================================================================== */
function inicializar() {
  elementos.abaPython.addEventListener('click', () => alternarAba('python'));
  elementos.abaFrontend.addEventListener('click', () => alternarAba('frontend'));
  alternarAba('python');

  elementos.botaoGerar.addEventListener('click', gerarGrade);

  elementos.botaoVisualizar.addEventListener('click', () => {
    const grade = window.estadoGlobal.gradeModal;
    if (grade) abrirModalGrade(grade);
  });

  elementos.botaoFecharModal.addEventListener('click', fecharModalGrade);
  elementos.botaoFecharRodape.addEventListener('click', fecharModalGrade);

  elementos.modoTurma.addEventListener('click', () => {
    window.estadoGlobal.visualizacaoModal = 'turma';
    window.estadoGlobal.selecionadaModal = '';
    ativarModo('turma');
    renderizarModal();
  });

  elementos.modoProfessor.addEventListener('click', () => {
    window.estadoGlobal.visualizacaoModal = 'professor';
    window.estadoGlobal.selecionadaModal = '';
    ativarModo('professor');
    renderizarModal();
  });

  /* Fechar modal ao clicar fora do painel */
  elementos.modal.addEventListener('click', (evento) => {
    if (evento.target === elementos.modal) fecharModalGrade();
  });

  /* Fechar modal com a tecla ESC */
  document.addEventListener('keydown', (evento) => {
    if (evento.key === 'Escape' && !elementos.modal.hidden) fecharModalGrade();
  });

  /* Atalho do logotipo para o topo */
  document.querySelector('.marca').addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  carregarDados();
  carregarExecucoes();
}

document.addEventListener('DOMContentLoaded', inicializar);