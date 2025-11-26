from flask import Blueprint, request, jsonify
from orm.modelos import Invitacion, Evento, Invitado
from peewee import DoesNotExist

invitaciones_bp = Blueprint('invitaciones', __name__)

# --------------------------------------------------------------------------
# FUNCIÓN DE SERIALIZACIÓN CORREGIDA
# --------------------------------------------------------------------------

def serialize_invitacion(inv):
    """Serialización para herencia directa"""
    return {
        'id': inv.id,
        'evento': {
            'id': inv.evento.id,
            'nombre': inv.evento.nombre,
        },
        'invitado': {
            'id': inv.invitado.id,
            'nombre': inv.invitado.nombre,
            'apellido': inv.invitado.apellido,
            'dni': inv.invitado.dni,
            'correo': inv.invitado.correo,
            'telefono': inv.invitado.telefono,
            'caracter': inv.invitado.caracter,
        },
        'confirmo': inv.confirmo,
        'asistio': inv.asistio,
        'ubicacion': inv.ubicacion
    }

# --------------------------------------------------------------------------
# RUTAS API CORREGIDAS CON JOINs EXPLÍCITOS
# --------------------------------------------------------------------------

# GET /api/invitaciones
@invitaciones_bp.route('/', methods=['GET'])
def get_invitaciones():
    try:
        # 🟢 CONSULTA CON JOINs EXPLÍCITOS
        invitaciones = (Invitacion
                        .select(Invitacion, Evento, Invitado)
                        .join(Evento, on=(Invitacion.evento == Evento.id))  # 🟢 JOIN explícito
                        .join(Invitado, on=(Invitacion.invitado == Invitado.id)))  # 🟢 JOIN explícito
        
        print(f"✅ Encontradas {len(invitaciones)} invitaciones")
        
        resultado = [serialize_invitacion(inv) for inv in invitaciones]
        return jsonify(resultado)

    except Exception as e:
        print(f"❌ Error en get_invitaciones: {e}")
        return jsonify({'error': f'Error al listar las invitaciones: {str(e)}'}), 500

# POST /api/invitaciones
@invitaciones_bp.route('/', methods=['POST'])
def create_invitacion():
    try:
        data = request.get_json()
        
        # Validación de campos obligatorios
        if 'evento' not in data or 'invitado' not in data:
            return jsonify({'error': 'Faltan campos obligatorios: evento o invitado.'}), 400

        evento = Evento.get(Evento.id == data['evento'])
        invitado = Invitado.get(Invitado.id == data['invitado'])

        invitacion = Invitacion.create(
            evento=evento,
            invitado=invitado,
            confirmo=data.get('confirmo', False),
            asistio=data.get('asistio', False),
            ubicacion=data.get('ubicacion', '')
        )
        
        print(f"✅ Invitación creada: ID {invitacion.id}")
        
        # Recargar con JOINs para la respuesta
        invitacion_completa = (Invitacion
                              .select(Invitacion, Evento, Invitado)
                              .join(Evento, on=(Invitacion.evento == Evento.id))
                              .join(Invitado, on=(Invitacion.invitado == Invitado.id))
                              .where(Invitacion.id == invitacion.id)
                              .get())
        
        return jsonify(serialize_invitacion(invitacion_completa)), 201
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Invitado.DoesNotExist:
        return jsonify({'error': 'Invitado no encontrado'}), 404
    except Exception as e:
        print(f"❌ Error en create_invitacion: {e}")
        return jsonify({'error': f'Error al crear invitación: {str(e)}'}), 500

# PUT /api/invitaciones/<int:id>
@invitaciones_bp.route('/<int:id>', methods=['PUT'])
def update_invitacion(id):
    try:
        data = request.get_json()
        invitacion = Invitacion.get(Invitacion.id == id)
        
        # Actualizar campos
        if 'confirmo' in data:
            invitacion.confirmo = data['confirmo']
        if 'asistio' in data:
            invitacion.asistio = data['asistio']
        if 'ubicacion' in data:
            invitacion.ubicacion = data['ubicacion']
        
        invitacion.save()
        
        # Recargar con JOINs
        invitacion_actualizada = (Invitacion
                                 .select(Invitacion, Evento, Invitado)
                                 .join(Evento, on=(Invitacion.evento == Evento.id))
                                 .join(Invitado, on=(Invitacion.invitado == Invitado.id))
                                 .where(Invitacion.id == id)
                                 .get())
        
        return jsonify(serialize_invitacion(invitacion_actualizada))
        
    except Invitacion.DoesNotExist:
        return jsonify({'error': 'Invitación no encontrada'}), 404
    except Exception as e:
        print(f"❌ Error en update_invitacion: {e}")
        return jsonify({'error': f'Error al actualizar invitación: {str(e)}'}), 500

# DELETE /api/invitaciones/<int:id>
@invitaciones_bp.route('/<int:id>', methods=['DELETE'])
def delete_invitacion(id):
    try:
        invitacion = Invitacion.get(Invitacion.id == id)
        invitacion.delete_instance()
        print(f"✅ Invitación {id} eliminada")
        return jsonify({'success': True, 'mensaje': 'Invitación eliminada correctamente'})
    except Invitacion.DoesNotExist:
        return jsonify({'error': 'Invitación no encontrada'}), 404
    except Exception as e:
        print(f"❌ Error en delete_invitacion: {e}")
        return jsonify({'error': f'Error al eliminar invitación: {str(e)}'}), 500

# GET /api/invitaciones/evento/<int:evento_id>
@invitaciones_bp.route('/evento/<int:evento_id>', methods=['GET'])
def get_invitaciones_por_evento(evento_id):
    try:
        invitaciones = (Invitacion
                        .select(Invitacion, Evento, Invitado)
                        .join(Evento, on=(Invitacion.evento == Evento.id))
                        .join(Invitado, on=(Invitacion.invitado == Invitado.id))
                        .where(Invitacion.evento_id == evento_id))
        
        resultado = [serialize_invitacion(inv) for inv in invitaciones]
        return jsonify(resultado)
        
    except Exception as e:
        print(f"❌ Error en get_invitaciones_por_evento: {e}")
        return jsonify({'error': f'Error al obtener invitaciones del evento: {str(e)}'}), 500

# PUT /api/invitaciones/<int:id>/confirmar
@invitaciones_bp.route('/<int:id>/confirmar', methods=['PUT'])
def confirmar_invitacion(id):
    try:
        invitacion = Invitacion.get(Invitacion.id == id)
        invitacion.confirmo = True
        invitacion.save()
        
        # Recargar con JOINs
        invitacion_confirmada = (Invitacion
                                .select(Invitacion, Evento, Invitado)
                                .join(Evento, on=(Invitacion.evento == Evento.id))
                                .join(Invitado, on=(Invitacion.invitado == Invitado.id))
                                .where(Invitacion.id == id)
                                .get())
        
        return jsonify(serialize_invitacion(invitacion_confirmada))
    except Invitacion.DoesNotExist:
        return jsonify({'error': 'Invitación no encontrada'}), 404
    except Exception as e:
        print(f"❌ Error en confirmar_invitacion: {e}")
        return jsonify({'error': f'Error al confirmar invitación: {str(e)}'}), 500

# GET /api/invitaciones/test
@invitaciones_bp.route('/test', methods=['GET'])
def test_invitaciones():
    """Endpoint de prueba"""
    try:
        total = Invitacion.select().count()
        return jsonify({
            'mensaje': 'Endpoint de invitaciones funcionando',
            'total_invitaciones': total,
            'status': 'OK'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500