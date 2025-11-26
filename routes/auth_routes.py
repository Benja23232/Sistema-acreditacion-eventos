from flask import Blueprint, request, jsonify
from controller.auth_controller import AuthController

# Crear Blueprint para auth - esto agrupa las rutas de autenticación
auth_bp = Blueprint('auth', __name__)

# Ruta de login - será: POST /api/auth/login
@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Endpoint para que los usuarios inicien sesión
    Recibe: { "clave": "usuario123", "password": "contraseña123" }
    Devuelve: Token JWT y datos del usuario si es correcto
    """
    try:
        # 1. Obtener datos JSON del request
        data = request.get_json()
        
        # 2. Verificar que vengan los datos necesarios
        if not data or 'clave' not in data or 'password' not in data:
            return jsonify({
                'success': False,
                'message': 'Se requieren clave y password'
            }), 400  # 400 = Bad Request
        
        # 3. Intentar hacer login con el controlador
        resultado = AuthController.login(data['clave'], data['password'])
        
        # 4. Devolver respuesta según el resultado
        if resultado['success']:
            return jsonify(resultado), 200  # 200 = OK
        else:
            return jsonify(resultado), 401  # 401 = Unauthorized
            
    except Exception as e:
        # 5. Manejar errores inesperados
        return jsonify({
            'success': False,
            'message': f'Error en el servidor: {str(e)}'
        }), 500  # 500 = Internal Server Error

# Ruta para verificar token - será: POST /api/auth/verificar
@auth_bp.route('/verificar', methods=['POST'])
def verificar_token():
    """
    Endpoint para verificar si un token sigue siendo válido
    Útil para que Vue.js verifique si el usuario sigue autenticado
    """
    try:
        # 1. Obtener datos del request
        data = request.get_json()
        token = data.get('token')
        
        # 2. Verificar que venga el token
        if not token:
            return jsonify({
                'success': False,
                'message': 'Token requerido'
            }), 400
        
        # 3. Verificar el token usando el controlador
        payload = AuthController.verificar_token(token)
        
        # 4. Devolver resultado
        if payload:
            return jsonify({
                'success': True,
                'usuario_id': payload['usuario_id'],
                'rol': payload['rol']
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Token inválido o expirado'
            }), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en el servidor: {str(e)}'
        }), 500