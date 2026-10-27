# Busca ampliada de segmentos — Local igual a São Paulo

O coletor `coletar_segmentos_sp.js` pesquisa corrida e ciclismo com vários nomes,
mas salva somente resultados cujo campo Local seja exatamente `São Paulo`.
`Centro Histórico de São Paulo`, `Jardim Paulista`, locais vazios e
`Campinas, São Paulo` são descartados. Não acrescenta segmentos pelo campo
`city` da API nem usa coordenadas como alternativa a esse filtro.

## Executar

1. Entre no Strava pelo navegador habitual e abra
   <https://www.strava.com/segments/search?filter_type=Run&keywords=Sao+Paulo>.
   Deixe os controles de esporte e terreno visíveis na página.
2. Copie todo o arquivo `coletar_segmentos_sp.js` para DevTools → Sources →
   Snippets e execute com Ctrl+Enter.
3. Acompanhe o Console. No fim do plano, será baixado
   `segmentos_sao_paulo_busca_ampliada.csv`. O cabeçalho é
   `id,nome,local,modalidade,link`, com uma linha por ID.

O plano padrão pesquisa os [96 distritos da capital](https://legislacao.prefeitura.sp.gov.br/lei-11220-de-20-de-maio-de-1992/consolidado),
nomes de parques, vias e alguns segmentos conhecidos, além de São Paulo.
Os nomes são termos de busca; não são valores adicionais permitidos para Local.
As únicas modalidades pesquisáveis configuradas são Run/Ride. A modalidade
registrada corresponde ao filtro da busca, e poderá ser conferida nos detalhes
do segmento posteriormente.

Há pausa de dois segundos entre páginas. O coletor usa a sessão da aba,
sem token de API, senha ou leitura de cookies. Não roda automaticamente a partir
do Python ou deste repositório.

## Pausar, retomar e reunir os CSVs

O progresso fica no IndexedDB do domínio Strava, evitando o limite menor de
armazenamento do localStorage. O armazenamento é local ao navegador e perfil;
o CSV baixado continua sendo a cópia que você pode guardar no projeto.

```javascript
stravaSegmentosSP.status()
stravaSegmentosSP.pause()
await stravaSegmentosSP.done
stravaSegmentosSP.downloadPartial()
stravaSegmentosSP.resume()
```

Após pausar, importe o CSV já consolidado ou um dos anteriores:

```javascript
stravaSegmentosSP.importCsv()
```

Esse comando abre o seletor de arquivo. Aceita os cabeçalhos novos
`modalidade/link` e os anteriores `esporte/url`; o separador deve ser vírgula.
Somente linhas com Local igual a São Paulo são importadas. IDs repetidos não
geram novas linhas. Depois de importar, retome e exporte normalmente.

Se fechar a aba, abra a pesquisa e execute novamente a mesma Snippet para
continuar. Mantenha a mesma configuração: mudanças de palavras, filtros ou
pausa abrem outro plano salvo; importe o CSV anterior para reunir os resultados.
O progresso dos coletores antigos em localStorage não é sobrescrito.

## Mais palavras e filtros

Para testar primeiro uma lista curta, execute esta configuração antes da Snippet:

```javascript
window.stravaSegmentosSPConfig = {
  keywords: ["São Paulo", "Paulista", "Ibirapuera", "Viaduto do Chá"],
  sports: ["Run", "Ride"],
  delayMs: 2000,
  maxPagesPerJob: 334
};
```

Você pode substituir a lista por nomes de bairros, ruas, parques e dos próprios
segmentos, com variações de grafia. O filtro Local = São Paulo permanece obrigatório.
Não é necessário executar cada palavra com todas as categorias desde o início:
a primeira busca usa todas. Se atingir o limite observado de páginas ou repetir
uma página, o coletor registra a limitação e acrescenta buscas separadas por
categoria de subida. Se uma categoria também ficar limitada, acrescenta os
filtros de terreno encontrados nos controles/links da página.

Os valores de terreno são lidos da página, sem inventar parâmetros para
Plano/Montanhoso/Íngreme. Se os controles não forem encontrados, o Console
avisa. As buscas adicionais entram no fim da fila.

```javascript
stravaSegmentosSP.limitedSearches()
```

Erros HTTP, perda de login ou mudança de layout interrompem a coleta; ela não
é declarada concluída. O parcial é baixado quando existem resultados.

## Cobertura e próximo passo

Finalizar o plano significa percorrer as pesquisas programadas, não encontrar
todos os segmentos com Local igual a São Paulo. O limite de 334 páginas é uma
observação do usuário, não uma garantia da documentação. Dividir por nomes e
filtros pode ampliar a lista, mas segmentos com nomes pouco informativos ainda
podem ficar de fora.

O CSV consolidado em `data/scraped/segmentos_sao_paulo_ids_unicos.csv` reúne
5.042 IDs dos três arquivos originais, com os cinco campos pedidos. Ele não foi
completado com respostas do piloto, porque `city` da API não comprova o texto
do campo Local exibido pelo site.

A API `/segments/explore` pode complementar a descoberta com pequenos
retângulos, se a aplicação tiver o acesso exigido. Retorna até dez segmentos
por consulta e oferece os filtros running/riding, sem paginação documentada.
Mesmo retângulos menores não comprovam cobertura completa. O teste desta sessão
retornou HTTP 401; a etapa atual utiliza o site.

Os detalhes de IDs conhecidos podem ser consultados pelo cliente oficial em
`src/ingest/strava_api.py`. O [README principal](../../README.md#coletar-os-segmentos-de-teste-pela-api-oficial)
explica o uso. Não foi iniciada uma coleta ampla de detalhes nesta atualização.

O coletor foi validado com páginas simuladas para filtro Local, duplicatas,
páginas repetidas, limites, filtros adicionais, importação e retomada. A execução
na sessão autenticada e a aceitação efetiva dos filtros pelo Strava precisam ser
conferidas no Console.
