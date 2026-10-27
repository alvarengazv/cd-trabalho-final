# Dados locais preservados

- `raw`: originais SSP, respostas e capturas anteriores do Strava, malha IBGE e proveniência. Não editar nem apagar originais.
- `interim/geography`: limite municipal usado pelo piloto e manifesto.
- `processed/ssp`: extrações 2022–2025, manifestos e auditorias. O MVP usa fatos de 2025 presentes no arquivo nominal de 2025.
- `processed/strava/piloto_api_2026-09-27.json`: inventário de segmentos, indicadores 60/40, agregados, imagens de calor e auditoria do MVP.
- `scraped/segmentos_sao_paulo.csv`: 5.036 candidatos da busca Run/Ride, sem garantia de censo ou validação municipal pela geometria.
- `local` e capturas históricas: estado local de trabalhos anteriores, preservado na limpeza; não necessário para abrir o MVP.

Arquivos reais ficam fora do Git. Microdados, identificadores e perfis individuais não entram nos documentos ou HTML. A chave BO é candidata, a proveniência exata e a licença SSP exigem confirmação, e o snapshot Strava não representa exposição mensal em 2025. Tutoriais no README da raiz.
