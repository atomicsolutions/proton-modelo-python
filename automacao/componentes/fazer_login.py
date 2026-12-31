"""FazerLogin: abre a loja e entra com usuário e senha.

Branch temporário teste/ca-do-cliente (passo 7 da T5 do Proton Tunnel): antes do login,
confere o site interno atrás do túnel, com o certificado da CA de teste do cliente.
Não mesclar.
"""

import json
import logging
import platform
import ssl
import urllib.request

import requests

from automacao.web import sessao
from automacao.web.login import PaginaDeLogin
from automacao.web.produtos import PaginaDeProdutos

log = logging.getLogger(__name__)

SITE_INTERNO = "https://ca-teste.proton.interno/"
TITULO = "Proton CA de teste"


def _conferir_site_interno() -> None:
    resultados: dict[str, str] = {}

    try:
        pagina = sessao.pagina()
        pagina.goto(SITE_INTERNO)
        titulo = pagina.title()
        resultados["navegador"] = "ok" if titulo == TITULO else f"título inesperado: {titulo!r}"
    except Exception as erro:  # noqa: BLE001 - o teste junta todos os resultados
        resultados["navegador"] = f"erro: {str(erro).splitlines()[0]}"

    try:
        with urllib.request.urlopen(SITE_INTERNO, timeout=20, context=ssl.create_default_context()) as resposta:
            resultados["urllib"] = "ok" if TITULO in resposta.read().decode() else "corpo inesperado"
    except Exception as erro:  # noqa: BLE001
        resultados["urllib"] = f"erro: {erro}"

    # O requests no Windows fica fora do alcance (P3): só registra.
    try:
        resposta = requests.get(SITE_INTERNO, timeout=20)
        resultados["requests"] = "ok" if TITULO in resposta.text else "corpo inesperado"
    except Exception as erro:  # noqa: BLE001
        resultados["requests"] = f"erro: {erro}"

    log.info("CA do cliente (%s): %s", platform.system(), json.dumps(resultados, ensure_ascii=False))
    obrigatorios = ["navegador", "urllib"] + (["requests"] if platform.system() == "Linux" else [])
    falhas = {nome: resultados[nome] for nome in obrigatorios if resultados[nome] != "ok"}
    if falhas:
        raise AssertionError(f"Esperava o site interno confiável pela CA do cliente; veio: {falhas}")


def executar(parametros: dict) -> None:
    _conferir_site_interno()
    PaginaDeLogin().abrir().entrar(parametros["in_usuario"], parametros["in_senha"])
    PaginaDeProdutos().conferir_que_abriu()
    log.info("Login feito com %s", parametros["in_usuario"])
