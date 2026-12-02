INSERT INTO USUARIO (CPF, NOME, EMAIL, RUA, CIDADE, ESTADO, CEP) VALUES
('11111111111', 'Ana Silva', 'ana@email.com', 'Rua Augusta, 100', 'São Paulo', 'SP', '01305-000'),
('22222222222', 'Bruno Costa', 'bruno@email.com', 'Av. Paulista, 500', 'São Paulo', 'SP', '01310-000'),
('33333333333', 'Carla Mendes', 'carla@email.com', 'Rua Vergueiro, 200', 'São Paulo', 'SP', '01504-000'),
('44444444444', 'Diego Rocha', 'diego@email.com', 'Av. Brasil, 800', 'Campinas', 'SP', '13073-000'),
('55555555555', 'Eduardo Martins', 'eduardo@email.com', 'Rua Coronel Oliveira Lima, 320', 'Santo André', 'SP', '09010-000'),
('66666666666', 'Fernanda Lima', 'fernanda@email.com', 'Rua dos Pinheiros, 410', 'São Paulo', 'SP', '05422-001'),
('77777777777', 'Gabriel Almeida', 'gabriel@email.com', 'Av. dos Autonomistas, 1500', 'Osasco', 'SP', '06020-010'),
('88888888888', 'Helena Souza', 'helena@email.com', 'Rua Marechal Deodoro, 980', 'São Bernardo do Campo', 'SP', '09710-010'),
('99999999999', 'Igor Ferreira', 'igor@email.com', 'Av. Paulo Faccini, 640', 'Guarulhos', 'SP', '07111-000'),
('10101010101', 'Juliana Ribeiro', 'juliana@email.com', 'Alameda dos Maracatins, 750', 'São Paulo', 'SP', '04089-011');

INSERT INTO USUARIO_TELEFONE (CPF_USU, TELEFONE) VALUES
('11111111111', '(11) 99999-1111'),
('11111111111', '(11) 3333-1111'),
('22222222222', '(11) 98888-2222'),
('33333333333', '(11) 97777-3333'),
('44444444444', '(19) 96666-4444'),
('55555555555', '(11) 95555-5555'),
('66666666666', '(11) 94444-6666'),
('77777777777', '(11) 93333-7777'),
('88888888888', '(11) 92222-8888'),
('99999999999', '(11) 91111-9999'),
('10101010101', '(11) 99876-1010');

-- Especialização O (Overlapping): usuários podem atuar como comprador e vendedor
INSERT INTO COMPRADOR (CPF_COMP) VALUES
('11111111111'), ('22222222222'), ('33333333333'), ('44444444444'), ('55555555555'),
('66666666666'), ('77777777777'), ('88888888888'), ('99999999999'), ('10101010101');

INSERT INTO VENDEDOR (CPF_VEND) VALUES
('11111111111'), ('22222222222'), ('33333333333'), ('44444444444'), ('55555555555'),
('66666666666'), ('77777777777'), ('88888888888'), ('99999999999'), ('10101010101');

INSERT INTO CATEGORIA (NOME, DESCRICAO) VALUES
('Eletrônicos', 'Celulares, notebooks, monitores e periféricos'),
('Móveis', 'Cadeiras, mesas, escrivaninhas e estantes'),
('Esportes', 'Bicicletas, musculação e equipamentos esportivos'),
('Games', 'Consoles, controles, jogos e acessórios gamer'),
('Eletrodomésticos', 'Cafeteiras, fritadeiras e eletroportáteis'),
('Livros', 'Livros técnicos, literatura e coleções'),
('Instrumentos Musicais', 'Violões, teclados e instrumentos acústicos');

INSERT INTO ANUNCIO (TITULO, DESCRICAO, PRECO, QUANTIDADE, STATUS, CIDADE, REGIAO, ESTADO, CEP, LATITUDE, LONGITUDE, CPF_VEND, COD_CAT) VALUES
-- Eletrônicos (1..12)
('Notebook Dell i7', '16GB RAM, SSD 512GB, ótimo estado', 3200.00, 3, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01305-000', -23.5535, -46.6525, '11111111111', 1),
('Notebook Lenovo Ryzen 7', '16GB RAM, SSD 512GB, pouco uso', 3100.00, 2, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01310-000', -23.5614, -46.6559, '22222222222', 1),
('Monitor LG 27 4K', 'Monitor IPS UHD seminovo com cabo HDMI', 1400.00, 4, 'ATIVO', 'São Paulo', 'Sul', 'SP', '01504-000', -23.5700, -46.6400, '33333333333', 1),
('Notebook Acer Nitro 5', 'GTX 1650, 16GB RAM, ideal para jogos', 3400.00, 2, 'ATIVO', 'Campinas', 'Interior', 'SP', '13073-000', -22.8900, -47.0600, '44444444444', 1),
('Notebook Asus VivoBook i5', '8GB RAM, SSD 256GB, tela Full HD 15.6"', 2850.00, 3, 'ATIVO', 'São Paulo', 'Oeste', 'SP', '05422-001', -23.5642, -46.6889, '66666666666', 1),
('MacBook Air M1 256GB', 'Bateria 94%, caixa original e carregador', 3800.00, 1, 'ATIVO', 'São Paulo', 'Sul', 'SP', '04089-011', -23.6032, -46.6624, '10101010101', 1),
('Monitor Samsung Odyssey 24', '144Hz 1ms, painel VA, perfeito para FPS', 1250.00, 3, 'ATIVO', 'Santo André', 'ABC', 'SP', '09010-000', -23.6639, -46.5383, '55555555555', 1),
('Tablet Samsung Galaxy Tab S6', '128GB com S-Pen e capa teclado', 1550.00, 2, 'ATIVO', 'Osasco', 'Oeste Metrop.', 'SP', '06020-010', -23.5325, -46.7917, '77777777777', 1),
('Fone Sony WH-1000XM4', 'Cancelamento de ruído ativo, estojo original', 980.00, 2, 'ATIVO', 'São Bernardo do Campo', 'ABC', 'SP', '09710-010', -23.6914, -46.5646, '88888888888', 1),
('Teclado Mecânico Keychron K2', 'Switch Brown, layout ABNT/US Bluetooth', 420.00, 5, 'ATIVO', 'Guarulhos', 'Norte Metrop.', 'SP', '07111-000', -23.4543, -46.5337, '99999999999', 1),
('Mouse Logitech MX Master 3', 'Sem fio USB-C, sensor de alta precisão', 360.00, 4, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01305-000', -23.5535, -46.6525, '11111111111', 1),
('Webcam Logitech C920 Full HD', '1080p 30fps, microfone estéreo integrado', 310.00, 0, 'VENDIDO', 'São Paulo', 'Oeste', 'SP', '05422-001', -23.5642, -46.6889, '66666666666', 1),

-- Móveis (13..17)
('Cadeira Ergonômica Mesh', 'Tela mesh respirável com ajuste lombar', 750.00, 5, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01305-000', -23.5535, -46.6525, '11111111111', 2),
('Escrivaninha Industrial 140cm', 'Tampo MDF amadeirado e estrutura metálica', 680.00, 3, 'ATIVO', 'Santo André', 'ABC', 'SP', '09010-000', -23.6639, -46.5383, '55555555555', 2),
('Cadeira Gamer ThunderX3', 'Reclinável 180 graus, almofadas inclusas', 850.00, 2, 'ATIVO', 'Osasco', 'Oeste Metrop.', 'SP', '06020-010', -23.5325, -46.7917, '77777777777', 2),
('Estante Livreiro 5 Prateleiras', 'Madeira clara, ótimo estado de conservação', 420.00, 4, 'ATIVO', 'São Paulo', 'Sul', 'SP', '01504-000', -23.5700, -46.6400, '33333333333', 2),
('Mesa de Jantar 4 Lugares', 'Madeira maciça, acompanha 4 cadeiras', 790.00, 1, 'PAUSADO', 'São Bernardo do Campo', 'ABC', 'SP', '09710-010', -23.6914, -46.5646, '88888888888', 2),

-- Esportes (18..22)
('Bicicleta Aro 29 Freio Hidráulico', 'Quadro alumínio tamanho 17, 21 marchas', 1200.00, 3, 'ATIVO', 'São Paulo', 'Sul', 'SP', '01504-000', -23.5700, -46.6400, '33333333333', 3),
('Bicicleta Urbana Caloi 29', 'Revisada recentemente, acompanha cadeado', 1100.00, 2, 'ATIVO', 'Guarulhos', 'Norte Metrop.', 'SP', '07111-000', -23.4543, -46.5337, '99999999999', 3),
('Kit Halteres Emborrachados 20kg', 'Barras rosqueáveis e anilhas variadas', 280.00, 6, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01310-000', -23.5614, -46.6559, '22222222222', 3),
('Patins Inline Profissional', 'Tamanho 40-41, rolamento ABEC-9', 340.00, 2, 'ATIVO', 'Campinas', 'Interior', 'SP', '13073-000', -22.8900, -47.0600, '44444444444', 3),
('Esteira Dobrável Elétrica', 'Velocidade até 12 km/h, painel digital', 1350.00, 1, 'ATIVO', 'São Paulo', 'Sul', 'SP', '04089-011', -23.6032, -46.6624, '10101010101', 3),

-- Games (23..27)
('PlayStation 5 Slim 1TB', 'Edição com leitor, 1 controle DualSense', 3250.00, 2, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01310-000', -23.5614, -46.6559, '22222222222', 4),
('Xbox Series S 512GB', 'Na caixa com cabos e controle original', 1950.00, 3, 'ATIVO', 'Osasco', 'Oeste Metrop.', 'SP', '06020-010', -23.5325, -46.7917, '77777777777', 4),
('Nintendo Switch OLED', 'Tela 7 polegadas, película aplicada + case', 2150.00, 2, 'ATIVO', 'São Paulo', 'Sul', 'SP', '04089-011', -23.6032, -46.6624, '10101010101', 4),
('Controle DualSense Branco', 'Original Sony, sem drift nos analógicos', 310.00, 5, 'ATIVO', 'Campinas', 'Interior', 'SP', '13073-000', -22.8900, -47.0600, '44444444444', 4),
('Headset Gamer HyperX Cloud II', 'Som 7.1 virtual, microfone removível', 350.00, 4, 'ATIVO', 'Santo André', 'ABC', 'SP', '09010-000', -23.6639, -46.5383, '55555555555', 4),

-- Eletrodomésticos (28..31)
('Cafeteira Espresso Nespresso', '110V, modelo Essenza Mini preta', 420.00, 4, 'ATIVO', 'São Paulo', 'Oeste', 'SP', '05422-001', -23.5642, -46.6889, '66666666666', 5),
('Fritadeira AirFryer 4L Mondial', 'Cesto antiaderente, 1500W, pouco uso', 360.00, 5, 'ATIVO', 'São Bernardo do Campo', 'ABC', 'SP', '09710-010', -23.6914, -46.5646, '88888888888', 5),
('Aspirador Robô Multilaser', 'Bateria 2h, função varrer e passar pano', 450.00, 3, 'ATIVO', 'Guarulhos', 'Norte Metrop.', 'SP', '07111-000', -23.4543, -46.5337, '99999999999', 5),
('Micro-ondas Electrolux 31L', 'Painel integrado inox, 110V', 490.00, 0, 'VENDIDO', 'Santo André', 'ABC', 'SP', '09010-000', -23.6639, -46.5383, '55555555555', 5),

-- Livros (32..35)
('Sistemas de Banco de Dados', 'Elmasri & Navathe, 6ª edição, sem grifos', 180.00, 4, 'ATIVO', 'São Paulo', 'Sul', 'SP', '04089-011', -23.6032, -46.6624, '10101010101', 6),
('Código Limpo — Robert Martin', 'Edição em português, capa em ótimo estado', 85.00, 6, 'ATIVO', 'São Paulo', 'Oeste', 'SP', '05422-001', -23.5642, -46.6889, '66666666666', 6),
('Entendendo Algoritmos', 'Aditya Bhargava, guia ilustrado de algoritmos', 75.00, 5, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01310-000', -23.5614, -46.6559, '22222222222', 6),
('Box O Senhor dos Anéis', '3 volumes capa dura, edição de colecionador', 150.00, 3, 'ATIVO', 'São Paulo', 'Sul', 'SP', '01504-000', -23.5700, -46.6400, '33333333333', 6),

-- Instrumentos Musicais (36..38)
('Violão Eletroacústico Tagima', 'Cordas de aço, afinador embutido e capa', 690.00, 2, 'ATIVO', 'São Bernardo do Campo', 'ABC', 'SP', '09710-010', -23.6914, -46.5646, '88888888888', 7),
('Teclado Arranjador Casio CT-S300', '61 teclas sensitivas, acompanha fonte', 780.00, 2, 'ATIVO', 'Guarulhos', 'Norte Metrop.', 'SP', '07111-000', -23.4543, -46.5337, '99999999999', 7),
('Ukulele Concert Mahogany', 'Madeira mogno com bag acolchoada', 290.00, 3, 'ATIVO', 'São Paulo', 'Centro', 'SP', '01305-000', -23.5535, -46.6525, '11111111111', 7);

INSERT INTO OFERTA (VALOR, QUANTIDADE, DATA_HORA, STATUS, CPF_COMP, ID_ANUNCIO) VALUES
(3000.00, 1, '2026-10-04 10:00:00', 'ACEITA',   '22222222222', 1),
(1300.00, 1, '2026-11-15 14:30:00', 'PENDENTE', '11111111111', 3),
(2700.00, 1, '2026-11-18 09:20:00', 'PENDENTE', '55555555555', 5),
(1350.00, 2, '2026-11-20 16:40:00', 'PENDENTE', '77777777777', 13),
(620.00,  2, '2026-11-21 11:15:00', 'RECUSADA', '99999999999', 26),
(580.00,  2, '2026-11-22 18:05:00', 'PENDENTE', '11111111111', 26),
(650.00,  1, '2026-11-24 13:50:00', 'PENDENTE', '33333333333', 36),
(2000.00, 1, '2026-11-25 19:10:00', 'PENDENTE', '66666666666', 25),
(3600.00, 1, '2026-11-27 10:30:00', 'RECUSADA', '44444444444', 6),
(720.00,  2, '2026-11-28 15:00:00', 'PENDENTE', '22222222222', 28),
(1000.00, 1, '2026-11-29 17:45:00', 'PENDENTE', '88888888888', 19),
(290.00,  1, '2026-10-14 08:30:00', 'ACEITA',   '11111111111', 12),
(460.00,  1, '2026-10-28 14:00:00', 'ACEITA',   '77777777777', 31),
(640.00,  2, '2026-11-30 20:10:00', 'PENDENTE', '10101010101', 29);

INSERT INTO VENDA (DATA_HORA, VALOR_UNIT, QUANTIDADE, STATUS, CPF_COMP, CPF_VEND, ID_ANUNCIO) VALUES
('2026-10-05 11:00:00', 3000.00, 1, 'CONCLUIDA', '22222222222', '11111111111', 1),
('2026-10-15 09:45:00', 290.00,  1, 'CONCLUIDA', '11111111111', '66666666666', 12),
('2026-10-20 15:00:00', 750.00,  2, 'CONCLUIDA', '33333333333', '11111111111', 13),
('2026-10-29 16:20:00', 460.00,  1, 'CONCLUIDA', '77777777777', '55555555555', 31),
('2026-11-02 09:30:00', 3100.00, 1, 'CONCLUIDA', '11111111111', '22222222222', 2),
('2026-11-05 14:15:00', 1250.00, 2, 'CONCLUIDA', '66666666666', '55555555555', 7),
('2026-11-08 17:40:00', 85.00,   3, 'CONCLUIDA', '44444444444', '66666666666', 33),
('2026-11-10 10:25:00', 3250.00, 1, 'CONCLUIDA', '99999999999', '22222222222', 23),
('2026-11-12 18:10:00', 1400.00, 1, 'CONCLUIDA', '22222222222', '33333333333', 3),
('2026-11-14 13:05:00', 680.00,  2, 'CONCLUIDA', '88888888888', '55555555555', 14),
('2026-11-16 11:50:00', 1950.00, 1, 'CONCLUIDA', '10101010101', '77777777777', 24),
('2026-11-18 19:30:00', 75.00,   2, 'CONCLUIDA', '33333333333', '22222222222', 34),
('2026-11-20 16:45:00', 1200.00, 1, 'CONCLUIDA', '44444444444', '33333333333', 18),
('2026-11-21 15:10:00', 280.00,  3, 'CONCLUIDA', '55555555555', '22222222222', 20),
('2026-11-22 10:00:00', 360.00,  2, 'CONCLUIDA', '77777777777', '88888888888', 29),
('2026-11-23 14:20:00', 420.00,  2, 'CONCLUIDA', '11111111111', '99999999999', 10),
('2026-11-24 09:05:00', 180.00,  2, 'CONCLUIDA', '22222222222', '10101010101', 32),
('2026-11-25 12:00:00', 3400.00, 1, 'CONCLUIDA', '11111111111', '44444444444', 4),
('2026-11-26 17:30:00', 690.00,  1, 'CONCLUIDA', '66666666666', '88888888888', 36),
('2026-11-27 11:40:00', 420.00,  2, 'CONCLUIDA', '99999999999', '66666666666', 28),
('2026-11-28 16:15:00', 350.00,  2, 'CONCLUIDA', '10101010101', '55555555555', 27),
('2026-11-29 13:55:00', 780.00,  1, 'CONCLUIDA', '33333333333', '99999999999', 37),
('2026-11-30 18:40:00', 290.00,  2, 'CONCLUIDA', '55555555555', '11111111111', 38),
('2026-12-01 10:15:00', 450.00,  1, 'CONCLUIDA', '88888888888', '99999999999', 30);

-- Avaliações mútuas (comprador avalia vendedor e vendedor avalia comprador)
INSERT INTO AVALIACAO (ID_VENDA, CPF_AVALIADOR, NOTA, COMENTARIO, DATA_HORA) VALUES
(1,  '22222222222', 5.0, 'Excelente vendedora, notebook impecável', '2026-10-06 10:00:00'),
(1,  '11111111111', 5.0, 'Comprador pontual na retirada', '2026-10-06 10:05:00'),
(2,  '11111111111', 4.8, 'Webcam funcionando perfeitamente', '2026-10-16 11:00:00'),
(3,  '33333333333', 4.5, 'Cadeiras muito confortáveis', '2026-10-21 12:00:00'),
(4,  '77777777777', 4.7, 'Micro-ondas bem conservado e limpo', '2026-10-30 09:30:00'),
(5,  '11111111111', 4.0, 'Bom produto, entrega rápida', '2026-11-03 14:00:00'),
(6,  '66666666666', 4.9, 'Monitores sem dead pixel, recomendo', '2026-11-06 16:00:00'),
(7,  '44444444444', 5.0, 'Livros novos e bem embalados', '2026-11-09 10:20:00'),
(8,  '99999999999', 4.6, 'PS5 conforme anunciado', '2026-11-11 18:00:00'),
(9,  '22222222222', 5.0, 'Monitor perfeito', '2026-11-13 09:00:00'),
(10, '88888888888', 4.5, 'Escrivaninhas firmes e fáceis de montar', '2026-11-15 12:30:00'),
(11, '10101010101', 3.5, 'Console bom, mas caixa veio amassada', '2026-11-17 15:40:00'),
(12, '33333333333', 4.5, 'Ótima leitura, envio no prazo', '2026-11-19 08:50:00'),
(13, '44444444444', 4.8, 'Bike bem conservada', '2026-11-21 11:00:00'),
(14, '55555555555', 4.2, 'Halteres bem acabados', '2026-11-22 09:15:00'),
(15, '77777777777', 5.0, 'AirFryer praticamente nova', '2026-11-23 13:00:00'),
(16, '11111111111', 4.0, 'Teclado ótimo, demorou um pouco na resposta', '2026-11-24 10:10:00'),
(17, '22222222222', 5.0, 'Livros essenciais para BD1!', '2026-11-25 14:00:00'),
(18, '11111111111', 2.5, 'Demorou bastante para responder', '2026-11-26 17:00:00'),
(19, '66666666666', 4.8, 'Violão afinado e sem riscos', '2026-11-27 12:20:00'),
(20, '99999999999', 5.0, 'Cafeteiras funcionando 100%', '2026-11-28 16:00:00'),
(21, '10101010101', 4.7, 'Headsets excelentes', '2026-11-29 10:00:00'),
(22, '33333333333', 4.3, 'Teclado musical muito bom', '2026-11-30 15:00:00'),
(23, '55555555555', 5.0, 'Ukulele lindíssimo, ótimo atendimento', '2026-12-01 09:30:00'),
(23, '11111111111', 5.0, 'Excelente comprador', '2026-12-01 09:45:00'),
(24, '88888888888', 3.0, 'Aspirador cumpre o básico, bateria mediana', '2026-12-01 19:00:00');
