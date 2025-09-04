--- Métricas sobre clientes com uso de credito parcelado: volume, gastos e perfil de parcelamento
SELECT
    c.cliente_id,
    c.nome,
    c.cidade,
    c.estado,
    c.regiao,
    SUM(CASE WHEN v.forma_pagamento = 'credito' THEN 1 ELSE 0 END) AS quantidade_credito,
    ROUND(SUM(CASE WHEN v.forma_pagamento = 'credito' THEN v.valor END),2) AS total_credito,
    ROUND(AVG(CASE WHEN v.forma_pagamento = 'credito' THEN v.parcelas END)) AS media_parcelas,
    MAX(CASE WHEN v.forma_pagamento = 'credito' THEN v.parcelas END) AS max_parcelas

    FROM vendas v
    JOIN clientes c ON v.cliente_id =c.cliente_id
    GROUP BY c.cliente_id, c.nome, c.cidade, c.estado, c.regiao
    HAVING SUM(CASE WHEN v.forma_pagamento = 'credito' THEN 1 ELSE 0 END) > 0
    ORDER BY total_credito DESC;
--- Resumo de todos os dados relevantes para pesquisa em questão.