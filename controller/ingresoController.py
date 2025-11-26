from flask import Blueprint, jsonify, request
from orm.modelos import Ingreso, Sede # Importa ambos modelos
from peewee import JOIN

# Inicializa el Blueprint para Ingresos
ingresos_bp = Blueprint('ingresos', __name__)

# 1. Listar todos los ingresos
# URL Final: /api/ingresos/
@ingresos_bp.route('/', methods=['GET'])
def listar_ingresos():
    """Retorna la lista de todos los puntos de ingreso con su sede asociada."""
    
    # Usamos .join() para cargar la información de Sede
    ingresos = Ingreso.select(Ingreso, Sede).join(Sede, JOIN.LEFT_OUTER)
             
    resultado = [{
        'id': i.id,
        'calle': i.calle,
        'altura': i.altura,
        'observaciones': i.observaciones,
        'sede': {
            'id': i.sede.id,
            'nombre': i.sede.nombre,
        } if i.sede else None
    } for i in ingresos]
    return jsonify(resultado)

# 2. Ver Ingreso por ID
# URL Final: /api/ingresos/<id>
@ingresos_bp.route('/<int:ingreso_id>', methods=['GET'])
def ver_ingreso(ingreso_id):
    """Retorna los detalles de un punto de ingreso específico."""
    ingreso = (Ingreso
               .select(Ingreso, Sede)
               .join(Sede, JOIN.LEFT_OUTER)
               .where(Ingreso.id == ingreso_id)
               .get_or_none())
    
    if not ingreso:
        return jsonify({'error': 'Punto de ingreso no encontrado'}), 404

    resultado = {
        'id': ingreso.id,
        'calle': ingreso.calle,
        'altura': ingreso.altura,
        'observaciones': ingreso.observaciones,
        'sede': {
            'id': ingreso.sede.id,
            'nombre': ingreso.sede.nombre,
        } if ingreso.sede else None
    }
    return jsonify(resultado)