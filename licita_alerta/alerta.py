"""Geração dos alertas em português simples."""

from __future__ import annotations

from .modelos import Licitacao, PerfilEmpresa


def formatar_valor(valor: float | None) -> str:
    if valor is None:
        return "valor não informado"
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def formatar_data(iso: str) -> str:
    partes = iso.split("-")
    if len(partes) == 3:
        return f"{partes[2]}/{partes[1]}/{partes[0]}"
    return iso or "prazo não informado"


def resumir(licitacao: Licitacao) -> str:
    """Resumo de uma licitação em linguagem simples, pronto para WhatsApp/e-mail."""
    local = " - ".join(p for p in [licitacao.municipio, licitacao.uf] if p)
    linhas = [
        f"📋 {licitacao.objeto}",
        f"   Quem está comprando: {licitacao.orgao}" + (f" ({local})" if local else ""),
        f"   Valor estimado: {formatar_valor(licitacao.valor_estimado)}",
        f"   Enviar proposta até: {formatar_data(licitacao.prazo)}",
    ]
    if licitacao.modalidade:
        linhas.append(f"   Tipo de licitação: {licitacao.modalidade}")
    if licitacao.link:
        linhas.append(f"   Edital completo: {licitacao.link}")
    return "\n".join(linhas)


def gerar_alertas(
    resultados: list[tuple[int, Licitacao]], perfil: PerfilEmpresa
) -> str:
    if not resultados:
        return (
            f"Nenhuma licitação do ramo de {perfil.nome} encontrada neste período. "
            "Tente ampliar as palavras-chave ou o valor máximo."
        )
    cabecalho = (
        f"🔔 {len(resultados)} licitação(ões) para {perfil.nome} "
        f"(palavras-chave: {', '.join(perfil.palavras_chave)}):\n"
    )
    blocos = [
        f"[{pontos} pts de relevância]\n{resumir(licitacao)}"
        for pontos, licitacao in resultados
    ]
    return cabecalho + "\n\n".join(blocos)
