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


def _int_arg(name: str, default: int) -> int:
    raw = request.args.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _float_arg(name: str, default: float) -> float:
    raw = request.args.get(name, "").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _safe_next_anuncio() -> str | None:
    nxt = (request.form.get("next") or "").strip()
    if nxt.startswith("/anuncios/") and nxt[len("/anuncios/"):].isdigit():
        return nxt
    return None


SIMILARES_POR_PAGINA = 4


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
        telefones_rows = conn.execute("SELECT CPF_USU, TELEFONE FROM USUARIO_TELEFONE").fetchall()
        telefones_por_cpf = {}
        for tr in telefones_rows:
            telefones_por_cpf.setdefault(tr["CPF_USU"], []).append(tr["TELEFONE"])
        usuarios_info = {
            usr["CPF"]: {
                **usr,
                "TELEFONES": telefones_por_cpf.get(usr["CPF"], []),
            }
            for usr in usuarios
        }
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
        avaliadas_ids = {
            r[0]
            for r in conn.execute(
                "SELECT ID_VENDA FROM AVALIACAO WHERE CPF_AVALIADOR = ?",
                (u["CPF"],),
            ).fetchall()
        }
    finally:
        conn.close()

    if not any(usr["CPF"] == u["CPF"] for usr in usuarios):
        session.clear()
        return redirect(url_for("login"))

    # Filtros
    d_ini          = request.args.get("d_ini") or "2026-01-01"
    d_fim          = request.args.get("d_fim") or "2026-12-31"
    x_val          = max(1, _int_arg("x", 2))
    y_val          = max(1, _int_arg("y", 2))
    cod_cat_filtro = (request.args.get("cod_cat_filtro") or "").strip()
    cod_cat_int    = int(cod_cat_filtro) if cod_cat_filtro.isdigit() else None
    palavra        = request.args.get("palavra", "")
    preco_min      = _float_arg("preco_min", 0.0)
    preco_max      = _float_arg("preco_max", 50000.0)
    raio_km        = _float_arg("raio_km", 500.0)

    resultados = {
        "rf1":  q.rf1_reputacao_vendedores(),
        "rf3":  q.rf3_consolidado_usuarios(d_ini, d_fim),
        "rf4":  q.rf4_top_vendedores_por_categoria(x=x_val),
        "rf5":  q.rf5_painel_precificacao(),
        "rf6":  q.rf6_melhores_e_piores_vendedores(d_ini, d_fim, x=x_val, y=y_val, cod_cat=cod_cat_int),
        "rf7":  q.rf7_buscar_anuncios(palavra=palavra, cod_cat=cod_cat_int, preco_min=preco_min, preco_max=preco_max, raio_km=raio_km),
        "rf8":  q.rf8_vendas_por_categoria(d_ini, d_fim),
        "rf9":  q.rf9_vendas_vendedor_categoria(cod_cat_int or (categorias[0]["CODIGO"] if categorias else 1), d_ini, d_fim),
        "rf10": q.rf10_compras_gastos_cliente(d_ini, d_fim),
        "rf11": q.rf11_mais_e_menos_vendidos_por_categoria(d_ini, d_fim, x=x_val, y=y_val, cod_cat=cod_cat_int),
    }

    # Reputação por vendedor — lookup por CPF e por nome
    rep_por_vendedor = {r["CPF_VENDEDOR"]: r["REPUTACAO_PONDERADA"] for r in resultados["rf1"]}
    rep_por_nome     = {r["VENDEDOR"]: r["REPUTACAO_PONDERADA"] for r in resultados["rf1"]}

    # Dados filtrados pelo usuário logado
    ativos_ids          = {a["ID_ANUNCIO"] for a in anuncios if a["STATUS"] == "ATIVO" and a["QUANTIDADE"] > 0}
    em_alta = sorted(
        [p for p in resultados["rf11"]["mais_vendidos"] if p["ID_ANUNCIO"] in ativos_ids and p["QTD_VENDIDA"] > 0],
        key=lambda p: p["QTD_VENDIDA"],
        reverse=True,
    )[:6]
    meus_anuncios       = [a for a in anuncios if a["CPF_VEND"] == u["CPF"]]
    meus_anuncio_ids    = {a["ID_ANUNCIO"] for a in meus_anuncios}
    ofertas_recebidas   = [o for o in ofertas if o["ID_ANUNCIO"] in meus_anuncio_ids]
    minhas_compras      = [v for v in vendas if v["CPF_COMP"] == u["CPF"]]
    minhas_ofertas_env  = [o for o in ofertas if o["CPF_COMP"] == u["CPF"]]
    pendentes_count     = sum(1 for o in ofertas_recebidas if o.get("STATUS") == "PENDENTE")
    meu_faturamento     = sum(
        v["VALOR_UNIT"] * v["QUANTIDADE"]
        for v in vendas
        if v["CPF_VEND"] == u["CPF"] and v["STATUS"] == "CONCLUIDA"
    )

    return render_template(
        "index.html",
        usuario_logado=u,
        usuarios=usuarios,
        usuarios_info=usuarios_info,
        categorias=categorias,
        anuncios=anuncios,
        ofertas=ofertas,
        vendas=vendas,
        resultados=resultados,
        rep_por_vendedor=rep_por_vendedor,
        rep_por_nome=rep_por_nome,
        em_alta=em_alta,
        meus_anuncios=meus_anuncios,
        ofertas_recebidas=ofertas_recebidas,
        minhas_compras=minhas_compras,
        minhas_ofertas_env=minhas_ofertas_env,
        pendentes_count=pendentes_count,
        meu_faturamento=meu_faturamento,
        avaliadas_ids=avaliadas_ids,
        filtros={
            "d_ini": d_ini, "d_fim": d_fim, "x": x_val, "y": y_val,
            "cod_cat_filtro": cod_cat_int,
            "palavra": palavra, "preco_min": preco_min, "preco_max": preco_max, "raio_km": raio_km,
        },
    )


@app.route("/anuncios/<int:id_anuncio>", methods=["GET"])
def ver_anuncio(id_anuncio: int):
    redir = requer_login()
    if redir:
        return redir

    u = usuario_logado()
    conn = get_connection()
    try:
        usuario_atual = conn.execute(
            "SELECT CPF FROM USUARIO WHERE CPF = ?", (u["CPF"],)
        ).fetchone()
        if not usuario_atual:
            session.clear()
            return redirect(url_for("login"))

        anuncio_row = conn.execute(
            """SELECT A.*, C.NOME AS CATEGORIA_NOME, U.NOME AS VENDEDOR_NOME,
                      ROUND(haversine(-23.5535, -46.6525, A.LATITUDE, A.LONGITUDE), 2) AS DISTANCIA_KM
               FROM ANUNCIO A
               JOIN CATEGORIA C ON C.CODIGO = A.COD_CAT
               JOIN USUARIO U ON U.CPF = A.CPF_VEND
               WHERE A.ID_ANUNCIO = ?""",
            (id_anuncio,),
        ).fetchone()
        if not anuncio_row:
            flash("Anúncio não encontrado.")
            return redirect(url_for("index"))

        anuncio = dict(anuncio_row)
        categorias = [dict(r) for r in conn.execute("SELECT * FROM CATEGORIA ORDER BY NOME").fetchall()]
        pendentes_count = conn.execute(
            """SELECT COUNT(*) FROM OFERTA O
               JOIN ANUNCIO A ON A.ID_ANUNCIO = O.ID_ANUNCIO
               WHERE A.CPF_VEND = ? AND O.STATUS = 'PENDENTE'""",
            (u["CPF"],),
        ).fetchone()[0]
    finally:
        conn.close()

    x_val = max(1, _int_arg("x", 3))
    raio_km = _float_arg("raio_km", 500.0)
    similares_todos = q.rf2_anuncios_semelhantes(id_anuncio, x=x_val, raio_km=raio_km)
    total_similares = len(similares_todos)
    total_paginas = max(1, (total_similares + SIMILARES_POR_PAGINA - 1) // SIMILARES_POR_PAGINA)
    pagina = min(max(1, _int_arg("pagina", 1)), total_paginas)
    inicio = (pagina - 1) * SIMILARES_POR_PAGINA
    similares = similares_todos[inicio : inicio + SIMILARES_POR_PAGINA]

    rep_rows = q.rf1_reputacao_vendedores()
    rep_por_vendedor = {r["CPF_VENDEDOR"]: r["REPUTACAO_PONDERADA"] for r in rep_rows}
    rep_por_nome = {r["VENDEDOR"]: r["REPUTACAO_PONDERADA"] for r in rep_rows}

    return render_template(
        "anuncio.html",
        usuario_logado=u,
        categorias=categorias,
        pendentes_count=pendentes_count,
        anuncio=anuncio,
        is_mine=(anuncio["CPF_VEND"] == u["CPF"]),
        rep_por_vendedor=rep_por_vendedor,
        rep_por_nome=rep_por_nome,
        similares=similares,
        total_similares=total_similares,
        pagina=pagina,
        total_paginas=total_paginas,
        x_val=x_val,
        raio_km=raio_km,
    )


# ── Transações ─────────────────────────────────────────────
@app.route("/anuncios", methods=["POST"])
def criar_anuncio():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        preco = float(request.form["preco"])
        quantidade = int(request.form["quantidade"])
        if preco < 0:
            raise ValueError("O preço não pode ser negativo.")
        if quantidade < 1:
            raise ValueError("A quantidade do produto deve ser pelo menos 1.")
        regiao = (request.form.get("regiao") or "").strip() or None
        conn.execute(
            """INSERT INTO ANUNCIO (TITULO, DESCRICAO, PRECO, QUANTIDADE, CIDADE, REGIAO, ESTADO, CEP, LATITUDE, LONGITUDE, CPF_VEND, COD_CAT)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                request.form["titulo"], request.form["descricao"],
                preco, quantidade,
                request.form["cidade"], regiao,
                request.form["estado"], request.form["cep"],
                float(request.form["latitude"]), float(request.form["longitude"]),
                session["cpf"], int(request.form["cod_cat"]),
            ),
        )
        conn.commit()
        flash("Anúncio publicado com sucesso!")
    except Exception as exc:
        conn.rollback()
        flash(f"Erro ao publicar anúncio: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/anuncios/<int:id_anuncio>/status", methods=["POST"])
def alternar_status_anuncio(id_anuncio: int):
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        anuncio = conn.execute(
            "SELECT CPF_VEND, STATUS, QUANTIDADE FROM ANUNCIO WHERE ID_ANUNCIO = ?",
            (id_anuncio,),
        ).fetchone()
        if not anuncio:
            raise ValueError("Anúncio não encontrado.")
        if anuncio["CPF_VEND"] != session["cpf"]:
            raise ValueError("Você só pode alterar seus próprios anúncios.")
        if anuncio["STATUS"] == "VENDIDO" or anuncio["QUANTIDADE"] <= 0:
            raise ValueError("Anúncio sem estoque disponível não pode ser reativado.")
        novo_status = "PAUSADO" if anuncio["STATUS"] == "ATIVO" else "ATIVO"
        conn.execute("UPDATE ANUNCIO SET STATUS = ? WHERE ID_ANUNCIO = ?", (novo_status, id_anuncio))
        conn.commit()
        flash(f"Anúncio marcado como {novo_status.lower()}.")
    except Exception as exc:
        flash(f"Erro ao atualizar anúncio: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index", _tab="painel"))


@app.route("/ofertas", methods=["POST"])
def fazer_oferta():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        id_anuncio = int(request.form["id_anuncio"])
        anuncio = conn.execute(
            "SELECT CPF_VEND, STATUS, QUANTIDADE FROM ANUNCIO WHERE ID_ANUNCIO = ?",
            (id_anuncio,),
        ).fetchone()
        if not anuncio or anuncio["STATUS"] != "ATIVO" or anuncio["QUANTIDADE"] <= 0:
            raise ValueError("Anúncio não disponível.")
        if anuncio["CPF_VEND"] == session["cpf"]:
            raise ValueError("Você não pode fazer oferta no próprio anúncio.")
        valor = float(request.form["valor"])
        if valor <= 0:
            raise ValueError("O valor da oferta deve ser maior que zero.")
        quantidade = int(request.form["quantidade"])
        if quantidade < 1:
            raise ValueError("A quantidade da oferta deve ser pelo menos 1.")
        if quantidade > anuncio["QUANTIDADE"]:
            raise ValueError(
                f"Quantidade da oferta ({quantidade}) maior que o disponível ({anuncio['QUANTIDADE']})."
            )
        conn.execute(
            "INSERT INTO OFERTA (VALOR, QUANTIDADE, CPF_COMP, ID_ANUNCIO) VALUES (?, ?, ?, ?)",
            (valor, quantidade, session["cpf"], id_anuncio),
        )
        conn.commit()
        flash("Oferta enviada com sucesso!")
    except Exception as exc:
        conn.rollback()
        flash(f"Erro ao registrar oferta: {exc}")
    finally:
        conn.close()
    return redirect(_safe_next_anuncio() or url_for("index"))


@app.route("/ofertas/<int:id_oferta>/cancelar", methods=["POST"])
def cancelar_oferta(id_oferta: int):
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        oferta = conn.execute(
            "SELECT CPF_COMP, STATUS FROM OFERTA WHERE ID_OFERTA = ?",
            (id_oferta,),
        ).fetchone()
        if not oferta:
            raise ValueError("Oferta não encontrada ou já cancelada.")
        if oferta["CPF_COMP"] != session["cpf"]:
            raise ValueError("Você só pode cancelar suas próprias ofertas.")
        if oferta["STATUS"] != "PENDENTE":
            raise ValueError("Apenas ofertas pendentes podem ser canceladas.")
        cur = conn.execute(
            "DELETE FROM OFERTA WHERE ID_OFERTA = ? AND CPF_COMP = ? AND STATUS = 'PENDENTE'",
            (id_oferta, session["cpf"]),
        )
        if cur.rowcount != 1:
            raise ValueError("Não foi possível cancelar esta oferta porque ela já foi processada.")
        conn.commit()
        flash("Oferta cancelada e removida com sucesso.")
    except Exception as exc:
        conn.rollback()
        flash(f"Erro ao cancelar oferta: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index", _tab="compras"))


@app.route("/ofertas/<int:id_oferta>/recusar", methods=["POST"])
def recusar_oferta(id_oferta: int):
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        oferta = conn.execute(
            """SELECT O.STATUS, A.CPF_VEND
               FROM OFERTA O
               JOIN ANUNCIO A ON A.ID_ANUNCIO = O.ID_ANUNCIO
               WHERE O.ID_OFERTA = ?""",
            (id_oferta,),
        ).fetchone()
        if not oferta:
            raise ValueError("Oferta não encontrada ou cancelada pelo comprador.")
        if oferta["CPF_VEND"] != session["cpf"]:
            raise ValueError("Apenas o vendedor pode recusar esta oferta.")
        if oferta["STATUS"] != "PENDENTE":
            raise ValueError("Esta oferta já foi processada.")
        cur = conn.execute(
            "UPDATE OFERTA SET STATUS = 'RECUSADA' WHERE ID_OFERTA = ? AND STATUS = 'PENDENTE'",
            (id_oferta,),
        )
        if cur.rowcount != 1:
            raise ValueError("Esta oferta não está mais disponível para recusa.")
        conn.commit()
        flash("Oferta recusada.")
    except Exception as exc:
        conn.rollback()
        flash(f"Erro ao recusar oferta: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index", _tab="painel"))


@app.route("/vendas", methods=["POST"])
def registrar_venda():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    id_oferta = request.form.get("id_oferta")
    try:
        conn.execute("BEGIN IMMEDIATE")
        id_anuncio = int(request.form["id_anuncio"])
        anuncio = conn.execute(
            "SELECT CPF_VEND, PRECO, STATUS, QUANTIDADE FROM ANUNCIO WHERE ID_ANUNCIO = ?",
            (id_anuncio,),
        ).fetchone()
        if not anuncio:
            raise ValueError("Anúncio não encontrado.")

        if id_oferta:
            if not str(id_oferta).strip().isdigit():
                raise ValueError("Oferta inválida.")
            id_oferta_int = int(id_oferta)
            if anuncio["CPF_VEND"] != session["cpf"]:
                raise ValueError("Apenas o vendedor pode aceitar esta oferta.")

            oferta = conn.execute(
                """SELECT O.CPF_COMP, O.STATUS, O.VALOR, O.QUANTIDADE, C.CPF_COMP AS COMP_VALIDO
                   FROM OFERTA O
                   LEFT JOIN COMPRADOR C ON C.CPF_COMP = O.CPF_COMP
                   WHERE O.ID_OFERTA = ? AND O.ID_ANUNCIO = ?""",
                (id_oferta_int, id_anuncio),
            ).fetchone()
            if not oferta:
                raise ValueError("Oferta inválida: ela não existe mais ou foi cancelada pelo comprador.")
            if oferta["STATUS"] != "PENDENTE":
                raise ValueError(f"Oferta inválida: status atual é '{oferta['STATUS'].lower()}'.")
            if not oferta["COMP_VALIDO"]:
                raise ValueError("Oferta inválida: comprador não encontrado.")
            if oferta["CPF_COMP"] == anuncio["CPF_VEND"]:
                raise ValueError("Oferta inválida: comprador e vendedor não podem ser iguais.")

            valor_total = float(oferta["VALOR"])
            quantidade = int(oferta["QUANTIDADE"])
            if valor_total <= 0 or quantidade < 1:
                raise ValueError("Oferta inválida: valor ou quantidade fora do permitido.")

            if anuncio["STATUS"] != "ATIVO":
                raise ValueError(f"Oferta não pode ser aceita: o anúncio está {anuncio['STATUS'].lower()}.")
            if anuncio["QUANTIDADE"] <= 0:
                raise ValueError("Oferta não pode ser aceita: produto sem estoque disponível.")
            if quantidade > anuncio["QUANTIDADE"]:
                raise ValueError(
                    f"Oferta inválida para o estoque atual: pede {quantidade} un., mas restam {anuncio['QUANTIDADE']}."
                )

            cpf_comp = oferta["CPF_COMP"]
            valor_unit = valor_total / quantidade
        else:
            if anuncio["STATUS"] != "ATIVO" or anuncio["QUANTIDADE"] <= 0:
                raise ValueError("Anúncio não disponível.")
            cpf_comp = session["cpf"]
            if anuncio["CPF_VEND"] == cpf_comp:
                raise ValueError("Você não pode comprar o próprio anúncio.")
            valor_unit = float(anuncio["PRECO"])
            quantidade = int(request.form["quantidade"])
            if quantidade < 1:
                raise ValueError("A quantidade deve ser pelo menos 1.")
            if quantidade > anuncio["QUANTIDADE"]:
                raise ValueError(
                    f"Quantidade solicitada ({quantidade}) maior que a disponível ({anuncio['QUANTIDADE']})."
                )

        nova_qtd = anuncio["QUANTIDADE"] - quantidade
        novo_status = "VENDIDO" if nova_qtd == 0 else "ATIVO"

        if id_oferta:
            cur_oferta = conn.execute(
                "UPDATE OFERTA SET STATUS = 'ACEITA' WHERE ID_OFERTA = ? AND ID_ANUNCIO = ? AND STATUS = 'PENDENTE'",
                (id_oferta_int, id_anuncio),
            )
            if cur_oferta.rowcount != 1:
                raise ValueError("Oferta inválida: ela foi cancelada ou já processada.")

        cur_anuncio = conn.execute(
            """UPDATE ANUNCIO
               SET QUANTIDADE = QUANTIDADE - ?,
                   STATUS = CASE WHEN QUANTIDADE - ? = 0 THEN 'VENDIDO' ELSE 'ATIVO' END
               WHERE ID_ANUNCIO = ? AND STATUS = 'ATIVO' AND QUANTIDADE >= ?""",
            (quantidade, quantidade, id_anuncio, quantidade),
        )
        if cur_anuncio.rowcount != 1:
            raise ValueError("Anúncio indisponível ou estoque insuficiente no momento da confirmação.")

        conn.execute(
            """INSERT INTO VENDA (VALOR_UNIT, QUANTIDADE, STATUS, CPF_COMP, CPF_VEND, ID_ANUNCIO)
               VALUES (?, ?, 'CONCLUIDA', ?, ?, ?)""",
            (valor_unit, quantidade, cpf_comp, anuncio["CPF_VEND"], id_anuncio),
        )
        if id_oferta:
            conn.execute(
                """UPDATE OFERTA SET STATUS = 'RECUSADA'
                   WHERE ID_ANUNCIO = ? AND ID_OFERTA <> ? AND STATUS = 'PENDENTE' AND QUANTIDADE > ?""",
                (id_anuncio, id_oferta_int, nova_qtd),
            )
        else:
            conn.execute(
                """UPDATE OFERTA SET STATUS = 'RECUSADA'
                   WHERE ID_ANUNCIO = ? AND STATUS = 'PENDENTE' AND QUANTIDADE > ?""",
                (id_anuncio, nova_qtd),
            )
        conn.commit()
        flash("Oferta aceita e venda concluída!" if id_oferta else "Compra finalizada com sucesso!")
    except Exception as exc:
        conn.rollback()
        flash(f"Erro ao finalizar compra: {exc}")
    finally:
        conn.close()
    if id_oferta:
        return redirect(url_for("index", _tab="painel"))
    return redirect(_safe_next_anuncio() or url_for("index"))


@app.route("/avaliacoes", methods=["POST"])
def registrar_avaliacao():
    if requer_login():
        return redirect(url_for("login"))
    conn = get_connection()
    try:
        id_venda = int(request.form["id_venda"])
        venda = conn.execute(
            "SELECT CPF_COMP, CPF_VEND, STATUS FROM VENDA WHERE ID_VENDA = ?",
            (id_venda,),
        ).fetchone()
        if not venda or venda["STATUS"] != "CONCLUIDA":
            raise ValueError("Venda não encontrada ou não concluída.")
        if session["cpf"] not in (venda["CPF_COMP"], venda["CPF_VEND"]):
            raise ValueError("Você não participou desta venda.")
        conn.execute(
            "INSERT INTO AVALIACAO (ID_VENDA, CPF_AVALIADOR, NOTA, COMENTARIO) VALUES (?, ?, ?, ?)",
            (
                id_venda,
                session["cpf"],
                float(request.form["nota"]),
                request.form["comentario"],
            ),
        )
        conn.commit()
        flash("Avaliação publicada!")
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            flash("Você já avaliou esta compra.")
        else:
            flash(f"Erro ao avaliar: {exc}")
    finally:
        conn.close()
    return redirect(url_for("index", _tab="compras"))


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
