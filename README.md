# MarketHub — Banco de Dados 1

Simulação de marketplace relacional desenvolvida para a disciplina **ACH2004 — Bancos de Dados 1** (USP, 2026).

---

## Estrutura do projeto

```
bd1-ach2004/
└── src/
    ├── app.py              # Servidor Flask — rotas transacionais e painel
    ├── queries.py          # Consultas SQL dos 11 Requisitos Funcionais
    ├── db.py               # Conexão SQLite, FOREIGN KEYS e função Haversine
    ├── criar_banco.py      # Script para recriar/resetar o banco
    ├── schema.sql          # DDL — 9 tabelas, PKs, FKs e constraints
    ├── seed.sql            # DML — dados iniciais para teste
    ├── marketplace.db      # Banco SQLite pré-populado
    ├── requirements.txt    # Dependências Python
    └── templates/
        └── index.html      # Interface web
```

---

## Como executar

### Ubuntu / Linux

**1. Instalar dependências do sistema**

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

**2. Entrar na pasta `src/`**

```bash
cd bd1-ach2004/src
```

**3. Criar e ativar o ambiente virtual**

```bash
python3 -m venv venv
source venv/bin/activate
```

> O prompt do terminal vai mudar para indicar que o ambiente está ativo: `(venv) $`

**4. Instalar as dependências**

```bash
pip install -r requirements.txt
```

**5. Iniciar o servidor**

```bash
python3 app.py
```

**6. Abrir no navegador:** [http://127.0.0.1:5000](http://127.0.0.1:5000)

Para encerrar: `Ctrl+C` — Para sair do venv: `deactivate`

---

### Windows

**1. Instalar o Python**

Baixe e instale o Python 3 em [python.org/downloads](https://www.python.org/downloads/).

> Durante a instalação, marque a opção **"Add Python to PATH"**.

**2. Abrir o terminal na pasta `src/`**

Abra o Prompt de Comando (cmd) ou o PowerShell e navegue até a pasta:

```cmd
cd caminho\para\bd1-ach2004\src
```

**3. Criar e ativar o ambiente virtual**

```cmd
python -m venv venv
venv\Scripts\activate
```

> No PowerShell, caso apareça erro de permissão, execute antes:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**4. Instalar as dependências**

```cmd
pip install -r requirements.txt
```

**5. Iniciar o servidor**

```cmd
python app.py
```

**6. Abrir no navegador:** [http://127.0.0.1:5000](http://127.0.0.1:5000)

Para encerrar: `Ctrl+C` — Para sair do venv: `deactivate`

---

## Resetar o banco de dados

O banco já vem pré-populado (`marketplace.db`). Para recriá-lo do zero a partir dos scripts SQL:

```bash
# Linux
python3 criar_banco.py

# Windows
python criar_banco.py
```

Também é possível resetar diretamente pela interface web, clicando em **Resetar Banco** no canto superior direito.

---

## Requisitos Funcionais implementados

| RF | Descrição |
|----|-----------|
| RF 1 | Reputação dos vendedores com peso maior para avaliações recentes |
| RF 2 | Sugestão de até X anúncios semelhantes por categoria, preço e raio |
| RF 3 | Consolidação de atividades do usuário no período |
| RF 4 | Top X vendedores por categoria (quantidade + reputação) |
| RF 5 | Painel de precificação — preço médio por categoria e região |
| RF 6 | X melhores e Y piores vendedores avaliados no período |
| RF 7 | Busca de anúncios por palavra-chave, categoria, preço e raio |
| RF 8 | Resultados de vendas por categoria no período |
| RF 9 | Total de vendas por vendedor dentro de uma categoria |
| RF 10 | Compras e gastos por cliente e categoria no período |
| RF 11 | X produtos mais vendidos e Y menos vendidos por categoria |

---

## Integrantes

| Nome | NUSP |
|------|------|
| Elias Mateus Teixeira Rodrigues | 14567482 |
| Enzo Victorino Gonçalves | 14568497 |
| Kawe da Cruz Gomes | 11838839 |
| Laura Pozza | 13853910 |
| Kevyn Thomas | 14586532 |
