from flask import Flask, flash, redirect, render_template, request, url_for, session
from db import ensure_database, get_connection, reset_database
import queries as q

app = Flask(__name__)
app.secret_key = "bd1-marketplace-local"
ensure_database()


# ── Helpers ────────────────────────────────────────────────
def usuario_logado():
    if "cpf" not in session:
        return None
    return {"CPF": session["cpf"], "NOME": session["nome"]}


def requer_login():
    if "cpf" not in session:
        return redirect(url_for("login"))
    return None


# ── Auth ───────────────────────────────────────────────────
@app.route("/login", methods=["GET", "POST"])
def login():
    if "cpf" in session:
        return redirect(url_for("index"))

    conn = get_connection()
    try:
        usuarios = [dict(r) for r in conn.execute("SELECT * FROM USUARIO ORDER BY NOME").fetchall()]
    finally:
        conn.close()

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "").strip()
        u = next((u for u in usuarios if u["EMAIL"].lower() == email), None)
        if u and senha:
            session["cpf"] = u["CPF"]
            session["nome"] = u["NOME"]
            return redirect(url_for("index"))
        flash("E-mail ou senha incorretos.")

    return render_template("login.html", usuarios=usuarios)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


# ── Index (marketplace principal) ──────────────────────────
@app.route("/", methods=["GET"])
def index():
    redir = requer_login()
    if redir:
        return redir

    u = usuario_logado()
    conn = get_connection()
    try:
        usuarios  = [dict(r) for r in conn.execute("SELECT * FROM USUARIO ORDER BY NOME").fetchall()]
        categorias = [dict(r) for r in conn.execute("SELECT * FROM CATEGORIA ORDER BY NOME").fetchall()]
        anuncios  = [dict(r) for r in conn.execute("""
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

    # Filtros
    d_ini          = request.args.get("d_ini", "2026-01-01")
    d_fim          = request.args.get("d_fim", "2026-12-31")
    x_val          = int(request.args.get("x", 3))
    y_val          = int(request.args.get("y", 2))
    id_anuncio_base = int(request.args.get("id_anuncio_base", anuncios[0]["ID_ANUNCIO"] if anuncios else 1))
    cod_cat_filtro = request.args.get("cod_cat_filtro")
    cod_cat_int    = int(cod_cat_filtro) if cod_cat_filtro else None
    palavra        = request.args.get("palavra", "")
    preco_min      = float(request.args.get("preco_min", 0))
    preco_max      = float(request.args.get("preco_max", 50000))
    raio_km        = float(request.args.get("raio_km", 500))

    resultados = {
        "rf1":  q.rf1_reputacao_vendedores(),
        "rf2":  q.rf2_anuncios_semelhantes(id_anuncio_base, x=x_val, raio_km=raio_km),
        "rf3":  q.rf3_consolidado_usuarios(d_ini, d_fim),
        "rf4":  q.rf4_top_vendedores_por_categoria(x=x_val),
        "rf5":  q.rf5_painel_precificacao(),
        "rf6":  q.rf6_melhores_e_piores_vendedores(d_ini, d_fim, x=x_val, y=y_val, cod_cat=cod_cat_int),
        "rf7":  q.rf7_buscar_anuncios(palavra=palavra, cod_cat=cod_cat_int, preco_min=preco_min, preco_max=preco_max, raio_km=raio_km),
        "rf8":  q.rf8_vendas_por_categoria(d_ini, d_fim),
        "rf9":  q.rf9_vendas_vendedor_categoria(cod_cat_int or (categorias[0]["CODIGO"] if categorias else 1), d_ini, d_fim),
        "rf10": q.rf10_compras_gastos_cliente(d_ini, d_fim),
        "rf11": q.rf11_mais_e_menos_vendidos_por_categoria(d_ini, d_fim, x=x_val, y=y_val),
    }

    # Reputação por vendedor — lookup por CPF e por nome
    rep_por_vendedor = {r["CPF_VENDEDOR"]: r["REPUTACAO_PONDERADA"] for r in resultados["rf1"]}
    rep_por_nome     = {r["VENDEDOR"]: r["REPUTACAO_PONDERADA"] for r in resultados["rf1"]}

    # Dados filtrados pelo usuário logado
    meus_anuncios       = [a for a in anuncios if a["CPF_VEND"] == u["CPF"]]
    meus_anuncio_ids    = {a["ID_ANUNCIO"] for a in meus_anuncios}
    ofertas_recebidas   = [o for o in ofertas if o["ID_ANUNCIO"] in meus_anuncio_ids]
    minhas_compras      = [v for v in vendas if v["CPF_COMP"] == u["CPF"]]
    minhas_ofertas_env  = [o for o in ofertas if o["CPF_COMP"] == u["CPF"]]
    pendentes_count     = sum(1 for o in ofertas_recebidas if o.get("STATUS") == "PENDENTE")

    return render_template(
        "index.html",
        usuario_logado=u,
        usuarios=usuarios,
        categorias=categorias,
        anuncios=anuncios,
        ofertas=ofertas,
        vendas=vendas,
        resultados=resultados,
        rep_por_vendedor=rep_por_vendedor,
        rep_por_nome=rep_por_nome,
        meus_anuncios=meus_anuncios,
        ofertas_recebidas=ofertas_recebidas,
        minhas_compras=minhas_compras,
        minhas_ofertas_env=minhas_ofertas_env,
        pendentes_count=pendentes_count,
        filtros={
            "d_ini": d_ini, "d_fim": d_fim, "x": x_val, "y": y_val,
            "id_anuncio_base": id_anuncio_base, "cod_cat_filtro": cod_cat_int,
            "palavra": palavra, "preco_min": preco_min, "preco_max": preco_max, "raio_km": raio_km,
        },
    )


# ── Transações ─────────────────────────────────────────────
@app.route("/anuncios", methods=["POST"])
def criar_anuncio():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO ANUNCIO (TITULO, DESCRICAO, PRECO, CIDADE, REGIAO, ESTADO, CEP, LATITUDE, LONGITUDE, CPF_VEND, COD_CAT)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                request.form["titulo"], request.form["descricao"],
                float(request.form["preco"]),
                request.form["cidade"], request.form["regiao"],
                request.form["estado"], request.form["cep"],
                float(request.form["latitude"]), float(request.form["longitude"]),
                request.form["cpf_vend"], int(request.form["cod_cat"]),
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
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO OFERTA (VALOR, CPF_COMP, ID_ANUNCIO) VALUES (?, ?, ?)",
            (float(request.form["valor"]), request.form["cpf_comp"], int(request.form["id_anuncio"])),
        )
        conn.commit()
        flash("Oferta enviada com sucesso!")
    except Exception as exc:
        flash(f"Erro ao registrar oferta: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/vendas", methods=["POST"])
def registrar_venda():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        id_anuncio = int(request.form["id_anuncio"])
        anuncio = conn.execute("SELECT CPF_VEND, PRECO FROM ANUNCIO WHERE ID_ANUNCIO = ?", (id_anuncio,)).fetchone()
        if not anuncio:
            raise ValueError("Anúncio não encontrado.")
        valor_unit = float(request.form.get("valor_unit") or anuncio["PRECO"])
        quantidade = int(request.form.get("quantidade", 1))
        conn.execute(
            """INSERT INTO VENDA (VALOR_UNIT, QUANTIDADE, STATUS, CPF_COMP, CPF_VEND, ID_ANUNCIO)
               VALUES (?, ?, 'CONCLUIDA', ?, ?, ?)""",
            (valor_unit, quantidade, request.form["cpf_comp"], anuncio["CPF_VEND"], id_anuncio),
        )
        conn.commit()
        flash("Compra finalizada com sucesso!")
    except Exception as exc:
        flash(f"Erro ao finalizar compra: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/avaliacoes", methods=["POST"])
def registrar_avaliacao():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO AVALIACAO (ID_VENDA, CPF_AVALIADOR, NOTA, COMENTARIO) VALUES (?, ?, ?, ?)",
            (
                int(request.form["id_venda"]),
                request.form["cpf_avaliador"],
                float(request.form["nota"]),
                request.form["comentario"],
            ),
        )
        conn.commit()
        flash("Avaliação publicada!")
    except Exception as exc:
        flash(f"Erro ao avaliar: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if "cpf" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        cpf      = request.form.get("cpf", "").strip().replace(".", "").replace("-", "")
        nome     = request.form.get("nome", "").strip()
        email    = request.form.get("email", "").strip().lower()
        senha    = request.form.get("senha", "").strip()
        rua      = request.form.get("rua", "").strip()
        cidade   = request.form.get("cidade", "").strip()
        estado   = request.form.get("estado", "").strip().upper()
        cep      = request.form.get("cep", "").strip()
        telefone = request.form.get("telefone", "").strip()

        erros = []
        if len(cpf) != 11 or not cpf.isdigit():
            erros.append("CPF inválido — informe 11 dígitos numéricos.")
        if not all([nome, email, senha, rua, cidade, estado, cep]):
            erros.append("Preencha todos os campos obrigatórios.")

        if erros:
            for e in erros:
                flash(e)
            return render_template("registro.html")

        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO USUARIO (CPF, NOME, EMAIL, RUA, CIDADE, ESTADO, CEP) VALUES (?,?,?,?,?,?,?)",
                (cpf, nome, email, rua, cidade, estado, cep),
            )
            if telefone:
                conn.execute(
                    "INSERT INTO USUARIO_TELEFONE (CPF_USU, TELEFONE) VALUES (?,?)",
                    (cpf, telefone),
                )
            conn.execute("INSERT INTO COMPRADOR (CPF_COMP) VALUES (?)", (cpf,))
            conn.execute("INSERT INTO VENDEDOR  (CPF_VEND)  VALUES (?)", (cpf,))
            conn.commit()
            session["cpf"]  = cpf
            session["nome"] = nome
            flash(f"Bem-vindo(a), {nome.split()[0]}! Sua conta foi criada com sucesso.")
            return redirect(url_for("index"))
        except Exception as exc:
            if "UNIQUE constraint failed: USUARIO.CPF" in str(exc):
                flash("Já existe uma conta com este CPF.")
            elif "UNIQUE constraint failed: USUARIO.EMAIL" in str(exc):
                flash("Já existe uma conta com este e-mail.")
            else:
                flash(f"Erro ao criar conta: {exc}")
        finally:
            conn.close()

    return render_template("registro.html")


@app.route("/reset", methods=["POST"])
def resetar():
    if requer_login():
        return redirect(url_for("login"))
    reset_database()
    session.clear()
    flash("Banco recriado com os dados iniciais.")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
