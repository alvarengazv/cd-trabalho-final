# Dados locais: Strava × SSP

O projeto passou a autorizar extração de segmentos do Strava e das quatro planilhas
SSP fornecidas pelo usuário. Este arquivo descreve a organização, não certifica o
sucesso de uma coleta nem a cobertura das fontes. Para saber o que existe, executar
`python -m src.pipeline status` e conferir os manifestos da extração.

- `raw/ssp/`: cópias imutáveis das planilhas, com origem local, tamanho e SHA-256.
  O nome do arquivo não comprova cobertura anual ou licença.
- `raw/strava/`: respostas HTML/JSON realmente obtidas, com URL, instante UTC,
  status e hash. Preservar falhas como falhas, sem convertê-las em contadores zero.
- `raw/ibge/municipal_boundary/`: ZIP original da malha municipal IBGE 2022 e proveniência.
- `interim/geography/`: limite da capital em WGS84, sem simplificação adicional, e manifesto.
- `processed/ssp/`: JSONs das linhas SSP e manifestos por arquivo anual.
- `processed/strava/<snapshot>/`: segmentos, leaderboard e relatório de coleta;
  GeoJSON municipal apenas quando a geometria e o recorte forem verificados.
  Arquivos normalizados não significam base integrada, cruzamento ou modelagem.
- `reports/ssp_extraction_<ano>.json`: auditoria local das planilhas exportadas.

Os contadores Strava são acumulados até o snapshot; as planilhas SSP têm janela
nominal de 2022–2025. Não converter esses contadores em série mensal histórica.
Campos ausentes permanecem ausentes. Linhas SSP e entradas do leaderboard não
equivalem, respectivamente, a ocorrências únicas e a todas as tentativas.

Preservar os originais; registrar cobertura, acesso, licença/termos e SHA-256.
Os dados reais e as respostas individuais devem permanecer locais e fora do Git.
Não publicar nomes/perfis de atletas nem coordenadas de ocorrências individuais.
O [protocolo ativo](../docs/strava_ssp_protocol.md) descreve os limites de
interpretação; o [dicionário](../docs/data_dictionary.md) descreve as variáveis.
A organização da antiga proposta do Metrô foi preservada em
`docs/archive/metro_initial/data_readme.md`.