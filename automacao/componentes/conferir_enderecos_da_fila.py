"""
ConferirEnderecosDaFila: trata os pedidos da fila de trabalho, um por vez, até ela acabar.

Para cada pedido, consulta o CEP no ViaCEP e conclui o item com o endereço. O CEP que não
existe é falha de negócio: não adianta tentar de novo. Qualquer outro erro é falha de
aplicação, e o Proton devolve o item para uma nova tentativa. Nos dois casos o robô segue
para o próximo. Vários robôs podem rodar juntos: cada pedido vai para um só.

A coluna `simular` existe para validar a fila, e só vale com `in_simular_falhas` = `sim`. Sem
isso, o robô a ignora:
- `erro`: a primeira tentativa falha, e a segunda passa;
- `queda`: na primeira tentativa, o robô cai no meio do item, que volta para a fila;
- `queda_apos_confirmar`: o robô cai depois da etapa que não pode ser repetida, e o item
  espera uma pessoa.
"""

import logging
import os
import re
import sys
import time

from proton import ProtonBusinessError, get_proton_queue

from automacao.api import sessao as api
from automacao.apoio import config

log = logging.getLogger(__name__)


def executar(parametros: dict) -> dict:
    fila = get_proton_queue(id=int(parametros["in_id_da_fila"]))
    pausa = float(parametros.get("in_pausa_ms") or 0) / 1000
    simula = (parametros.get("in_simular_falhas") or "").strip().lower() == "sim"
    tratados = []

    for item in fila.items():
        with item:
            log.info("Pedido %s, tentativa %d", item.reference, item.attempt)
            simular = (item.get("simular") or "") if simula else ""
            time.sleep(pausa)

            if simular == "erro" and item.attempt == 1:
                raise RuntimeError("Falha simulada: o sistema não respondeu na primeira tentativa")
            if simular == "queda" and item.attempt == 1:
                _cair()

            endereco = _consultar(item["cep"])
            item.start_irreversible_step()

            if simular == "queda_apos_confirmar":
                _cair()

            item.complete({
                "logradouro": endereco["logradouro"],
                "cidade": endereco["localidade"],
                "uf": endereco["uf"],
            })
            tratados.append(item.reference)

    api.evidencia("ultima-consulta")
    log.info("Este robô concluiu %d pedidos: %s", len(tratados), ", ".join(tratados))
    log.info("A fila parou de entregar itens por: %s", fila.empty)

    return {"out_concluidos": str(len(tratados)), "out_motivo_do_fim": fila.empty.reason}


def _consultar(cep: str) -> dict:
    digitos = re.sub(r"\D", "", cep)

    if len(digitos) != 8:
        raise ProtonBusinessError(f"O CEP {cep} não tem 8 dígitos")

    resposta = api.cliente().get(f"{config.URL_DA_API_DE_CEP}/{digitos}/json/", timeout=config.TIMEOUT_DA_API_S)
    resposta.raise_for_status()
    endereco = resposta.json()

    if endereco.get("erro"):
        raise ProtonBusinessError(f"O CEP {cep} não existe")

    return endereco


def _cair() -> None:
    """O processo morre na hora, sem avisar ninguém, como numa queda de energia."""
    log.warning("Queda simulada: o robô vai cair agora")
    sys.stdout.flush()
    os._exit(1)
