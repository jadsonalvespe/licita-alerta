"""Modelos de dados do LicitaAlerta."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Licitacao:
    """Uma licitação pública normalizada, venha ela do PNCP ou de exemplo."""

    objeto: str
    orgao: str
    municipio: str = ""
    uf: str = ""
    valor_estimado: float | None = None
    prazo: str = ""  # data limite para propostas (AAAA-MM-DD), se conhecida
    link: str = ""
    modalidade: str = ""
    fonte: str = "exemplo"

    @classmethod
    def de_dict(cls, dados: dict) -> "Licitacao":
        return cls(
            objeto=str(dados.get("objeto", "")).strip(),
            orgao=str(dados.get("orgao", "")).strip(),
            municipio=str(dados.get("municipio", "")).strip(),
            uf=str(dados.get("uf", "")).strip().upper(),
            valor_estimado=dados.get("valor_estimado"),
            prazo=str(dados.get("prazo", "")).strip(),
            link=str(dados.get("link", "")).strip(),
            modalidade=str(dados.get("modalidade", "")).strip(),
            fonte=str(dados.get("fonte", "exemplo")).strip(),
        )


@dataclass
class PerfilEmpresa:
    """O que a empresa procura: ramo (palavras-chave), região e teto de valor."""

    palavras_chave: list[str]
    municipio: str = ""
    uf: str = ""
    valor_maximo: float | None = None
    nome: str = field(default="Minha empresa")
