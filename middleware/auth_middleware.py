from flask import request, jsonify
from controller.auth_controller import AuthController

def login_required(f):
    """
    Decorador que protege las rutas - requiere que el usuario esté autenticado
    """
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({
                'success': False,
                'message': 'Token de autorización requerido'
            }), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        payload = AuthController.verificar_token(token)
        if not payload:
            return jsonify({
                'success': False,
                'message': 'Token inválido o expirado'
            }), 401
        
        return f(*args, **kwargs)
    
    decorated_function.__name__ = f.__name__
    return decorated_function

def admin_required(f):
    """
    Decorador que protege las rutas - requiere que el usuario sea Administrador
    
    Cómo funciona:
    1. Verifica que el usuario esté autenticado (como login_required)
    2. Verifica que el rol sea 'Administrador'
    3. Si no es administrador, devuelve error 403 (Prohibido)
    """
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({
                'success': False,
                'message': 'Token de autorización requerido'
            }), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        payload = AuthController.verificar_token(token)
        if not payload:
            return jsonify({
                'success': False,
                'message': 'Token inválido o expirado'
            }), 401
        
        # 🆕 NUEVO: Verificar si es Administrador
        rol_usuario = payload.get('rol')
        if rol_usuario != 'Administrador':
            return jsonify({
                'success': False,
                'message': 'Solo los administradores pueden realizar esta acción'
            }), 403  # 403 = Forbidden (Prohibido)
        
        return f(*args, **kwargs)
    
    decorated_function.__name__ = f.__name__
    return decorated_function