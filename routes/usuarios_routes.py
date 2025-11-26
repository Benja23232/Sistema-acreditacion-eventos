from flask import Blueprint, jsonify, request
from orm.modelos import Usuario, Rol
from peewee import JOIN
from middleware.auth_middleware import login_required, admin_required  # 🆕 Importar admin_required

usuarios_bp = Blueprint('usuarios', __name__)

@usuarios_bp.route('/', methods=['GET'])
@login_required
@admin_required  # 🆕 SOLO ADMINISTRADORES pueden ver la lista de usuarios
def listar_usuarios():
    usuarios = Usuario.select(Usuario, Rol).join(Rol, JOIN.LEFT_OUTER)
    
    resultado = [{
        'id': u.id,
        'nombre': u.nombre,
        'activo': u.activo,
        'rol': {
            'id': u.rol.id,
            'nombre': u.rol.nombre
        } if u.rol else None 
    } for u in usuarios]
    
    return jsonify(resultado)

@usuarios_bp.route('/<int:usuario_id>', methods=['GET'])
@login_required
@admin_required  # 🆕 SOLO ADMINISTRADORES pueden ver detalles de usuario
def ver_usuario(usuario_id):
    usuario = (Usuario
               .select(Usuario, Rol)
               .join(Rol, JOIN.LEFT_OUTER)
               .where(Usuario.id == usuario_id)
               .get_or_none())
    
    if not usuario:
        return jsonify({'error': 'Usuario no encontrado'}), 404

    resultado = {
        'id': usuario.id,
        'nombre': usuario.nombre,
        'activo': usuario.activo,
        'rol': {
            'id': usuario.rol.id,
            'nombre': usuario.rol.nombre,
        } if usuario.rol else None
    }
    return jsonify(resultado)