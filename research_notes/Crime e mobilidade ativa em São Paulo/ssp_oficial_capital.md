# Tabela oficial SSP-SP — município de São Paulo, 2022 a set/2026 (fonte primária)

**Fonte:** API pública que alimenta a página oficial "Números sem Mistério → Dados Mensais" (<https://www.ssp.sp.gov.br/estatistica/dados-mensais>).

- **Requisição:** `GET https://www.ssp.sp.gov.br/v1/OcorrenciasMensais/RecuperaDadosMensaisAgrupados?ano={ano}&grupoDelito=6&tipoGrupo=MUNICÍPIO&idGrupo=565`. O `idMunicipio` 565 é "São Paulo", conforme `v1/Municipios/RecuperaMunicipios`.
- **Acesso:** 23/11/2026, pelo navegador, com a mesma chamada que a página faz ao selecionar o município.
- **Unidade e critério:** ocorrências (ou vítimas, quando indicado) da estatística oficial da Resolução SSP 160/2001. A contagem é mensal e, pela regra da SSP, segue o mês de registro, com fechamento no dia 10 do mês seguinte.
- **Campos:** `total` = ano completo; `jan–set` = soma de janeiro a setembro. Em 2026, o portal publica até setembro.

| Indicador oficial (capital) | 2022 | 2023 | 2024 | 2025 | 2026 (jan–set) | jan–set 2025 |
|---|---|---|---|---|---|---|
| Homicídio doloso (ocorrências) | 560 | 481 | 481 | 501 | 339 | 376 |
| Vítimas de homicídio doloso | 583 | 516 | 498 | 530 | 354 | 402 |
| Tentativa de homicídio | 633 | 671 | 639 | 760 | 529 | 589 |
| Latrocínio (ocorrências) | 63 | 43 | 52 | 39 | 23 | 28 |
| Vítimas de latrocínio | 63 | 43 | 53 | 39 | 23 | 28 |
| Lesão corporal dolosa | 30.697 | 35.183 | 36.408 | 39.900 | 32.676 | 29.332 |
| Total de estupro (estupro + vulnerável) | 2.662 | 3.041 | 3.012 | 2.934 | 2.458 | 2.204 |
| Estupro | 683 | 751 | 781 | 744 | 598 | 572 |
| Estupro de vulnerável | 1.979 | 2.290 | 2.231 | 2.190 | 1.860 | 1.632 |
| Roubo – outros | 139.853 | 130.499 | 112.914 | 96.638 | 63.401 | 74.887 |
| Roubo de veículo | 16.481 | 14.983 | 12.559 | 9.921 | 5.125 | 7.650 |
| Furto – outros | 235.449 | 250.825 | 241.369 | 250.168 | 178.022 | 188.976 |
| Furto de veículo | 41.612 | 40.519 | 42.384 | 38.650 | 27.799 | 29.595 |

## Leituras que esta tabela resolve

- **Roubo:** a série oficial "roubo – outros" de 2025 é **96.638**. O número de 98.358 que circulou inclui roubo a banco e de carga. A variação jan–set 2025→2026 é **−15,3%**.
- **Furto:** cai em 2024 (−3,8%), sobe em 2025 (+3,6%) e cai em jan–set 2026 (−5,8%; 178.022 contra 188.976). Os 178.022 que antes estavam "não confirmados" agora estão confirmados em fonte oficial.
- **Homicídio:** 2025 tem 501 ocorrências e 530 vítimas, alta de 4,2% e 6,4% sobre 2024. Em jan–set 2026 caem 9,8% (ocorrências) e 11,9% (vítimas).
- **Latrocínio:** o ano de 2024 tem 52 ocorrências e 53 vítimas. Os "31" divulgados correspondem ao acumulado de janeiro a julho (soma jan–jul de 2024 nesta tabela: 31), o que confirma a leitura corrigida do relatório. Em 2025 foram 39 (−25%).
- **Estupro:** jan–set 2026 = 2.458 contra 2.204 (+11,5%), confirmado oficialmente para a capital, somando estupro e estupro de vulnerável.

## Confronto com as contagens do projeto (BOs candidatos, por data do fato)

| Indicador | Projeto | Oficial | Projeto ÷ oficial |
|---|---|---|---|
| Roubo – outros 2023 / 2024 / 2025 | 129.895 / 112.638 / 96.146 | 130.499 / 112.914 / 96.638 | 0,995 / 0,998 / 0,995 |
| Roubo – outros jan–set 2026 | 62.420 | 63.401 | 0,985 |
| Furto – outros 2023 / 2024 / 2025 | 250.318 / 240.650 / 248.794 | 250.825 / 241.369 / 250.168 | 0,998 / 0,997 / 0,995 |
| Homicídio doloso 2024 / 2025 (BOs com a natureza) | 470 / 490 | 481 / 501 ocorrências | 0,98 / 0,98 |
| Latrocínio 2024 | 51 | 52 ocorrências / 53 vítimas | 0,98 |
| Estupro + vulnerável, jan–set 2025→2026, **por data do fato** | 1.965 → 2.041 (+3,9%) | 2.204 → 2.458 (+11,5%) | — |
| Idem, **por data de registro** (BO único com natureza "estupro") | 2.191 → 2.436 (+11,2%) | 2.204 → 2.458 (+11,5%) | 0,99 |

**Leitura:** as contagens do projeto, feitas sobre os microdados, ficam entre 98% e 99,8% da estatística oficial nos totais anuais de roubo, furto, homicídio e latrocínio, com as mesmas tendências. Nos períodos recentes, pela data do fato, ficam abaixo (furto jan–set 2026: 0,97; estupro: 0,83), porque fatos recentes ainda não foram registrados. Em 2022 não há data de registro para parte de homicídio e latrocínio, então o teste por registro não se aplica a eles. A diferença residual é coerente com a regra de BO complementar e com a hierarquia de um grupo por BO. A divergência do estupro era só de **critério de data**. A estatística oficial conta pelo mês de registro, e crimes sexuais têm registro tardio frequente. Contando pela data de registro, o projeto reproduz a alta oficial (+11,2% contra +11,5%). Pela data do fato, a alta é menor (+3,9%), porque parte dos fatos de 2026 ainda não foi registrada e parte dos registros de 2026 se refere a fatos antigos. Isso deve constar de qualquer comparação temporal de crimes sexuais.

A coincidência não é validação independente, porque as duas contagens vêm dos mesmos registros da SSP. Ela mostra que o processamento do projeto (chave de BO, recorte municipal, taxonomia) não introduz distorções relevantes.

## Teste do critério de data (adicionado após a rodada 2)

Contando BOs únicos por natureza pela **data de registro** (`DATA_REGISTRO`), e não pela data do fato:

| Natureza | Projeto, jan–set 2025 por registro | Oficial jan–set 2025 | Projeto, jan–set 2026 por registro | Oficial jan–set 2026 |
|---|---|---|---|---|
| Roubo – outros | 74.887 | 74.887 | 63.401 | 63.401 |
| Furto – outros | 188.907 | 188.976 | 177.926 | 178.022 |
| Estupro + estupro de vulnerável | 2.191 | 2.204 | 2.436 | 2.458 |

**Conclusões:**
- **Critério da estatística oficial:** ela conta pela **data (mês) de registro**. Com esse critério, os microdados reproduzem o roubo exatamente e o furto e o estupro a menos de 1%.
- **Contagem pela data do fato:** as razões mais baixas que o projeto apresenta nesse critério (ex.: 0,970 no furto jan–set 2026) vêm da escolha de data, não de perda no processamento.
- **Arquivamento:** as respostas JSON da API oficial de 2019 a 2026 estão em `data/raw/ssp_oficial/`, com SHA-256 em `MANIFESTO.json`. A pasta é local e fica fora do Git.
