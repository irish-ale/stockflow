SET client_encoding = 'UTF8';

INSERT INTO roles (code, name) VALUES
    ('admin', 'Администратор'),
    ('director', 'Руководитель'),
    ('purchase_manager', 'Менеджер по закупкам'),
    ('sales_manager', 'Менеджер по продажам'),
    ('warehouse_keeper', 'Кладовщик');

INSERT INTO units (short_name, full_name) VALUES
    ('шт', 'Штука'),
    ('кг', 'Килограмм'),
    ('г', 'Грамм'),
    ('л', 'Литр'),
    ('мл', 'Миллилитр'),
    ('м', 'Метр'),
    ('упак', 'Упаковка'),
    ('кор', 'Коробка'),
    ('компл', 'Комплект');