from spaapp import app
from spaapp import index
from spaapp import admin

if __name__ == '__main__':
    with app.app_context():
        from sqlalchemy import inspect, text
        from spaapp import db
        db.create_all()
        # Bổ sung các cột tính thuế/giảm giá cho CSDL đã tồn tại.
        inspector = inspect(db.engine)
        tables = set(inspector.get_table_names())
        migrations = {
            'receipt': {
                'subtotal': 'FLOAT DEFAULT 0', 'discount_percent': 'FLOAT DEFAULT 0',
                'discount_amount': 'FLOAT DEFAULT 0', 'vat_rate': 'FLOAT DEFAULT 10',
                'vat_amount': 'FLOAT DEFAULT 0', 'discount_code': 'VARCHAR(40)'
            },
            'booking': {'discount_code': 'VARCHAR(40)'},
            'spa_setting': {
                'promotion_code': "VARCHAR(40) DEFAULT 'SERENITY20'",
                'promotion_percent': 'FLOAT DEFAULT 20'
            }
        }
        for table, columns in migrations.items():
            if table in tables:
                existing = {c['name'] for c in inspector.get_columns(table)}
                for name, sql_type in columns.items():
                    if name not in existing:
                        db.session.execute(text(f'ALTER TABLE {table} ADD COLUMN {name} {sql_type}'))
        db.session.commit()
        app.run(debug=True)