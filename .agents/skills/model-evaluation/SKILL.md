---
name: model-evaluation
description: Avaliar modelos temporais de crimes no painel de estações.
---

# model-evaluation

Divida pelo ano do alvo: 2022–2023 treino, 2024 validação, 2025 teste. Alvo é t+1; atributos disponíveis até origem t e conforme atraso de publicação. Regularize calendário antes de lags. Ajuste transformações só no treino. Compare baseline persistente e modelos com/sem mobilidade na mesma amostra. Reporte MAE, RMSE, desvio de Poisson e R² auxiliar. Controles invariantes não são identificados junto a FE de estação. Não interpretar Granger como causalidade.
