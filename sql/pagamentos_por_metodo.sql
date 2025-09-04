
-- Métricas agregadas por método de pagamento (sem window function)
WITH base AS (
  SELECT forma_pagamento, valor, parcelas
  FROM vendas
),
agg AS (
  SELECT
    forma_pagamento,
    COUNT(*)                         AS qtd_vendas,
    ROUND(SUM(valor), 2)             AS total_gasto,
    ROUND(AVG(valor), 2)             AS ticket_medio,
    ROUND(AVG(CASE WHEN forma_pagamento = 'credito' THEN parcelas END), 2)
                                      AS media_parcelas_credito
  FROM base
  GROUP BY forma_pagamento
),
tot AS (
  SELECT SUM(total_gasto) AS total_faturamento FROM agg
)
SELECT
  a.forma_pagamento,
  a.qtd_vendas,
  a.total_gasto,
  a.ticket_medio,
  ROUND(100 * a.total_gasto / t.total_faturamento, 2) AS perc_faturamento,
  a.media_parcelas_credito
FROM agg a
CROSS JOIN tot t
ORDER BY a.total_gasto DESC;
