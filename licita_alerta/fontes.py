"""Fontes de licitações: arquivo JSON local ou API pública do PNCP."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .modelos import Licitacao

# API pública de consulta do Portal Nacional de Contratações Públicas.
PNCP_BASE = "https://pncp.gov.br/api/consulta/v1"


def carregar_exemplo(caminho: str | Path) -> list[Licitacao]:
    """Carrega licitações de um arquivo JSON (lista de objetos)."""
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    return [Licitacao.de_dict(item) for item in dados]


def _converter_pncp(item: dict) -> Licitacao:
    orgao = (item.get("orgaoEntidade") or {}).get("razaoSocial", "")
    unidade = item.get("unidadeOrgao") or {}
    cnpj = (item.get("orgaoEntidade") or {}).get("cnpj", "")
    ano = item.get("anoCompra", "")
    sequencial = item.get("sequencialCompra", "")
    link = ""
    if cnpj and ano and sequencial:
        link = f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{sequencial}"
    prazo = str(item.get("dataEncerramentoProposta") or "")[:10]
    return Licitacao(
        objeto=str(item.get("objetoCompra", "")).strip(),
        orgao=str(orgao).strip(),
        municipio=str(unidade.get("municipioNome", "")).strip(),
        uf=str(unidade.get("ufSigla", "")).strip().upper(),
        valor_estimado=item.get("valorTotalEstimado"),
        prazo=prazo,
        link=link,
        modalidade=str(item.get("modalidadeNome", "")).strip(),
        fonte="PNCP",
    )


def buscar_pncp(
    data_inicial: str,
    data_final: str,
    uf: str = "",
    pagina: int = 1,
    tamanho_pagina: int = 50,
    timeout: int = 20,
) -> list[Licitacao]:
    """Consulta contratações publicadas no PNCP no período (AAAAMMDD).

    Levanta RuntimeError com mensagem amigável se a rede/API falhar,
    para a CLI poder avisar sem mostrar traceback.
    """
    params = {
        "dataInicial": data_inicial,
        "dataFinal": data_final,
        "pagina": pagina,
        "tamanhoPagina": tamanho_pagina,
    }
    if uf:
        params["uf"] = uf.upper()
    url = f"{PNCP_BASE}/contratacoes/publicacao?{urllib.parse.urlencode(params)}"
    requisicao = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": "LicitaAlerta/0.1"}
    )
    try:
        with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as erro:
        raise RuntimeError(
            f"Não consegui consultar o PNCP agora ({erro}). "
            "Verifique sua internet ou use --exemplo para testar offline."
        ) from erro
    itens = dados.get("data") or []
    return [_converter_pncp(item) for item in itens]
