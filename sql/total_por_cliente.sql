-- Resumo por cliente com sinais relevantes para banco
SELECT
  c.cliente_id,
  c.nome,
  c.idade,
  c.cidade,
  c.Estado,
  c.Regiao,
  COUNT(*)                               AS qtd_vendas,
  ROUND(SUM(v.valor), 2)                 AS total_gasto,
  ROUND(AVG(v.valor), 2)                 AS ticket_medio,
  MAX(v.data)                            AS data_ultima_compra,
  -- Quebras por método de pagamento
  SUM(CASE WHEN v.forma_pagamento = 'debito'  THEN 1 ELSE 0 END)  AS vendas_debito,
  SUM(CASE WHEN v.forma_pagamento = 'credito' THEN 1 ELSE 0 END)  AS vendas_credito,
  SUM(CASE WHEN v.forma_pagamento = 'pix'     THEN 1 ELSE 0 END)  AS vendas_pix,
  ROUND(AVG(CASE WHEN v.forma_pagamento = 'credito' THEN v.parcelas END), 2) AS media_parcelas_credito
FROM vendas v
JOIN clientes c
  ON v.cliente_id = c.cliente_id
GROUP BY
  c.cliente_id, c.nome, c.idade, c.cidade, c.Estado, c.Regiao
ORDER BY total_gasto DESC;
