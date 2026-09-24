# Limite municipal utilizado na coleta

Foi obtida a malha municipal **original do IBGE de 2022**, UF São Paulo,
[SP_Municipios_2022.zip](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/SP/SP_Municipios_2022.zip).
O ZIP permanece preservado em `data/raw/ibge/municipal_boundary/20260924T012402Z/`,
com o Leia_me e a proveniência de acesso, URL, SHA-256, tamanho e condições conhecidas.
Não foi usada a API de malhas simplificadas.

Das 645 feições da UF, foi selecionado exclusivamente `CD_MUN = 3550308`.
O polígono é válido e foi convertido de SIRGAS 2000 (EPSG:4674) para WGS84
(EPSG:4326), sem simplificação adicional, preservando 15.298 coordenadas.
A saída está em `data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson`.
Seu manifesto adjacente registra a operação, versões, hashes e validação.
A área calculada em EPSG:31983 foi 1.521,05 km²; isso não substitui a área oficial.

SHA-256 da saída:
`6f59f260b586ba777cfde8d60db75f0f87b2f87b198192670c87648c0e9f80f8`.

O IBGE descreve essa malha como representação aproximada para fins estatísticos,
não demarcação cadastral/legal da divisão municipal. A fonte é oficial, mas
segmentos próximos à divisa requerem essa ressalva. Não se presume que o limite
permaneceu inalterado ao longo de 2022–2025. Consulte o
[Leia_me](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/Leia_me.pdf).
O diretório declara acesso público; uma licença nominal de redistribuição não
foi identificada no material inspecionado e não é inventada na proveniência.

Para importar uma captura Strava, passar:

```text
--municipality-geojson data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson
```

O coletor verifica se a linha inteira está coberta pelo polígono. Segmentos que
atravessam a divisa ficam sinalizados. Não redistribuir seus contadores pela
fração do comprimento contida no município. Nenhum cruzamento criminal foi
executado para adquirir ou validar essa malha.