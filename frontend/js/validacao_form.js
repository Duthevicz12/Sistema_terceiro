/* ========================================================================
   validacao_form.js — Tratamento do formulário de upload de CSVs
   Validação de seleção de arquivos, envio assíncrono e feedback de erros
   ======================================================================== */

'use strict';

(() => {
  const $ = (seletor) => document.querySelector(seletor);

  const formUpload = $('#form-upload');
  const botaoUpload = $('#botao-upload');
  const textoBotaoUpload = $('#texto-botao-upload');
  const spinnerUpload = $('#spinner-upload');
  const caixaErros = $('#caixa-erros');
  const listaErros = $('#lista-erros');

  /* Chave de cada campo de arquivo para o nome exibido no formulário */
  const NOMES_CAMPOS = {
    professores: 'nome-professores',
    turmas: 'nome-turmas',
    disciplinas: 'nome-disciplinas',
    salas: 'nome-salas',
    restricoes: 'nome-restricoes',
  };

  /* Permite acionar o input file clicando no label */
  document.querySelectorAll('.campo-arquivo input[type="file"]').forEach((input) => {
    input.addEventListener('change', (evento) => {
      const arquivo = evento.target.files[0];
      const alvoNome = NOMES_CAMPOS[evento.target.name];
      const campoNome = document.getElementById(alvoNome);
      if (arquivo) {
        campoNome.textContent = arquivo.name;
      } else {
        campoNome.textContent = '';
      }
      /* Limpa erros anteriores ao selecionar um novo arquivo */
      caixaErros.hidden = true;
      listaErros.innerHTML = '';
    });
  });

  /* Submissão do formulário: monta FormData e envia para a API */
  formUpload.addEventListener('submit', async (evento) => {
    evento.preventDefault();

    const arquivos = formUpload.querySelectorAll('input[type="file"]');
    const temArquivo = Array.from(arquivos).some((input) => input.files.length > 0);

    if (!temArquivo) {
      window.exibirToast('erro', 'Selecione pelo menos um arquivo CSV para importar');
      return;
    }

    const formData = new FormData();
    arquivos.forEach((input) => {
      if (input.files.length > 0) {
        formData.append(input.name, input.files[0]);
      }
    });

    botaoUpload.disabled = true;
    textoBotaoUpload.textContent = 'Importando dados...';
    spinnerUpload.hidden = false;
    listaErros.innerHTML = '';
    caixaErros.hidden = true;

    try {
      const resposta = await fetch('/api/grades/upload', {
        method: 'POST',
        body: formData,
      });
      const dados = await resposta.json();

      if (dados.sucesso) {
        window.exibirToast('sucesso', dados.mensagem || 'Dados importados com sucesso!');
        formUpload.reset();
        document.querySelectorAll('.nome-arquivo').forEach((el) => { el.textContent = ''; });
        await window.carregarDados();
      } else {
        const erros = dados.erros || ['Erro de validacao desconhecido'];
        listaErros.innerHTML = erros.map((erro) => `<li>• ${erro}</li>`).join('');
        caixaErros.hidden = false;
        window.exibirToast('erro', 'Erros encontrados nos arquivos CSV');
      }
    } catch {
      window.exibirToast('erro', 'Erro ao conectar com a API em http://localhost:3000');
    } finally {
      botaoUpload.disabled = false;
      textoBotaoUpload.textContent = '📁 Importar CSVs para o Servidor';
      spinnerUpload.hidden = true;
    }
  });
})();