INSERT INTO USUARIO (CPF, NOME, EMAIL, RUA, CIDADE, ESTADO, CEP) VALUES
('11111111111', 'Ana Silva', 'ana@email.com', 'Rua Augusta, 100', 'São Paulo', 'SP', '01305-000'),
('22222222222', 'Bruno Costa', 'bruno@email.com', 'Av. Paulista, 500', 'São Paulo', 'SP', '01310-000'),
('33333333333', 'Carla Mendes', 'carla@email.com', 'Rua Vergueiro, 200', 'São Paulo', 'SP', '01504-000'),
('44444444444', 'Diego Rocha', 'diego@email.com', 'Av. Brasil, 800', 'Campinas', 'SP', '13073-000');

INSERT INTO USUARIO_TELEFONE (CPF_USU, TELEFONE) VALUES
('11111111111', '(11) 99999-1111'),
('11111111111', '(11) 3333-1111'),
('22222222222', '(11) 98888-2222'),
('33333333333', '(11) 97777-3333'),
('44444444444', '(19) 96666-4444');

-- Especialização O (Overlapping): usuários podem ser comprador e vendedor simultaneamente
INSERT INTO COMPRADOR (CPF_COMP) VALUES ('11111111111'), ('22222222222'), ('33333333333'), ('44444444444');
INSERT INTO VENDEDOR (CPF_VEND) VALUES ('11111111111'), ('22222222222'), ('33333333333'), ('44444444444');

INSERT INTO CATEGORIA (NOME, DESCRICAO) VALUES
('Eletrônicos', 'Celulares, notebooks e acessórios'),
('Móveis', 'Cadeiras, mesas e estantes'),
('Esportes', 'Bicicletas e equipamentos esportivos');

INSERT INTO ANUNCIO (TITULO, DESCRICAO, PRECO, STATUS, CIDADE, REGIAO, ESTADO, CEP, LATITUDE, LONGITUDE, CPF_VEND, COD_CAT) VALUES
('Notebook Dell i7', '16GB RAM, SSD 512GB, ótimo estado', 3200.00, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01305-000', -23.5535, -46.6525, '11111111111', 1),
('Notebook Lenovo Ryzen 7', '16GB RAM, pouco uso', 3100.00, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01310-000', -23.5614, -46.6559, '22222222222', 1),
('Monitor LG 27 4K', 'Monitor IPS UHD seminovo', 1400.00, 'ATIVO', 'São Paulo', 'Sul', 'SP', '01504-000', -23.5700, -46.6400, '33333333333', 1),
('Notebook Acer Nitro', 'GTX 1650, ideal para jogos', 3400.00, 'ATIVO', 'Campinas', 'Interior', 'SP', '13073-000', -22.8900, -47.0600, '44444444444', 1),
('Cadeira Ergonômica', 'Tela mesh com ajuste lombar', 750.00, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01305-000', -23.5535, -46.6525, '11111111111', 2),
('Bicicleta Aro 29', 'Freio a disco hidráulico', 1200.00, 'ATIVO', 'São Paulo', 'Sul', 'SP', '01504-000', -23.5700, -46.6400, '33333333333', 3);

INSERT INTO OFERTA (VALOR, DATA_HORA, STATUS, CPF_COMP, ID_ANUNCIO) VALUES
(3000.00, '2026-11-10 10:00:00', 'ACEITA', '22222222222', 1),
(1300.00, '2026-11-15 14:30:00', 'PENDENTE', '11111111111', 3);

INSERT INTO VENDA (DATA_HORA, VALOR_UNIT, QUANTIDADE, STATUS, CPF_COMP, CPF_VEND, ID_ANUNCIO) VALUES
('2026-10-05 11:00:00', 3200.00, 1, 'CONCLUIDA', '22222222222', '11111111111', 1),
('2026-10-20 15:00:00', 750.00, 2, 'CONCLUIDA', '33333333333', '11111111111', 5),
('2026-11-02 09:30:00', 3100.00, 1, 'CONCLUIDA', '11111111111', '22222222222', 2),
('2026-11-12 18:10:00', 1400.00, 1, 'CONCLUIDA', '22222222222', '33333333333', 3),
('2026-11-20 16:45:00', 1200.00, 1, 'CONCLUIDA', '44444444444', '33333333333', 6),
('2026-11-25 12:00:00', 3400.00, 1, 'CONCLUIDA', '11111111111', '44444444444', 4);

-- Avaliações mútuas (comprador avalia vendedor e vendedor avalia comprador)
INSERT INTO AVALIACAO (ID_VENDA, CPF_AVALIADOR, NOTA, COMENTARIO, DATA_HORA) VALUES
(1, '22222222222', 5.0, 'Excelente vendedora, notebook impecável', '2026-10-06 10:00:00'),
(1, '11111111111', 5.0, 'Comprador pontual', '2026-10-06 10:05:00'),
(2, '33333333333', 4.5, 'Cadeiras muito boas', '2026-10-21 12:00:00'),
(3, '11111111111', 4.0, 'Bom produto, entrega rápida', '2026-11-03 14:00:00'),
(4, '22222222222', 5.0, 'Monitor perfeito', '2026-11-13 09:00:00'),
(5, '44444444444', 4.8, 'Bike bem conservada', '2026-11-21 11:00:00'),
(6, '11111111111', 2.5, 'Demorou para responder', '2026-11-26 17:00:00');
