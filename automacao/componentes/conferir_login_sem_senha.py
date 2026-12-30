"""
ConferirLoginSemSenha: tenta entrar só com o usuário (`in_usuario`), sem senha, e pede à IA
do Proton que confira, pelo print, o aviso que a loja mostra.

Os critérios da verificação "Aviso de senha obrigatória" ficam no dataset, na aba
"Verificação por IA" do Proton, e podem citar os valores do passo: `{{usuario}}` é o
`in_usuario` deste passo. O código só abre a tela, espera o aviso e manda o print.

Nenhuma senha é digitada: o campo fica vazio de propósito.
"""

import logging

from proton.proton_ai import ai_require

from automacao.web import sessao as web
from automacao.web.login import PaginaDeLogin

log = logging.getLogger(__name__)

VERIFICACAO = "Aviso de senha obrigatória"


def executar(parametros: dict) -> None:
    login = PaginaDeLogin().abrir()
    login.entrar(parametros["in_usuario"], "")
    login.mensagem_de_erro()  # espera o aviso aparecer antes do print
    tela = web.print_da_tela("aviso-de-senha-obrigatoria")

    resultado = ai_require(VERIFICACAO, files=[tela])
    log.info("%s: %s (%s de %s critérios)", VERIFICACAO, resultado.status, resultado.met, resultado.total)
