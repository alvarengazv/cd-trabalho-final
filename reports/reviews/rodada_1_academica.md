# Rodada 1 — avaliação acadêmica e metodológica independente

**Nota: 9,1/10.** Avaliação em 20/09/2026 pelo agente fontes, em tarefa delegada. Parecer sobre o conteúdo de `reports/pre_projeto.md` disponibilizado nesta rodada; nenhum conteúdo do pré-projeto foi alterado pelo avaliador.

## Escopo e evidências

Foram lidos o pré-projeto, `AGENTS.md`, o planejamento atualizado fornecido no texto colado e o catálogo de fontes/referências verificado anteriormente. Esta nota não certifica diagramação, PDF, slides ou instalação de dependências: a geração desses itens ainda estava em curso. As referências estavam sendo incorporadas pelo autor principal; a ausência momentânea da bibliografia completa no Markdown não foi usada como penalidade definitiva. A rubrica de `Pr_Projeto.pdf` foi transmitida pelo agente principal após sua leitura: introdução, descrição do problema, objetivos, metodologia com extração/tratamento/tipos/visualização/ML, repositório, conclusão/pretensões, texto e slides de 10–15 minutos. Os componentes textuais estão presentes. A apresentação e sua duração serão conferidas nas rodadas seguintes.

## Por que recebeu essa nota

A proposta preserva o desenho atualizado: Metrô substitui Strava, estação/complexo por mês, 2022–2025, raio principal de 500 m e sensibilidade de 800 m, atribuição única ao complexo mais próximo, CRS métrico e validação CET condicional. A redação diferencia circulação aproximada de pedestres observados e resultados esperados de resultados já obtidos.

A metodologia é excepcionalmente explícita para um pré-projeto sobre riscos de duplicação, cobertura, datas, zeros, transferências e população estática. Também resolve problemas importantes: efeitos fixos não estimam simultaneamente os efeitos de controles invariantes; a separação cronológica segue o mês alvo; atrasos de publicação e OSM retrospectivo são discutidos; o baseline e métricas são claros. O fluxo futuro está completo, enquanto o escopo imediato permanece restrito à preparação.

A nota não é 10 porque duas perguntas prometidas ainda precisam de operacionalização mais direta e porque o universo criminal principal merece uma regra de fallback verificável.

## Melhorias concretas

1. **Informação incremental da mobilidade — prioridade média.** H3 e a pergunta secundária prometem verificar se o histórico de mobilidade acrescenta informação. Superar o baseline do último mês com um modelo que reúne todos os atributos não isola esse acréscimo. Acrescentar uma comparação de ablação: mesmo algoritmo, partições, protocolo de seleção e conjunto de observações, uma versão sem entradas/defasagens de mobilidade e outra com elas. Reportar a diferença de métricas no teste, sem exigir ganho.
2. **Direção crimes → mobilidade — prioridade média.** A pergunta e H3 são bidirecionais, porém o modelo operacional detalhado tem crime como desfecho. Explicitar uma especificação complementar com entradas (ou log1p das entradas) como resposta, histórico próprio e crimes defasados, efeitos de estação/calendário e diagnósticos. Distinguir esse exame associativo da tarefa obrigatória de ML, cujo alvo continua crime no próximo mês.
3. **Universo de dados criminais — prioridade média.** O portal oficial consultado documenta com clareza celular, veículos e categorias violentas selecionadas; não foi demonstrada nesta etapa a disponibilidade de todos os furtos, roubos e lesões dolosas propostos. Acrescentar uma regra: se só houver recortes temáticos utilizáveis, renomear as categorias e `crime_total` para refletir exatamente o universo observado; não afirmar cobertura geral nem usar a ausência de arquivo como ausência do crime. O texto já contém cautelas, mas falta converter isso numa decisão operacional de escopo.
4. **Referências no próprio entregável — fechamento editorial.** Inserir citações autor-data nas justificativas teóricas e metodológicas e bibliografia autocontida no pré-projeto final. O leitor do PDF deve conseguir identificar a sustentação sem precisar abrir arquivos do repositório. Verificar também a referência de Jacobs, mencionada no texto, ou reescrever o trecho com sustentação bibliográfica confirmada.

## Resultado da rodada

Aprovação do conteúdo com aperfeiçoamentos recomendados. A nota supera 9, mas as melhorias acima devem ser verificadas novamente nas rodadas 2 e 3. Não foram executadas análises empíricas nem atribuída nota a resultados ainda inexistentes.

