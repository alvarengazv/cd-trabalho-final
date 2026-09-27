# Coleta automática de IDs de segmentos — São Paulo

O arquivo `coletar_segmentos_sp.js` percorre a busca paginada do Strava de
**Corrida** e **Ciclismo**, sem abrir cada segmento. Salva apenas resultados cujo
campo **Local** seja exatamente `São Paulo` (não `Campinas, São Paulo`, por
exemplo), elimina IDs repetidos e baixa um CSV.

## Executar na aba em que você já usa o Strava

1. Entre normalmente em sua conta no seu navegador habitual e abra
   <https://www.strava.com/segments/search?filter_type=Run&keywords=Sao+Paulo>.
2. Abra `coletar_segmentos_sp.js` nesta pasta, copie todo o conteúdo e cole em
   uma **Snippet** do DevTools do mesmo navegador (F12 → Sources/Fontes →
   Snippets/Trechos → New snippet). Execute a snippet com Ctrl+Enter. Você
   também pode usar o Console, se seu navegador permitir colar scripts.
3. Deixe a aba aberta. A saída do Console mostra a página atual e o total.
   No fim, o navegador baixa `segmentos_sao_paulo.csv` na pasta de downloads.

O CSV contém `id`, `nome`, `local`, `esporte`, `pagina` e `url`. O script usa a
sessão já ativa dessa aba, sem pedir token de API, senha ou cookies. Não execute
scripts que você não tenha lido ou compreendido.

O progresso é salvo no `localStorage` do site a cada página. Se a aba fechar,
execute a mesma snippet novamente para continuar. Para pausar com segurança,
digite `stravaSegmentosSP.pause()` no Console; ela terminará a página atual.
Para baixar o que já foi coletado antes do fim, use
`stravaSegmentosSP.downloadPartial()`. Uma nova execução depois de concluída
baixa novamente o CSV final.

Há pausa de 2 segundos entre páginas. Se houver erro de rede, login ou mudança
de layout, o script para, baixa o CSV parcial (se houver dados) e **não** marca
a coleta como concluída. Não usa `/segments/explore`.

## Alcance dos dados

O CSV reúne os resultados que a **busca textual por `Sao Paulo`** devolver e
que tiverem `Local = São Paulo`. Isso não garante todos os segmentos fisicamente
localizados no município: alguns podem não aparecer nessa busca ou estar
classificados com outro texto em Local. A coleta da busca precisa ser executada
na sessão autenticada; não foi possível validá-la ao vivo de fora dessa sessão.

## Próxima etapa: detalhes e atletas

Para usar o Chrome onde você já está logado, siga
[README-chrome-logado.md](README-chrome-logado.md). O fluxo usa o CSV inteiro
e salva o progresso por segmento. A alternativa com perfil separado está em
[README-coleta-autenticada.md](README-coleta-autenticada.md).
