from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os 

# 1. Configuração do Flask
app = Flask(__name__) # CORRIGIDO: __name__

# 2. Configurar a URI do Banco de Dados (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 3. Inicializar o Banco de Dados
db = SQLAlchemy(app) 

# =======================================================
# MODELOS (CLASSES) DO BANCO DE DADOS
# =======================================================

class Barbeiro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), nullable=False)
    agendamentos = db.relationship('Agendamento', backref='barbeiro', lazy=True)

    def __repr__(self): # CORRIGIDO: __repr__
        return f"Barbeiro('{self.nome}')"

class Agendamento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cliente_nome = db.Column(db.String(100), nullable=False)
    data_hora = db.Column(db.DateTime, nullable=False) # Armazenar data e hora
    servico = db.Column(db.String(50), nullable=False)
    barbeiro_id = db.Column(db.Integer, db.ForeignKey('barbeiro.id'), nullable=False)

    def __repr__(self): # CORRIGIDO: __repr__
        return f"Agendamento('{self.cliente_nome}', '{self.data_hora}')"


# =======================================================
# ROTAS DO FLASK
# =======================================================

# ROTA 1: PÁGINA INICIAL
@app.route('/')
def index():
    barbeiros = Barbeiro.query.all()
    return render_template('index.html', barbeiros=barbeiros)


# ROTA 2: VERIFICAR DISPONIBILIDADE (JSON/API)
@app.route('/api/disponibilidade', methods=['POST'])
def disponibilidade():
    # Recebe a data no formato AAAA-MM-DD (do input type="date")
    data_selecionada = request.json.get('data') 
    barbeiro_id_str = request.json.get('barbeiro_id') # Recebe como string

    if not data_selecionada or not barbeiro_id_str:
        return jsonify({'erro': 'Dados incompletos'}), 400

    try:
        # Tenta converter o ID para inteiro para usar no filtro
        barbeiro_id = int(barbeiro_id_str)
        
        # CONVERSÃO 1: Usamos %Y-%m-%d
        data_inicio = datetime.strptime(data_selecionada, '%Y-%m-%d')
        data_fim = data_inicio + timedelta(days=1)
        
        # Horário de trabalho: 9h às 18h
        hora_atual = data_inicio.replace(hour=9, minute=0, second=0, microsecond=0)
        
        agendamentos_ocupados = Agendamento.query.filter(
            Agendamento.barbeiro_id == barbeiro_id, # Usando o ID inteiro
            Agendamento.data_hora >= data_inicio,
            Agendamento.data_hora < data_fim
        ).all()

        TODOS_SLOTS = []
        # O ciclo deve ir até a HORA ANTES das 18h (ou seja, 17:00)
        while hora_atual.hour < 18:
            slot_str = hora_atual.strftime('%H:%M')
            
            # Verifica se há agendamento que se sobrepõe
            # Assume que cada corte dura 60 minutos
            esta_ocupado = any(
                # Agendamento começa antes ou no slot E termina depois do slot
                (a.data_hora <= hora_atual < a.data_hora + timedelta(minutes=60)) 
                for a in agendamentos_ocupados
            )

            # Verifica se o horário já passou (para hoje)
            if data_inicio.date() == datetime.now().date() and hora_atual <= datetime.now():
                esta_ocupado = True
                
            if not esta_ocupado:
                TODOS_SLOTS.append(slot_str)
            
            hora_atual += timedelta(minutes=60)
            
        return jsonify({'disponiveis': TODOS_SLOTS})

    except ValueError:
        return jsonify({'erro': 'Formato de data ou ID inválido.'}), 400
    except Exception as e:
        return jsonify({'erro': str(e)}), 500


# ROTA 3: SALVAR O AGENDAMENTO (Formulário)
@app.route('/agendar', methods=['POST'])
def agendar():
    cliente_nome = request.form.get('cliente_nome')
    barbeiro_id_str = request.form.get('barbeiro_id')
    
    # Recebe a data no formato AAAA-MM-DD (do input type="date")
    data_str_aaaammdd = request.form.get('data') 
    hora_str = request.form.get('hora')
    
    servico = 'Corte' 

    # Combina data (AAAA-MM-DD) e hora (HH:MM)
    data_hora_combinada = f'{data_str_aaaammdd} {hora_str}'
    
    try:
        # CONVERSÃO 2: Usamos %Y-%m-%d %H:%M para o formato AAAA-MM-DD HH:MM
        data_hora_agendamento = datetime.strptime(data_hora_combinada, '%Y-%m-%d %H:%M')
        barbeiro_id = int(barbeiro_id_str)
    except ValueError:
        return "Erro: Data ou hora inválida. Use o formato AAAA-MM-DD.", 400

    barbeiro = Barbeiro.query.get(barbeiro_id)
    if not barbeiro:
        return "Erro: Barbeiro não encontrado.", 404
        
    novo_agendamento = Agendamento(
        cliente_nome=cliente_nome,
        data_hora=data_hora_agendamento,
        servico=servico,
        barbeiro_id=barbeiro_id
    )

    try:
        db.session.add(novo_agendamento)
        db.session.commit()
        
        return render_template('sucesso.html', 
                               cliente=cliente_nome, 
                               data=data_hora_agendamento.strftime('%d/%m/%Y'),
                               hora=data_hora_agendamento.strftime('%H:%M'),
                               barbeiro_nome=barbeiro.nome)
    except Exception as e:
        db.session.rollback()
        return f"Erro ao salvar agendamento: {str(e)}", 500


if __name__ == '__main__': # CORRIGIDO: __name__ e __main__
    # Cria o banco de dados e adiciona dados iniciais se não existirem
    with app.app_context():
        db.create_all()
        
        # Inserindo dados iniciais (Seed)
        if Barbeiro.query.count() == 0:
            barbeiro1 = Barbeiro(nome='Lucas (Clássico)')
            barbeiro2 = Barbeiro(nome='Rafael (Moderno)')
            db.session.add_all([barbeiro1, barbeiro2])
            db.session.commit()
            print("Barbeiros iniciais adicionados.")

    app.run(debug=True)