# Plano de rendimento paralelo 2027

Versão de 9 de dezembro de 2026. Meta aprovada: 5.000 a 20.000 € em 2027, com produtos digitais anónimos, custo zero à partida e lucros reinvestidos.

Duas apostas, com marcas separadas porque os públicos são diferentes:

| | Aposta 1: modelos de energia | Aposta 2: calculadora solar PT |
|---|---|---|
| Público | Analistas, consultores, estudantes de energia (mundo, em inglês) | Particulares em Portugal (em português) |
| Modelo de receita | Venda de ficheiros (pagamento único) | Afiliação e, mais tarde, contactos para instaladores |
| Papel no plano | Receita principal | Tráfego e receita secundária |
| Início | Março de 2027 | Maio de 2027 |

Regras fixas:
- Nada de trabalhos de grupo, enunciados ou materiais do Polimi. Tudo feito de raiz, com dados públicos.
- O +365 e a Mais não se misturam com isto, nem nos documentos nem nas contas.
- Custo zero até haver vendas. O primeiro dinheiro paga o domínio; o resto acumula.
- Janeiro e fevereiro: zero horas (exames).

---

## Aposta 1: modelos de energia

### Produto 1: Renewable Project Finance Model (PV e eólica onshore)

O mapa técnico atualizado (versão 1.0, mais profunda, com dados brutos e critérios de validação externos) está em `levelized-models/PROJECT_MAP.md` e substitui a descrição abaixo onde houver diferenças.

Ficheiro Excel (compatível com Google Sheets) mais um PDF de documentação.

Conteúdo:
1. Folha de inputs: potência, CAPEX e OPEX por componente, fator de capacidade ou produção P50 e P90, degradação, vida útil, inflação, tarifa ou PPA.
2. Produção anual com degradação e indisponibilidade.
3. Fluxos de caixa: receitas, OPEX, impostos, amortizações.
4. Dívida dimensionada por DSCR mínimo, com serviço da dívida.
5. Resultados: LCOE, VAL, TIR do projeto e TIR do capital próprio, payback.
6. Sensibilidades: tornado e tabela de dois fatores (CAPEX contra tarifa, por exemplo).
7. Documentação: cada fórmula explicada, com fontes dos valores por defeito (IRENA, NREL ATB).

Validação antes de vender: comparar resultados com o NREL SAM (gratuito) para 2 ou 3 casos e mostrar a comparação na página do produto. É a prova de qualidade que a maior parte dos templates à venda não tem.

Preços iniciais:
- Basic, 29 €: sem dívida, sem sensibilidades.
- Pro, 79 €: completo.
- Ajustar depois de 20 vendas, não antes.

Aviso obrigatório no ficheiro e na loja: modelo para fins educativos e de análise preliminar, não é aconselhamento de investimento.

### Produtos seguintes, um de cada vez e só se o primeiro vender
- Modelo de PV com baterias (off-grid e híbrido).
- Modelo de eólica offshore (flutuante e fixa).
- Versão Python do Produto 1 (notebook), alinhada com o programa de 52 semanas.
- Pacote com tudo, com desconto.

### Marca e loja
- Nome em inglês, sem o teu nome. Escolhida: Levelized Models. Antes de escolher, confirmar que o nome está livre (pesquisa simples na web e no registo de marcas da UE, EUIPO).
- Email novo e gratuito só para a marca.
- Loja numa plataforma que funciona como merchant of record, ou seja, trata do IVA de cada país e dos pagamentos: Lemon Squeezy ou Gumroad. Cobram uma percentagem por venda e não há custo fixo. Confirmar as taxas atuais quando abrires conta.
- Site simples no Cloudflare Pages (endereço gratuito .pages.dev até haver vendas) com:
  - página de cada produto;
  - calculadora de LCOE gratuita e simples, que atrai visitas e leva ao produto pago;
  - artigos curtos de SEO.

### Como chegam os compradores sem te expores
1. SEO: 10 a 20 artigos que respondem a pesquisas concretas ("how to calculate LCOE in Excel", "DSCR debt sizing solar", "P50 vs P90 energy yield"). A IA escreve o rascunho; tu confirmas que a parte técnica está certa, cerca de 15 minutos por artigo.
2. Montra da própria plataforma (Gumroad Discover) e marketplaces de modelos financeiros.
3. A calculadora gratuita.
4. Sem redes sociais pessoais. Se um dia quiseres, uma conta da marca no LinkedIn com publicações agendadas.

---

## Aposta 2: calculadora de autoconsumo solar em Portugal

### O que é
Site em português onde a pessoa põe a morada (ou o distrito), a fatura mensal e o tipo de telhado, e recebe:
- potência recomendada e produção anual estimada;
- poupança anual e tempo de retorno;
- comparação entre kit de varanda, sistema pequeno e sistema maior;
- explicação dos apoios e das regras em vigor, com links para as fontes oficiais.

### Como funciona tecnicamente (custo zero)
- Dados de radiação: API do PVGIS, da Comissão Europeia, gratuita e sem chave. Se o browser não a puder chamar diretamente, um Cloudflare Worker gratuito faz de intermediário.
- Preços de eletricidade e regras de autoconsumo: tabela que a IA atualiza e tu revês duas vezes por ano.
- Alojamento: Cloudflare Pages.
- É o mesmo tipo de trabalho do site do +365, mas num repositório e numa conta totalmente separados.

### Receita
1. Fase inicial: links de afiliação para kits solares de varanda e equipamento (programas de afiliados de lojas online). É a parte totalmente passiva.
2. Se o tráfego crescer (mais de 3.000 visitas por mês): acordo com 1 ou 2 instaladores ou com uma plataforma de comparação, pago por contacto. Isto pede um email ou uma chamada de negociação, uma vez.
3. Publicidade só no fim, se fizer sentido. Rende pouco e estraga a experiência.

Os links de afiliação têm de estar identificados como tal no site. Os dados pessoais dos visitantes (se pedires email) obrigam a política de privacidade conforme o RGPD.

### Conteúdo para tráfego
Artigos que respondem a pesquisas reais em Portugal: quanto custa um painel solar para casa, kits de varanda e o que diz a lei, quanto se poupa com autoconsumo, apoios do Fundo Ambiental. A IA escreve; tu confirmas os factos técnicos e legais.

---

## Calendário

Horas por semana entre parênteses. Se uma semana falhar, nada se perde: passa para a seguinte.

| Período | Aposta 1 | Aposta 2 |
|---|---|---|
| Dezembro e fevereiro | Nada | Nada |
| Março, semanas 1 e 2 (2 h) | Escolher nome, criar email e conta na loja | |
| Março, semanas 3 e 4 (3 h) | Estrutura do modelo: inputs, produção, fluxos de caixa | |
| Abril (3 h) | Dívida, resultados, sensibilidades; validação com o SAM | |
| Início de maio (2 h) | Documentação PDF, página do produto, lançamento | |
| Maio e junho (2 h) | 2 artigos de SEO por mês | Calculadora: versão 1 com o PVGIS |
| Julho (2 h) | Calculadora de LCOE gratuita | Artigos e links de afiliação; lançamento |
| Agosto (1 a 2 h) | Produto 2, só se o 1 tiver mais de 15 vendas | Ajustes pelo comportamento dos visitantes |
| Setembro em diante, durante a tese | Piloto automático: responder a clientes (rascunhos da IA), cerca de 30 min por semana | Atualizar preços e regras duas vezes por ano |

Total até ao lançamento das duas apostas: cerca de 35 a 45 horas, espalhadas por 5 meses.

---

## Quem faz o quê

| Tarefa | Claude Code ou IA | Tu |
|---|---|---|
| Estrutura e fórmulas do modelo | Propõe e escreve | Percebes cada fórmula e validas com o SAM |
| Código dos sites e da calculadora | Escreve | Revês, fazes commit e push |
| Artigos de SEO | Rascunho completo | Verificação técnica, 15 min por artigo |
| Respostas a clientes | Rascunhos | Aprovas e envias |
| Decisões de preço, nome, parcerias | Dá recomendação | Decides |
| Finanças e impostos | Organiza registos | Contabilista e Portal das Finanças |

---

## Parte legal e fiscal

- Antes da primeira venda: abrir atividade nas Finanças (categoria B, com o código de atividade adequado a venda de conteúdos digitais e serviços de informática). Fazer isto antes de a loja ficar ativa evita vendas sem enquadramento.
- IRS Jovem: deve isentar grande parte do rendimento nos primeiros anos. Segurança Social: isenção nos primeiros 12 meses de atividade. Confirmar ambos com um contabilista, numa consulta (cerca de 50 a 100 €, a pagar com as primeiras vendas, ou antes se preferires ter certezas).
- IVA: com uma plataforma merchant of record, quem vende ao cliente final é a plataforma; tu faturas à plataforma. O enquadramento exato (regime de isenção, operações com o estrangeiro) é a pergunta principal a fazer ao contabilista.
- Anonimato: perante o público, sim. Perante as Finanças e a plataforma de pagamentos, não, e é assim que deve ser.
- Tese e emprego: o que fizeres no laboratório da tese não entra nos produtos. Ao assinar contrato de trabalho, ler as cláusulas de exclusividade e de propriedade intelectual e declarar estes projetos.

---

## Indicadores para decidir

Rever no fim de agosto de 2027:
- Aposta 1: menos de 5 vendas em 3 meses significa problema de tráfego ou de produto. Fazer 5 artigos novos antes de mudar o produto.
- Aposta 2: menos de 500 visitas por mês ao fim de 3 meses significa que o SEO não está a funcionar. Rever os temas dos artigos.
- Se uma das apostas der claramente mais do que a outra, o tempo passa todo para essa.

## Próximo passo

Nada até março, a não ser escolher o nome da marca (5 minutos, quando te apetecer). Em março, a primeira sessão no Claude Code é: criar o repositório do modelo e montar a folha de inputs.
