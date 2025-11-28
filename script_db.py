from app import db, app, Barbeiro
from sqlalchemy import inspect

with app.app_context():
    db.create_all()                    # cria as tabelas se ainda não existirem
    inspector = inspect(db.engine)
    print("Tabelas:", inspector.get_table_names())
    b = Barbeiro(nome='Jonathas')    # testar inserção
    db.session.add(b)
    db.session.commit()
    print("Barbeiros:", Barbeiro.query.all())