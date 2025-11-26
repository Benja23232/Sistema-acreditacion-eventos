from flask import Blueprint, jsonify, request
from orm.modelos import Direccion # Asegúrate de que esta importación es correcta

# Inicializa el Blueprint
direcciones_bp = Blueprint('direcciones', __name__)

# 1. Listar todas las direcciones
# URL Final: /api/direcciones/
@direcciones_bp.route('/', methods=['GET'])
def listar_direcciones():
    """Retorna la lista de todas las direcciones."""
    direcciones = Direccion.select()
             
    resultado = [{
        'id': d.id,
        'calle': d.calle,
        'altura': d.altura,
        'ciudad': d.ciudad,
        'provincia': d.provincia,
        'observaciones': d.observaciones
    } for d in direcciones]
    return jsonify(resultado)

# 2. Ver Dirección por ID
# URL Final: /api/direcciones/<id>
@direcciones_bp.route('/<int:direccion_id>', methods=['GET'])
def ver_direccion(direccion_id):
    """Retorna los detalles de una dirección específica."""
    direccion = Direccion.get_or_none(Direccion.id == direccion_id)
    
    if not direccion:
        return jsonify({'error': 'Dirección no encontrada'}), 404

    resultado = {
        'id': direccion.id,
        'calle': direccion.calle,
        'altura': direccion.altura,
        'ciudad': direccion.ciudad,
        'provincia': direccion.provincia,
        'observaciones': direccion.observaciones
    }
    return jsonify(resultado)

# Nota: Puedes añadir una ruta POST aquí si necesitas crear nuevas direcciones desde Vue.