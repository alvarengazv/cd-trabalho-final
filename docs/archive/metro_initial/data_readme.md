# Dados (nenhuma coleta executada)

- `raw/<fonte>/`: originais imutáveis, acompanhados futuramente de URL, instante UTC,
  licença/termos, tamanho, SHA-256 e versão da fonte. Nunca sobrescrever uma coleta.
- `interim/`: limpeza, cobertura, deduplicação e camadas em CRS métrico.
- `processed/`: painel `station_month.parquet` principal (500 m), painel de
  sensibilidade (800 m) e tabela de cobertura; ainda inexistentes.

Não há observações artificiais nem dados pessoais neste scaffolding. Dados de
ocorrências individuais não devem integrar os artefatos públicos. Para divulgação,
produzir agregações, conferir licenças e registrar regras de supressão aplicáveis.
Os marcadores vazios preservam as pastas; o `.gitignore` exclui futuros dados reais.
