from flask import Flask
from flask_cors import CORS
from config import SECRET_KEY  # Importar la clave secreta

# Importar tus controladores existentes
from controller.invitadosController import invitados_bp
from controller.eventosController import eventos_bp
from controller.direccionController import direcciones_bp
from controller.personalController import personal_bp
from controller.sedeController import sedes_bp 
from controller.ingresoController import ingresos_bp
from controller.invitacionesController import invitaciones_bp
from controller.reportesController import reportes_bp

# Importar las NUEVAS rutas de autenticación
from routes.auth_routes import auth_bp
from routes.roles_routes import roles_bp
from routes.usuarios_routes import usuarios_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY  # Configurar la clave secreta

CORS(app, resources={r"/api/*": {"origins": "http://localhost:8080"}})

# Registrar TODOS los blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')           # ← NUEVO
app.register_blueprint(eventos_bp, url_prefix='/api/eventos') 
app.register_blueprint(invitados_bp, url_prefix='/api/invitados') 
app.register_blueprint(direcciones_bp, url_prefix='/api/direcciones') 
app.register_blueprint(personal_bp, url_prefix='/api/personal') 
app.register_blueprint(sedes_bp, url_prefix='/api/sedes') 
app.register_blueprint(ingresos_bp, url_prefix='/api/ingresos') 
app.register_blueprint(roles_bp, url_prefix='/api/roles') 
app.register_blueprint(usuarios_bp, url_prefix='/api/usuarios') 
app.register_blueprint(invitaciones_bp, url_prefix='/api/invitaciones')
app.register_blueprint(reportes_bp, url_prefix='/api/reportes') 

@app.route('/')
def home():
    return {
        'message': 'API de Acreditación funcionando',
        'autenticacion': 'Sistema de login activo',
        'endpoints': {
            'login': '/api/auth/login',
            'usuarios': '/api/usuarios',
            'roles': '/api/roles'
        }
    }

if __name__ == '__main__':
    app.run(debug=True)