"""Filtragem e pontuação de relevância das licitações."""

from __future__ import annotations

import unicodedata

from .modelos import Licitacao, PerfilEmpresa


def normalizar(texto: str) -> str:
    """Minúsculas e sem acentos, para comparar 'alimentação' com 'ALIMENTACAO'."""
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.lower().strip()


def pontuar(licitacao: Licitacao, perfil: PerfilEmpresa) -> int:
    """Pontua a relevância: cada palavra-chave encontrada vale 10 pontos.

    Bônus: +5 se for do mesmo município, +3 se for da mesma UF.
    Retorna 0 quando nenhuma palavra-chave aparece (não é do ramo).
    """
    texto = normalizar(f"{licitacao.objeto} {licitacao.orgao}")
    pontos = 0
    for palavra in perfil.palavras_chave:
        if normalizar(palavra) and normalizar(palavra) in texto:
            pontos += 10
    if pontos == 0:
        return 0
    if perfil.municipio and normalizar(perfil.municipio) == normalizar(licitacao.municipio):
        pontos += 5
    elif perfil.uf and perfil.uf.upper() == licitacao.uf.upper():
        pontos += 3
    return pontos


def filtrar(licitacoes: list[Licitacao], perfil: PerfilEmpresa) -> list[tuple[int, Licitacao]]:
    """Retorna [(pontos, licitação)] só do ramo, dentro do teto, ordenado."""
    resultado: list[tuple[int, Licitacao]] = []
    for licitacao in licitacoes:
        if (
            perfil.valor_maximo is not None
            and licitacao.valor_estimado is not None
            and licitacao.valor_estimado > perfil.valor_maximo
        ):
            continue
        pontos = pontuar(licitacao, perfil)
        if pontos > 0:
            resultado.append((pontos, licitacao))
    resultado.sort(key=lambda item: item[0], reverse=True)
    return resultado
