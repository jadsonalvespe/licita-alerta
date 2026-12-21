# 📋 LicitaAlerta

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Licença](https://img.shields.io/badge/licença-MIT-green)
![Dependências](https://img.shields.io/badge/dependências-zero-brightgreen)
![Status](https://img.shields.io/badge/status-MVP-orange)

**Pequena empresa não perde licitação por falta de preço. Perde porque nem ficou sabendo que ela existia.**

O LicitaAlerta monitora as licitações públicas brasileiras publicadas no [PNCP — Portal Nacional de Contratações Públicas](https://pncp.gov.br/) e avisa a pequena empresa quando abre uma licitação **do ramo dela**, com um resumo em **português simples**: o que estão comprando, quem está comprando, quanto vale, até quando dá para enviar proposta e o link do edital.

Sem juridiquês. Sem precisar garimpar portal. Sem mensalidade.

## O problema

Todo ano, prefeituras, câmaras e órgãos públicos compram bilhões de reais em merenda, material de construção, informática, limpeza, transporte e muito mais. A lei manda publicar tudo no PNCP — mas, na prática:

- o pequeno empresário não tem tempo de vigiar portal de licitação todo dia;
- o edital é escrito em linguagem técnica e difícil;
- quando ele descobre a oportunidade, o prazo já passou.

Resultado: quem ganha é quem já tem estrutura para monitorar — quase nunca a empresa da própria cidade.

## Como funciona

1. A empresa informa as **palavras-chave do ramo** (ex.: `merenda,alimentos`), sua **cidade/UF** e um **valor máximo** que consegue atender.
2. O LicitaAlerta busca as licitações recentes no PNCP (ou em arquivo local, para testes offline).
3. Cada licitação recebe uma **pontuação de relevância**: palavras-chave encontradas + bônus se for da mesma cidade ou UF.
4. As relevantes viram **alertas em linguagem simples**, prontos para ler no terminal, colar no WhatsApp ou mandar por e-mail.

## Instalação

Requer apenas **Python 3.10 ou mais novo**. Nenhuma dependência externa.

```bash
git clone https://github.com/jadsonaalvees/licita-alerta.git
cd licita-alerta
```

## Uso

### Testar offline (dados fictícios de exemplo)

```bash
python -m licita_alerta --exemplo \
  --empresa "Distribuidora Vale Alimentos ME" \
  --palavras merenda,alimentos,refeições \
  --municipio Petrolina --uf PE \
  --valor-maximo 200000
```

Saída:

```text
⚠️  Modo exemplo: licitações fictícias, só para demonstração.

🔔 2 licitação(ões) para Distribuidora Vale Alimentos ME (palavras-chave: merenda, alimentos, refeições):
[25 pts de relevância]
📋 [EXEMPLO FICTÍCIO] Fornecimento de alimentos e refeições prontas para eventos oficiais
   Quem está comprando: Fundação Municipal de Cultura de Exemplo (Petrolina - PE)
   Valor estimado: R$ 48.000,00
   Enviar proposta até: 08/01/2027
   Tipo de licitação: Pregão Eletrônico
   Edital completo: https://pncp.gov.br/

[15 pts de relevância]
📋 [EXEMPLO FICTÍCIO] Aquisição de gêneros alimentícios para merenda escolar da rede municipal
   Quem está comprando: Prefeitura Municipal de Exemplo do Vale (Petrolina - PE)
   Valor estimado: R$ 185.000,00
   Enviar proposta até: 15/01/2027
   Tipo de licitação: Pregão Eletrônico
   Edital completo: https://pncp.gov.br/
```

### Consultar licitações reais no PNCP

```bash
python -m licita_alerta \
  --empresa "Minha Empresa de Informática" \
  --palavras informatica,computadores \
  --municipio Petrolina --uf PE \
  --valor-maximo 200000 --dias 7
```

Sem `--exemplo`, a ferramenta consulta a API pública do PNCP dos últimos `--dias` dias (padrão: 7), filtrando pela UF informada. Se a rede ou a API falharem, ela avisa em linguagem simples em vez de mostrar erro técnico.

### Opções

| Opção | Descrição |
|---|---|
| `--palavras` | Palavras-chave do ramo, separadas por vírgula (**obrigatório**) |
| `--empresa` | Nome da empresa, usado no cabeçalho do alerta |
| `--municipio` | Município da empresa (bônus de relevância) |
| `--uf` | UF da empresa (filtra o PNCP e dá bônus de relevância) |
| `--valor-maximo` | Ignora licitações acima deste valor estimado |
| `--exemplo` | Usa as licitações fictícias de `examples/` (offline) |
| `--arquivo` | Usa um arquivo JSON próprio de licitações |
| `--dias` | Dias para trás na consulta ao PNCP (padrão: 7) |

## Estrutura do projeto

```text
licita-alerta/
├── licita_alerta/
│   ├── cli.py       # interface de linha de comando
│   ├── fontes.py    # arquivo JSON local + API pública do PNCP
│   ├── filtro.py    # palavras-chave, valor máximo e pontuação
│   ├── alerta.py    # resumo em português simples
│   └── modelos.py   # Licitacao e PerfilEmpresa
├── examples/        # licitações fictícias e perfil de empresa de exemplo
└── tests/           # testes automatizados (unittest)
```

## Testes

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] Alertas automáticos por WhatsApp e e-mail
- [ ] Cadastro de várias empresas com perfis salvos
- [ ] Resumo do edital com IA (documentos exigidos, prazos, pegadinhas)
- [ ] Filtro por modalidade e por tipo de empresa (ME/EPP, dispensa, etc.)
- [ ] Painel web simples para acompanhar oportunidades
- [ ] Histórico para não repetir alerta já enviado

## Como contribuir

Contribuições são bem-vindas — especialmente de quem vive a realidade da pequena empresa brasileira:

1. Faça um fork do projeto.
2. Crie uma branch: `git checkout -b minha-melhoria`.
3. Faça suas alterações e rode os testes.
4. Abra um pull request contando o que mudou e por quê.

Achou um bug ou tem uma ideia? Abra uma issue.

## English summary

**LicitaAlerta** is an open-source Python tool that monitors Brazilian public procurement notices published on the PNCP (National Public Procurement Portal) and alerts small businesses when a tender in their line of business opens — with a plain-language summary (what is being bought, who is buying, estimated value, deadline and link). It runs offline with sample data and can query the public PNCP API when online. Zero dependencies, MIT licensed.

## Autor

**Jadson Alves** — administrador, Petrolina/PE. Projeto nascido da observação de que a pequena empresa do interior perde oportunidade pública não por falta de capacidade, mas por falta de informação a tempo.

## Licença

[MIT](LICENSE) © 2026 Jadson Alves. Use, copie, modifique e compartilhe — só mantenha o aviso de copyright.
