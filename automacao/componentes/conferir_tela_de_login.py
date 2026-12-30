"""
ConferirTelaDeLogin: abre a loja e pede à IA do Proton que confira o print da tela de login.

O que a tela precisa mostrar não fica no código: são os critérios da verificação "Tela de
login", que cada dataset preenche na aba "Verificação por IA" do Proton. Assim o mesmo passo
confere outra marca, outro idioma ou outra versão da tela sem mudar uma linha.

A verificação vem da Proton Cloud SDK (`proton.proton_ai`). `ai_require` reprova o passo
quando algum critério não é atendido (falha de negócio, com a justificativa da IA no painel
de Erro). Fora do Proton nada é verificado: a SDK avisa no console e o passo segue.
"""

import logging

from proton.proton_ai import ai_require

from automacao.web import sessao as web
from automacao.web.login import PaginaDeLogin

log = logging.getLogger(__name__)

VERIFICACAO = "Tela de login"


def executar(parametros: dict) -> None:
    PaginaDeLogin().abrir()
    tela = web.print_da_tela("tela-de-login")

    resultado = ai_require(VERIFICACAO, files=[tela])
    log.info("%s: %s (%s de %s critérios)", VERIFICACAO, resultado.status, resultado.met, resultado.total)
