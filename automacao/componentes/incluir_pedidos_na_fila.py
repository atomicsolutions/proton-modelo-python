"""
IncluirPedidosNaFila: lê a lista de pedidos e inclui cada um na fila de trabalho.

A referência do item é o número do pedido, única na fila: rodar de novo não duplica nada, e
os pedidos que já estavam lá aparecem em `out_ja_estavam`. Quem trata os itens é o
ConferirEnderecosDaFila, na mesma automação ou em outra, com um robô ou com vários.
"""

import csv
import logging
from pathlib import Path, PureWindowsPath

from proton import get_proton_queue

from automacao.apoio import config

log = logging.getLogger(__name__)


def executar(parametros: dict) -> dict:
    fila = get_proton_queue(id=int(parametros["in_id_da_fila"]))
    caminho = _arquivo_de_pedidos(parametros.get("in_arquivo_de_pedidos") or "pedidos.csv")

    with caminho.open(encoding="utf-8", newline="") as arquivo:
        pedidos = list(csv.DictReader(arquivo))

    resultado = fila.add_items([
        {
            "reference": pedido["pedido"],
            "values": {
                "cep": pedido["cep"],
                "documento": pedido["documento"],
                "valor": float(pedido["valor"]),
                "simular": pedido["simular"] or None,
            },
        }
        for pedido in pedidos
    ])
    ja_estavam = len(pedidos) - resultado.created
    log.info("%d pedidos lidos: %d entraram na fila e %d já estavam nela", len(pedidos), resultado.created, ja_estavam)

    return {"out_incluidos": str(resultado.created), "out_ja_estavam": str(ja_estavam)}


def _arquivo_de_pedidos(nome: str) -> Path:
    """O .csv de `cenarios/tabelas`. Só o nome do arquivo: caminho de outra pasta é recusado."""
    if PureWindowsPath(nome).name != nome or not nome.lower().endswith(".csv"):
        raise ValueError(f'"{nome}" não serve: informe só o nome de um .csv da pasta cenarios/tabelas')

    return config.PASTA_DE_CENARIOS / "tabelas" / nome
