from flask import Blueprint, jsonify, request
from orm.modelos import Rol

roles_bp = Blueprint('roles', __name__)

@roles_bp.route('/', methods=['GET'])
def listar_roles():
    roles= Rol.select()
    resultado = [{
        'id': r.id,
        'nombre': r.nombre
    }for r in roles]
    return (resultado)

# 2. Ver Rol por ID
# URL Final: /api/roles/<id>
@roles_bp.route('/<int:rol_id>', methods=['GET'])
def ver_rol(rol_id):
    """Retorna los detalles de un rol específico."""
    rol = Rol.get_or_none(Rol.id == rol_id)
    
    if not rol:
        return jsonify({'error': 'Rol no encontrado'}), 404

    resultado = {
        'id': rol.id,
        'nombre': rol.nombre
    }
    return jsonify(resultado)
