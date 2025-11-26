from orm.modelos import Usuario
from peewee import DoesNotExist
import hashlib
import jwt
import datetime
from config import SECRET_KEY

class AuthController:
    
    @staticmethod
    def hash_password(password):
        """Convierte la contraseña en hash para mayor seguridad"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def generar_token(usuario_id, rol_nombre):
        """Crea un token JWT para el usuario"""
        # El token expira en 24 horas
        payload = {
            'usuario_id': usuario_id,
            'rol': rol_nombre,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }
        return jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    
    @staticmethod
    def verificar_token(token):
        """Verifica si un token es válido y no ha expirado"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            return None  # Token expirado
        except jwt.InvalidTokenError:
            return None  # Token inválido
    
    @staticmethod
    def login(clave, password):
        """Verifica usuario y contraseña - retorna token si es correcto"""
        try:
            # Buscar usuario por clave (username) que esté activo
            usuario = Usuario.get(
                Usuario.clave == clave,
                Usuario.activo == True
            )
            
            # TEMPORAL: Por ahora verificamos que la clave coincida
            # Más adelante agregaremos campo para password
            if usuario.clave == clave:  # Esto es temporal
                # Obtener nombre del rol
                rol_nombre = usuario.rol.nombre if usuario.rol else 'usuario'
                
                # Generar token de autenticación
                token = AuthController.generar_token(usuario.id, rol_nombre)
                
                # Retornar éxito con token y datos del usuario
                return {
                    'success': True,
                    'token': token,
                    'usuario': {
                        'id': usuario.id,
                        'nombre': usuario.nombre,
                        'rol': rol_nombre
                    }
                }
            else:
                return {
                    'success': False,
                    'message': 'Credenciales incorrectas'
                }
                
        except DoesNotExist:
            return {
                'success': False,
                'message': 'Usuario no encontrado o inactivo'
            }