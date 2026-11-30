from flask import Flask, flash, redirect, render_template, request, url_for
from db import ensure_database, get_connection, reset_database
import queries as q

app = Flask(__name__)
app.secret_key = "bd1-marketplace-local"
ensure_database()


@app.route("/", methods=["GET"])
def index():
    conn = get_connection()
    try:
        usuarios = [dict(r) for r in conn.execute("SELECT * FROM USUARIO ORDER BY NOME").fetchall()]
        categorias = [dict(r) for r in conn.execute("SELECT * FROM CATEGORIA ORDER BY NOME").fetchall()]
        anuncios = [dict(r) for r in conn.execute("""
            SELECT A.*, C.NOME AS CATEGORIA_NOME, U.NOME AS VENDEDOR_NOME
            FROM ANUNCIO A
            JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
            JOIN USUARIO U ON U.CPF = A.CPF_VEND
            ORDER BY A.ID_ANUNCIO DESC
        """).fetchall()]
        ofertas = [dict(r) for r in conn.execute("""
            SELECT O.*, A.TITULO AS ANUNCIO_TITULO, U.NOME AS COMPRADOR_NOME
            FROM OFERTA O
            JOIN ANUNCIO A ON A.ID_ANUNCIO = O.ID_ANUNCIO
            JOIN USUARIO U ON U.CPF = O.CPF_COMP
            ORDER BY O.ID_OFERTA DESC
        """).fetchall()]
        vendas = [dict(r) for r in conn.execute("""
            SELECT V.*, A.TITULO AS ANUNCIO_TITULO, UC.NOME AS COMPRADOR_NOME, UV.NOME AS VENDEDOR_NOME
            FROM VENDA V
            JOIN ANUNCIO A ON A.ID_ANUNCIO = V.ID_ANUNCIO
            JOIN USUARIO UC ON UC.CPF = V.CPF_COMP
            JOIN USUARIO UV ON UV.CPF = V.CPF_VEND
            ORDER BY V.ID_VENDA DESC
        """).fetchall()]
    finally:
        conn.close()

    d_ini = request.args.get("d_ini", "2026-01-01")
    d_fim = request.args.get("d_fim", "2026-12-31")
    x_val = int(request.args.get("x", 3))
    y_val = int(request.args.get("y", 2))
    id_anuncio_base = int(request.args.get("id_anuncio_base", anuncios[0]["ID_ANUNCIO"] if anuncios else 1))
    cod_cat_filtro = request.args.get("cod_cat_filtro")
    cod_cat_int = int(cod_cat_filtro) if cod_cat_filtro else None

    palavra = request.args.get("palavra", "")
    preco_min = float(request.args.get("preco_min", 0))
    preco_max = float(request.args.get("preco_max", 50000))
    raio_km = float(request.args.get("raio_km", 500))

    resultados = {
        "rf1": q.rf1_reputacao_vendedores(),
        "rf2": q.rf2_anuncios_semelhantes(id_anuncio_base, x=x_val, raio_km=raio_km),
        "rf3": q.rf3_consolidado_usuarios(d_ini, d_fim),
        "rf4": q.rf4_top_vendedores_por_categoria(x=x_val),
        "rf5": q.rf5_painel_precificacao(),
        "rf6": q.rf6_melhores_e_piores_vendedores(d_ini, d_fim, x=x_val, y=y_val, cod_cat=cod_cat_int),
        "rf7": q.rf7_buscar_anuncios(palavra=palavra, cod_cat=cod_cat_int, preco_min=preco_min, preco_max=preco_max, raio_km=raio_km),
        "rf8": q.rf8_vendas_por_categoria(d_ini, d_fim),
        "rf9": q.rf9_vendas_vendedor_categoria(cod_cat_int or (categorias[0]["CODIGO"] if categorias else 1), d_ini, d_fim),
        "rf10": q.rf10_compras_gastos_cliente(d_ini, d_fim),
        "rf11": q.rf11_mais_e_menos_vendidos_por_categoria(d_ini, d_fim, x=x_val, y=y_val),
    }

    return render_template(
        "index.html",
        usuarios=usuarios,
        categorias=categorias,
        anuncios=anuncios,
        ofertas=ofertas,
        vendas=vendas,
        resultados=resultados,
        filtros={
            "d_ini": d_ini, "d_fim": d_fim, "x": x_val, "y": y_val,
            "id_anuncio_base": id_anuncio_base, "cod_cat_filtro": cod_cat_int,
            "palavra": palavra, "preco_min": preco_min, "preco_max": preco_max, "raio_km": raio_km,
        },
    )


@app.route("/anuncios", methods=["POST"])
def criar_anuncio():
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO ANUNCIO (TITULO, DESCRICAO, PRECO, CIDADE, REGIAO, ESTADO, CEP, LATITUDE, LONGITUDE, CPF_VEND, COD_CAT)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request.form["titulo"],
                request.form["descricao"],
                float(request.form["preco"]),
                request.form["cidade"],
                request.form["regiao"],
                request.form["estado"],
                request.form["cep"],
                float(request.form["latitude"]),
                float(request.form["longitude"]),
                request.form["cpf_vend"],
                int(request.form["cod_cat"]),
            ),
        )
        conn.commit()
        flash("Anúncio publicado com sucesso!")
    except Exception as exc:
        flash(f"Erro ao publicar anúncio: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/ofertas", methods=["POST"])
def fazer_oferta():
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO OFERTA (VALOR, CPF_COMP, ID_ANUNCIO) VALUES (?, ?, ?)",
            (float(request.form["valor"]), request.form["cpf_comp"], int(request.form["id_anuncio"])),
        )
        conn.commit()
        flash("Oferta registrada!")
    except Exception as exc:
        flash(f"Erro ao registrar oferta: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/vendas", methods=["POST"])
def registrar_venda():
    conn = get_connection()
    try:
        id_anuncio = int(request.form["id_anuncio"])
        anuncio = conn.execute("SELECT CPF_VEND, PRECO FROM ANUNCIO WHERE ID_ANUNCIO = ?", (id_anuncio,)).fetchone()
        if not anuncio:
            raise ValueError("Anúncio não encontrado.")
        valor_unit = float(request.form.get("valor_unit") or anuncio["PRECO"])
        quantidade = int(request.form.get("quantidade", 1))
        conn.execute(
            """
            INSERT INTO VENDA (VALOR_UNIT, QUANTIDADE, STATUS, CPF_COMP, CPF_VEND, ID_ANUNCIO)
            VALUES (?, ?, 'CONCLUIDA', ?, ?, ?)
            """,
            (valor_unit, quantidade, request.form["cpf_comp"], anuncio["CPF_VEND"], id_anuncio),
        )
        conn.commit()
        flash("Transação de venda concluída!")
    except Exception as exc:
        flash(f"Erro ao concluir venda: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/avaliacoes", methods=["POST"])
def registrar_avaliacao():
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO AVALIACAO (ID_VENDA, CPF_AVALIADOR, NOTA, COMENTARIO)
            VALUES (?, ?, ?, ?)
            """,
            (
                int(request.form["id_venda"]),
                request.form["cpf_avaliador"],
                float(request.form["nota"]),
                request.form["comentario"],
            ),
        )
        conn.commit()
        flash("Avaliação registrada com sucesso!")
    except Exception as exc:
        flash(f"Erro ao avaliar (verifique se este usuário já avaliou esta venda): {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/reset", methods=["POST"])
def resetar():
    reset_database()
    flash("Banco SQLite recriado e repovoado com os dados iniciais!")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
