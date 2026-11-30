PROJETO MARKETPLACE - BANCO DE DADOS 1

Conteúdo do pacote:
1. Código da aplicação:
   - app.py: servidor web Flask com as rotas transacionais e painel dos 11 requisitos
   - queries.py: consultas SQL puras dos Requisitos Funcionais 1 a 11
   - db.py: conexão SQLite, ativação de FOREIGN KEYS e função Haversine
   - templates/index.html: interface web simples e funcional
   - requirements.txt: dependências Python (Flask)

2. Banco de dados embutido:
   - marketplace.db: banco SQLite pré-criado e populado pronto para uso

3. Arquivos para criação e carga inicial do banco de dados:
   - schema.sql: script DDL com todas as 9 tabelas, PKs, FKs e constraints
   - seed.sql: script DML com dados iniciais para teste
   - criar_banco.py: script executável em Python que roda schema.sql e seed.sql para gerar/resetar o marketplace.db

Como executar:
1. pip install -r requirements.txt
2. (Opcional, para recriar o banco do zero): python criar_banco.py
3. python app.py
4. Abrir http://127.0.0.1:5000 no navegador
