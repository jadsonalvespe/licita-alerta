"""Testes do LicitaAlerta (somente biblioteca padrão)."""

import unittest
from pathlib import Path

from licita_alerta.alerta import formatar_data, formatar_valor, gerar_alertas, resumir
from licita_alerta.filtro import filtrar, normalizar, pontuar
from licita_alerta.fontes import _converter_pncp, carregar_exemplo
from licita_alerta.modelos import Licitacao, PerfilEmpresa

RAIZ = Path(__file__).resolve().parent.parent


def licitacao(objeto="Merenda escolar", municipio="Petrolina", uf="PE", valor=100000.0):
    return Licitacao(
        objeto=objeto, orgao="Prefeitura", municipio=municipio, uf=uf, valor_estimado=valor
    )


class TestNormalizar(unittest.TestCase):
    def test_remove_acentos_e_caixa(self):
        self.assertEqual(normalizar("ALIMENTAÇÃO"), "alimentacao")
        self.assertEqual(normalizar("  Refeições "), "refeicoes")


class TestFiltro(unittest.TestCase):
    def setUp(self):
        self.perfil = PerfilEmpresa(
            palavras_chave=["merenda", "alimentos"],
            municipio="Petrolina",
            uf="PE",
            valor_maximo=200000,
        )

    def test_pontua_palavra_chave_e_municipio(self):
        self.assertEqual(pontuar(licitacao(), self.perfil), 15)  # 10 + 5 município

    def test_sem_palavra_chave_pontua_zero(self):
        self.assertEqual(pontuar(licitacao(objeto="Material de construção"), self.perfil), 0)

    def test_bonus_uf_quando_outro_municipio(self):
        outra = licitacao(municipio="Salgueiro")
        self.assertEqual(pontuar(outra, self.perfil), 13)  # 10 + 3 UF

    def test_filtrar_respeita_valor_maximo_e_ordena(self):
        cara = licitacao(objeto="Alimentos para merenda", valor=900000.0)
        barata = licitacao(objeto="Alimentos", municipio="Juazeiro", uf="BA", valor=50000.0)
        resultados = filtrar([cara, barata, licitacao()], self.perfil)
        objetos = [lic.objeto for _, lic in resultados]
        self.assertNotIn("Alimentos para merenda", objetos)  # acima do teto
        self.assertEqual(objetos[0], "Merenda escolar")  # maior relevância primeiro


class TestAlerta(unittest.TestCase):
    def test_formatar_valor(self):
        self.assertEqual(formatar_valor(185000.0), "R$ 185.000,00")
        self.assertEqual(formatar_valor(None), "valor não informado")

    def test_formatar_data(self):
        self.assertEqual(formatar_data("2027-01-15"), "15/01/2027")
        self.assertEqual(formatar_data(""), "prazo não informado")

    def test_resumo_linguagem_simples(self):
        texto = resumir(licitacao())
        self.assertIn("Quem está comprando: Prefeitura", texto)
        self.assertIn("R$ 100.000,00", texto)

    def test_sem_resultados(self):
        perfil = PerfilEmpresa(palavras_chave=["x"], nome="Empresa X")
        self.assertIn("Nenhuma licitação", gerar_alertas([], perfil))


class TestFontes(unittest.TestCase):
    def test_carrega_exemplos(self):
        licitacoes = carregar_exemplo(RAIZ / "examples" / "licitacoes-exemplo.json")
        self.assertGreaterEqual(len(licitacoes), 3)
        self.assertTrue(all("EXEMPLO" in lic.objeto for lic in licitacoes))

    def test_converte_item_pncp(self):
        item = {
            "objetoCompra": "Aquisição de merenda",
            "orgaoEntidade": {"razaoSocial": "Prefeitura X", "cnpj": "12345678000199"},
            "unidadeOrgao": {"municipioNome": "Petrolina", "ufSigla": "PE"},
            "valorTotalEstimado": 123456.78,
            "dataEncerramentoProposta": "2027-01-15T23:59:59",
            "anoCompra": 2026,
            "sequencialCompra": 42,
            "modalidadeNome": "Pregão Eletrônico",
        }
        lic = _converter_pncp(item)
        self.assertEqual(lic.orgao, "Prefeitura X")
        self.assertEqual(lic.prazo, "2027-01-15")
        self.assertEqual(lic.link, "https://pncp.gov.br/app/editais/12345678000199/2026/42")
        self.assertEqual(lic.fonte, "PNCP")


if __name__ == "__main__":
    unittest.main()
