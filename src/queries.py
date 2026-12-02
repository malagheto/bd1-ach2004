from typing import Optional
from db import get_connection


def _fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


# RF 1: Reputação dos vendedores com maior peso para avaliações mais recentes
def rf1_reputacao_vendedores() -> list[dict]:
    sql = """
    WITH AVALIACOES_VENDEDOR AS (
        SELECT
            V.CPF_VEND,
            A.NOTA,
            MAX(0.0, julianday('now', 'localtime') - julianday(A.DATA_HORA)) AS DIAS_ATRAS
        FROM AVALIACAO A
        JOIN VENDA V ON V.ID_VENDA = A.ID_VENDA
        WHERE A.CPF_AVALIADOR = V.CPF_COMP
          AND V.STATUS = 'CONCLUIDA'
    )
    SELECT
        U.CPF AS CPF_VENDEDOR,
        U.NOME AS VENDEDOR,
        COUNT(AV.NOTA) AS QTD_AVALIACOES,
        ROUND(
            COALESCE(
                SUM(AV.NOTA * (1.0 / (1.0 + AV.DIAS_ATRAS / 30.0))) /
                NULLIF(SUM(1.0 / (1.0 + AV.DIAS_ATRAS / 30.0)), 0),
                0
            ), 2
        ) AS REPUTACAO_PONDERADA
    FROM VENDEDOR VD
    JOIN USUARIO U ON U.CPF = VD.CPF_VEND
    LEFT JOIN AVALIACOES_VENDEDOR AV ON AV.CPF_VEND = VD.CPF_VEND
    GROUP BY U.CPF, U.NOME
    ORDER BY REPUTACAO_PONDERADA DESC, QTD_AVALIACOES DESC;
    """
    return _fetch_all(sql)


# RF 2: Sugerir até X anúncios semelhantes (mesma categoria, preço próximo e dentro de raio km)
def rf2_anuncios_semelhantes(id_anuncio: int, x: int = 3, tolerancia_preco_pct: float = 0.25, raio_km: float = 15.0) -> list[dict]:
    sql = """
    WITH BASE AS (
        SELECT ID_ANUNCIO, COD_CAT, PRECO, LATITUDE, LONGITUDE
        FROM ANUNCIO
        WHERE ID_ANUNCIO = ?
    )
    SELECT
        A.ID_ANUNCIO,
        A.TITULO,
        C.NOME AS CATEGORIA,
        A.PRECO,
        A.QUANTIDADE,
        A.CIDADE,
        U.NOME AS VENDEDOR,
        ROUND(haversine(B.LATITUDE, B.LONGITUDE, A.LATITUDE, A.LONGITUDE), 2) AS DISTANCIA_KM
    FROM ANUNCIO A
    CROSS JOIN BASE B
    JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
    JOIN USUARIO U ON U.CPF = A.CPF_VEND
    WHERE A.ID_ANUNCIO <> B.ID_ANUNCIO
      AND A.STATUS = 'ATIVO'
      AND A.QUANTIDADE > 0
      AND A.COD_CAT = B.COD_CAT
      AND A.PRECO BETWEEN B.PRECO * (1.0 - ?) AND B.PRECO * (1.0 + ?)
      AND haversine(B.LATITUDE, B.LONGITUDE, A.LATITUDE, A.LONGITUDE) <= ?
    ORDER BY ABS(A.PRECO - B.PRECO) ASC, DISTANCIA_KM ASC
    LIMIT ?;
    """
    return _fetch_all(sql, (id_anuncio, tolerancia_preco_pct, tolerancia_preco_pct, raio_km, x))


# RF 3: Consolidar atividades de cada usuário no período (total vendido e categorias mais compradas)
def rf3_consolidado_usuarios(data_inicio: str, data_fim: str) -> list[dict]:
    sql = """
    WITH VENDAS_PERIODO AS (
        SELECT
            CPF_VEND,
            SUM(VALOR_UNIT * QUANTIDADE) AS TOTAL_VENDIDO
        FROM VENDA
        WHERE STATUS = 'CONCLUIDA'
          AND date(DATA_HORA) BETWEEN date(?) AND date(?)
        GROUP BY CPF_VEND
    ),
    COMPRAS_CATEGORIA AS (
        SELECT
            V.CPF_COMP,
            C.NOME AS CATEGORIA,
            SUM(V.QUANTIDADE) AS QTD_ITENS,
            ROW_NUMBER() OVER (PARTITION BY V.CPF_COMP ORDER BY SUM(V.QUANTIDADE) DESC) AS RN
        FROM VENDA V
        JOIN ANUNCIO A ON A.ID_ANUNCIO = V.ID_ANUNCIO
        JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
        WHERE V.STATUS = 'CONCLUIDA'
          AND date(V.DATA_HORA) BETWEEN date(?) AND date(?)
        GROUP BY V.CPF_COMP, C.NOME
    )
    SELECT
        U.CPF,
        U.NOME,
        ROUND(COALESCE(VP.TOTAL_VENDIDO, 0), 2) AS TOTAL_VENDIDO,
        COALESCE(CC.CATEGORIA || ' (' || CC.QTD_ITENS || ' un.)', 'Nenhuma compra') AS CATEGORIA_MAIS_COMPRADA
    FROM USUARIO U
    LEFT JOIN VENDAS_PERIODO VP ON VP.CPF_VEND = U.CPF
    LEFT JOIN COMPRAS_CATEGORIA CC ON CC.CPF_COMP = U.CPF AND CC.RN = 1
    ORDER BY TOTAL_VENDIDO DESC, U.NOME ASC;
    """
    return _fetch_all(sql, (data_inicio, data_fim, data_inicio, data_fim))


# RF 4: Classificar os X principais vendedores de cada categoria (qtd vendida + reputação)
def rf4_top_vendedores_por_categoria(x: int = 3) -> list[dict]:
    sql = """
    WITH REPUTACAO AS (
        SELECT
            V.CPF_VEND,
            COALESCE(
                SUM(AV.NOTA * (1.0 / (1.0 + MAX(0.0, julianday('now', 'localtime') - julianday(AV.DATA_HORA)) / 30.0))) /
                NULLIF(SUM(1.0 / (1.0 + MAX(0.0, julianday('now', 'localtime') - julianday(AV.DATA_HORA)) / 30.0)), 0),
                0
            ) AS REP
        FROM VENDA V
        LEFT JOIN AVALIACAO AV ON AV.ID_VENDA = V.ID_VENDA AND AV.CPF_AVALIADOR = V.CPF_COMP
        WHERE V.STATUS = 'CONCLUIDA'
        GROUP BY V.CPF_VEND
    ),
    RANKING AS (
        SELECT
            C.NOME AS CATEGORIA,
            U.CPF AS CPF_VENDEDOR,
            U.NOME AS VENDEDOR,
            SUM(V.QUANTIDADE) AS QTD_VENDIDA,
            ROUND(COALESCE(R.REP, 0), 2) AS REPUTACAO,
            ROW_NUMBER() OVER (
                PARTITION BY C.CODIGO
                ORDER BY SUM(V.QUANTIDADE) DESC, COALESCE(R.REP, 0) DESC
            ) AS POSICAO
        FROM VENDA V
        JOIN ANUNCIO A ON A.ID_ANUNCIO = V.ID_ANUNCIO
        JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
        JOIN USUARIO U ON U.CPF = V.CPF_VEND
        LEFT JOIN REPUTACAO R ON R.CPF_VEND = V.CPF_VEND
        WHERE V.STATUS = 'CONCLUIDA'
        GROUP BY C.CODIGO, C.NOME, U.CPF, U.NOME, R.REP
    )
    SELECT POSICAO, CATEGORIA, CPF_VENDEDOR, VENDEDOR, QTD_VENDIDA, REPUTACAO
    FROM RANKING
    WHERE POSICAO <= ?
    ORDER BY CATEGORIA ASC, POSICAO ASC;
    """
    return _fetch_all(sql, (x,))


# RF 5: Painel de precificação para o vendedor (preço médio por categoria e região)
def rf5_painel_precificacao() -> list[dict]:
    sql = """
    SELECT
        C.NOME AS CATEGORIA,
        A.ESTADO,
        A.REGIAO,
        COUNT(A.ID_ANUNCIO) AS QTD_ANUNCIOS,
        ROUND(MIN(A.PRECO), 2) AS PRECO_MINIMO,
        ROUND(AVG(A.PRECO), 2) AS PRECO_MEDIO,
        ROUND(MAX(A.PRECO), 2) AS PRECO_MAXIMO
    FROM ANUNCIO A
    JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
    GROUP BY C.CODIGO, C.NOME, A.ESTADO, A.REGIAO
    ORDER BY C.NOME ASC, A.REGIAO ASC;
    """
    return _fetch_all(sql)


# RF 6: X vendedores mais bem avaliados e Y com pior avaliação no período (opcionalmente por categoria)
def rf6_melhores_e_piores_vendedores(
    data_inicio: str, data_fim: str, x: int = 3, y: int = 3, cod_cat: Optional[int] = None
) -> dict:
    filtro_cat = "AND A.COD_CAT = ?" if cod_cat else ""
    params_base = [data_inicio, data_fim] + ([cod_cat] if cod_cat else [])

    base_cte = f"""
    WITH AVAL_PERIODO AS (
        SELECT
            V.CPF_VEND,
            U.NOME AS VENDEDOR,
            COUNT(AV.NOTA) AS QTD_AVALIACOES,
            ROUND(
                SUM(AV.NOTA * (1.0 / (1.0 + MAX(0.0, julianday('now', 'localtime') - julianday(AV.DATA_HORA)) / 30.0))) /
                SUM(1.0 / (1.0 + MAX(0.0, julianday('now', 'localtime') - julianday(AV.DATA_HORA)) / 30.0)),
                2
            ) AS REPUTACAO
        FROM AVALIACAO AV
        JOIN VENDA V ON V.ID_VENDA = AV.ID_VENDA
        JOIN ANUNCIO A ON A.ID_ANUNCIO = V.ID_ANUNCIO
        JOIN USUARIO U ON U.CPF = V.CPF_VEND
        WHERE AV.CPF_AVALIADOR = V.CPF_COMP
          AND V.STATUS = 'CONCLUIDA'
          AND date(AV.DATA_HORA) BETWEEN date(?) AND date(?)
          {filtro_cat}
        GROUP BY V.CPF_VEND, U.NOME
    )
    """
    melhores = _fetch_all(base_cte + "SELECT * FROM AVAL_PERIODO ORDER BY REPUTACAO DESC, QTD_AVALIACOES DESC LIMIT ?;", tuple(params_base + [x]))
    piores = _fetch_all(base_cte + "SELECT * FROM AVAL_PERIODO ORDER BY REPUTACAO ASC, QTD_AVALIACOES DESC LIMIT ?;", tuple(params_base + [y]))
    return {"melhores": melhores, "piores": piores}


# RF 7: Consultar anúncios por palavra-chave, categoria, faixa de preço e raio de distância
def rf7_buscar_anuncios(
    palavra: str = "",
    cod_cat: Optional[int] = None,
    preco_min: float = 0.0,
    preco_max: float = 999999.0,
    lat_ref: float = -23.5535,
    lon_ref: float = -46.6525,
    raio_km: float = 500.0,
) -> list[dict]:
    sql = """
    SELECT
        A.ID_ANUNCIO,
        A.TITULO,
        A.DESCRICAO,
        C.NOME AS CATEGORIA,
        A.PRECO,
        A.QUANTIDADE,
        A.CIDADE,
        A.REGIAO,
        A.CPF_VEND,
        U.NOME AS VENDEDOR,
        ROUND(haversine(?, ?, A.LATITUDE, A.LONGITUDE), 2) AS DISTANCIA_KM
    FROM ANUNCIO A
    JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
    JOIN USUARIO U ON U.CPF = A.CPF_VEND
    WHERE A.STATUS = 'ATIVO'
      AND A.QUANTIDADE > 0
      AND (A.TITULO LIKE ? OR A.DESCRICAO LIKE ?)
      AND (? IS NULL OR A.COD_CAT = ?)
      AND A.PRECO BETWEEN ? AND ?
      AND haversine(?, ?, A.LATITUDE, A.LONGITUDE) <= ?
    ORDER BY DISTANCIA_KM ASC, A.PRECO ASC;
    """
    termo = f"%{palavra.strip()}%"
    return _fetch_all(sql, (lat_ref, lon_ref, termo, termo, cod_cat, cod_cat, preco_min, preco_max, lat_ref, lon_ref, raio_km))


# RF 8: Resultados de vendas por categoria no período (total de vendas, preço médio e qtd itens)
def rf8_vendas_por_categoria(data_inicio: str, data_fim: str) -> list[dict]:
    sql = """
    SELECT
        C.NOME AS CATEGORIA,
        COUNT(V.ID_VENDA) AS NUM_TRANSACOES,
        COALESCE(SUM(V.QUANTIDADE), 0) AS QTD_ITENS_VENDIDOS,
        ROUND(COALESCE(AVG(V.VALOR_UNIT), 0), 2) AS PRECO_MEDIO,
        ROUND(COALESCE(SUM(V.VALOR_UNIT * V.QUANTIDADE), 0), 2) AS TOTAL_VENDAS
    FROM CATEGORIA C
    LEFT JOIN ANUNCIO A ON A.COD_CAT = C.CODIGO
    LEFT JOIN VENDA V ON V.ID_ANUNCIO = A.ID_ANUNCIO
        AND V.STATUS = 'CONCLUIDA'
        AND date(V.DATA_HORA) BETWEEN date(?) AND date(?)
    GROUP BY C.CODIGO, C.NOME
    ORDER BY TOTAL_VENDAS DESC;
    """
    return _fetch_all(sql, (data_inicio, data_fim))


# RF 9: Total de vendas de cada vendedor dentro de uma categoria em determinado período
def rf9_vendas_vendedor_categoria(cod_cat: int, data_inicio: str, data_fim: str) -> list[dict]:
    sql = """
    SELECT
        U.CPF AS CPF_VENDEDOR,
        U.NOME AS VENDEDOR,
        C.NOME AS CATEGORIA,
        COALESCE(SUM(V.QUANTIDADE), 0) AS QTD_ITENS,
        ROUND(COALESCE(SUM(V.VALOR_UNIT * V.QUANTIDADE), 0), 2) AS TOTAL_VENDAS
    FROM VENDEDOR VD
    JOIN USUARIO U ON U.CPF = VD.CPF_VEND
    JOIN CATEGORIA C ON C.CODIGO = ?
    LEFT JOIN ANUNCIO A ON A.CPF_VEND = VD.CPF_VEND AND A.COD_CAT = C.CODIGO
    LEFT JOIN VENDA V ON V.ID_ANUNCIO = A.ID_ANUNCIO
        AND V.STATUS = 'CONCLUIDA'
        AND date(V.DATA_HORA) BETWEEN date(?) AND date(?)
    GROUP BY U.CPF, U.NOME, C.NOME
    ORDER BY TOTAL_VENDAS DESC;
    """
    return _fetch_all(sql, (cod_cat, data_inicio, data_fim))


# RF 10: Compras e gastos de cada cliente no período (total comprado e valor gasto por categoria)
def rf10_compras_gastos_cliente(data_inicio: str, data_fim: str) -> list[dict]:
    sql = """
    SELECT
        U.CPF AS CPF_CLIENTE,
        U.NOME AS CLIENTE,
        C.NOME AS CATEGORIA,
        SUM(V.QUANTIDADE) AS TOTAL_PRODUTOS_COMPRADOS,
        ROUND(SUM(V.VALOR_UNIT * V.QUANTIDADE), 2) AS VALOR_GASTO
    FROM VENDA V
    JOIN USUARIO U ON U.CPF = V.CPF_COMP
    JOIN ANUNCIO A ON A.ID_ANUNCIO = V.ID_ANUNCIO
    JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
    WHERE V.STATUS = 'CONCLUIDA'
      AND date(V.DATA_HORA) BETWEEN date(?) AND date(?)
    GROUP BY U.CPF, U.NOME, C.CODIGO, C.NOME
    ORDER BY U.NOME ASC, VALOR_GASTO DESC;
    """
    return _fetch_all(sql, (data_inicio, data_fim))


# RF 11: X produtos mais vendidos e Y produtos menos vendidos por categoria no período
def rf11_mais_e_menos_vendidos_por_categoria(
    data_inicio: str,
    data_fim: str,
    x: int = 2,
    y: int = 2,
    cod_cat: Optional[int] = None,
) -> dict:
    filtro_cat = "WHERE C.CODIGO = ?" if cod_cat else ""
    params_cat = [cod_cat] if cod_cat else []

    base_cte = f"""
    WITH PRODUTOS_CAT AS (
        SELECT
            C.CODIGO AS COD_CAT,
            C.NOME AS CATEGORIA,
            A.ID_ANUNCIO,
            A.TITULO AS PRODUTO,
            COALESCE(SUM(CASE WHEN V.STATUS = 'CONCLUIDA' AND date(V.DATA_HORA) BETWEEN date(?) AND date(?) THEN V.QUANTIDADE ELSE 0 END), 0) AS QTD_VENDIDA,
            ROW_NUMBER() OVER (
                PARTITION BY C.CODIGO
                ORDER BY COALESCE(SUM(CASE WHEN V.STATUS = 'CONCLUIDA' AND date(V.DATA_HORA) BETWEEN date(?) AND date(?) THEN V.QUANTIDADE ELSE 0 END), 0) DESC, A.TITULO ASC
            ) AS RN_MAIS
        FROM ANUNCIO A
        JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
        LEFT JOIN VENDA V ON V.ID_ANUNCIO = A.ID_ANUNCIO
        {filtro_cat}
        GROUP BY C.CODIGO, C.NOME, A.ID_ANUNCIO, A.TITULO
    ),
    RESTANTES AS (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY COD_CAT
                ORDER BY QTD_VENDIDA ASC, PRODUTO ASC
            ) AS RN_MENOS
        FROM PRODUTOS_CAT
        WHERE NOT (RN_MAIS <= ? AND QTD_VENDIDA > 0)
    )
    """
    params_base = (data_inicio, data_fim, data_inicio, data_fim, *params_cat, x)
    mais = _fetch_all(
        base_cte + """
        SELECT CATEGORIA, ID_ANUNCIO, PRODUTO, QTD_VENDIDA
        FROM PRODUTOS_CAT
        WHERE RN_MAIS <= ? AND QTD_VENDIDA > 0
        ORDER BY QTD_VENDIDA DESC, CATEGORIA ASC, PRODUTO ASC;
        """,
        params_base + (x,),
    )
    menos = _fetch_all(
        base_cte + """
        SELECT CATEGORIA, ID_ANUNCIO, PRODUTO, QTD_VENDIDA
        FROM RESTANTES
        WHERE RN_MENOS <= ?
        ORDER BY QTD_VENDIDA ASC, CATEGORIA ASC, PRODUTO ASC;
        """,
        params_base + (y,),
    )
    return {"mais_vendidos": mais, "menos_vendidos": menos}
