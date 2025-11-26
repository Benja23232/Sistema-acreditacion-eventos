from flask import Blueprint, jsonify, request
from orm.modelos import Invitado, Invitacion, Persona, Evento
from peewee import IntegrityError, DoesNotExist
from datetime import datetime

invitados_bp = Blueprint('invitados', __name__)

# ✅ FUNCIÓN DE SERIALIZACIÓN PARA HERENCIA DIRECTA
def serialize_invitado_data(i):
    """Serializa invitado con herencia directa"""
    return {
        'id': i.id,  # 🟢 ID directo de la herencia
        'nombre': i.nombre,
        'apellido': i.apellido,
        'dni': i.dni,
        'correo': i.correo,
        'telefono': i.telefono,
        'caracter': i.caracter
    }

def serialize_invitacion_data(inv):
    """Serializa invitación"""
    return {
        'id': inv.id,
        'evento_id': inv.evento.id,
        'evento_nombre': inv.evento.nombre,
        'invitado_id': inv.invitado.id,
        'invitado_nombre': f"{inv.invitado.nombre} {inv.invitado.apellido}",
        'invitado_dni': inv.invitado.dni,
        'confirmo': inv.confirmo,
        'asistio': inv.asistio,
        'ubicacion': inv.ubicacion,
        'hora_asistencia': inv.hora_asistencia.isoformat() if inv.hora_asistencia else None
    }

# ✅ 1. Listar todos los invitados (SIMPLIFICADO con herencia directa)
@invitados_bp.route('/', methods=['GET'])
def listar_invitados():
    try:
        # 🟢 CONSULTA SIMPLE - No necesita JOINs con herencia directa
        invitados = Invitado.select()
        resultado = [serialize_invitado_data(i) for i in invitados]
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': f'Error al listar invitados: {str(e)}'}), 500

# ✅ 2. Obtener invitado por ID (SIMPLIFICADO)
@invitados_bp.route('/<int:invitado_id>', methods=['GET'])
def ver_invitado(invitado_id):
    try:
        # 🟢 CONSULTA SIMPLE
        invitado = Invitado.get(Invitado.id == invitado_id)
        return jsonify(serialize_invitado_data(invitado))
    except DoesNotExist:
        return jsonify({'error': 'Invitado no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al obtener invitado: {str(e)}'}), 500

# ✅ 3. Crear nuevo invitado (SIMPLIFICADO)
@invitados_bp.route('/', methods=['POST'])
def crear_invitado():
    try:
        data = request.get_json()
        
        # Validar campos obligatorios
        campos_obligatorios = ['nombre', 'apellido', 'dni', 'caracter']
        for campo in campos_obligatorios:
            if campo not in data or not data[campo]:
                return jsonify({'error': f'El campo {campo} es obligatorio'}), 400
        
        # Verificar si ya existe una persona con el mismo DNI
        persona_existente = Persona.get_or_none(Persona.dni == data['dni'])
        if persona_existente:
            return jsonify({'error': 'Ya existe una persona con este DNI'}), 400
        
        # 🟢 CREACIÓN SIMPLE con herencia directa
        nuevo_invitado = Invitado.create(
            nombre=data['nombre'],
            apellido=data['apellido'],
            dni=data['dni'],
            correo=data.get('correo', ''),
            telefono=data.get('telefono', ''),
            caracter=data['caracter']
        )
        
        return jsonify(serialize_invitado_data(nuevo_invitado)), 201
        
    except IntegrityError as e:
        return jsonify({'error': f'Error de integridad: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Error al crear invitado: {str(e)}'}), 500

# ✅ 4. Listar todas las invitaciones
@invitados_bp.route('/invitaciones', methods=['GET'])
def listar_invitaciones():
    try:
        invitaciones = (Invitacion
                       .select(Invitacion, Evento, Invitado)
                       .join(Evento)
                       .join(Invitado))
        resultado = [serialize_invitacion_data(inv) for inv in invitaciones]
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': f'Error al listar invitaciones: {str(e)}'}), 500

# ✅ 5. Crear nueva invitación
@invitados_bp.route('/invitaciones', methods=['POST'])
def crear_invitacion():
    try:
        data = request.get_json()
        
        campos_obligatorios = ['evento_id', 'invitado_id']
        for campo in campos_obligatorios:
            if campo not in data:
                return jsonify({'error': f'El campo {campo} es obligatorio'}), 400
        
        # Verificar que existan el evento y el invitado
        evento = Evento.get_or_none(Evento.id == data['evento_id'])
        if not evento:
            return jsonify({'error': 'Evento no encontrado'}), 404
            
        invitado = Invitado.get_or_none(Invitado.id == data['invitado_id'])
        if not invitado:
            return jsonify({'error': 'Invitado no encontrado'}), 404
        
        nueva_invitacion = Invitacion.create(
            evento=evento,
            invitado=invitado,
            ubicacion=data.get('ubicacion', ''),
            confirmo=data.get('confirmo', False),
            asistio=data.get('asistio', False)
        )
        
        return jsonify(serialize_invitacion_data(nueva_invitacion)), 201
        
    except Exception as e:
        return jsonify({'error': f'Error al crear invitación: {str(e)}'}), 500

# ✅ 6. Confirmar asistencia de invitación
@invitados_bp.route('/invitaciones/<int:invitacion_id>/confirmar', methods=['PUT'])
def confirmar_invitacion(invitacion_id):
    try:
        invitacion = Invitacion.get(Invitacion.id == invitacion_id)
        invitacion.confirmo = True
        invitacion.save()
        return jsonify(serialize_invitacion_data(invitacion))
    except DoesNotExist:
        return jsonify({'error': 'Invitación no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al confirmar invitación: {str(e)}'}), 500

# ✅ 7. Obtener invitaciones por evento
@invitados_bp.route('/evento/<int:evento_id>/invitaciones', methods=['GET'])
def invitaciones_por_evento(evento_id):
    try:
        invitaciones = (Invitacion
                       .select(Invitacion, Invitado, Evento)
                       .join(Invitado)
                       .join(Evento)
                       .where(Invitacion.evento_id == evento_id))
        resultado = [serialize_invitacion_data(inv) for inv in invitaciones]
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': f'Error al obtener invitaciones del evento: {str(e)}'}), 500

# ✅ 8. Actualizar invitado
@invitados_bp.route('/<int:invitado_id>', methods=['PUT'])
def actualizar_invitado(invitado_id):
    try:
        data = request.get_json()
        
        invitado = Invitado.get(Invitado.id == invitado_id)
        
        # Actualizar campos
        if 'nombre' in data:
            invitado.nombre = data['nombre']
        if 'apellido' in data:
            invitado.apellido = data['apellido']
        if 'dni' in data:
            # Verificar DNI único
            if data['dni'] != invitado.dni:
                existe = Persona.get_or_none(Persona.dni == data['dni'])
                if existe and existe.id != invitado_id:
                    return jsonify({'error': 'El DNI ya está en uso'}), 400
            invitado.dni = data['dni']
        if 'correo' in data:
            invitado.correo = data['correo']
        if 'telefono' in data:
            invitado.telefono = data['telefono']
        if 'caracter' in data:
            invitado.caracter = data['caracter']
        
        invitado.save()
        return jsonify(serialize_invitado_data(invitado))
        
    except DoesNotExist:
        return jsonify({'error': 'Invitado no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al actualizar invitado: {str(e)}'}), 500

# ✅ 9. Eliminar invitado
@invitados_bp.route('/<int:invitado_id>', methods=['DELETE'])
def eliminar_invitado(invitado_id):
    try:
        invitado = Invitado.get(Invitado.id == invitado_id)
        invitado.delete_instance()
        return jsonify({'mensaje': 'Invitado eliminado correctamente'})
    except DoesNotExist:
        return jsonify({'error': 'Invitado no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al eliminar invitado: {str(e)}'}), 500

# ✅ 10. Buscar invitado por DNI
@invitados_bp.route('/dni/<string:dni>', methods=['GET'])
def buscar_invitado_por_dni(dni):
    try:
        invitado = Invitado.get_or_none(Invitado.dni == dni)
        if invitado:
            return jsonify(serialize_invitado_data(invitado))
        else:
            return jsonify({'error': 'Invitado no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al buscar invitado: {str(e)}'}), 500

# ✅ 11. Obtener invitación específica de un invitado en un evento
@invitados_bp.route('/invitaciones/evento/<int:evento_id>/invitado/<int:invitado_id>', methods=['GET'])
def obtener_invitacion_evento_invitado(evento_id, invitado_id):
    try:
        invitacion = (Invitacion
                     .select()
                     .where(
                         (Invitacion.evento_id == evento_id) & 
                         (Invitacion.invitado_id == invitado_id)
                     )
                     .first())
        
        if invitacion:
            return jsonify(serialize_invitacion_data(invitacion))
        else:
            return jsonify({'error': 'Invitación no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al obtener invitación: {str(e)}'}), 500

# ✅ 12. Marcar asistencia
@invitados_bp.route('/invitaciones/<int:invitacion_id>/asistir', methods=['PUT'])
def marcar_asistencia(invitacion_id):
    try:
        invitacion = Invitacion.get(Invitacion.id == invitacion_id)
        invitacion.asistio = True
        invitacion.hora_asistencia = datetime.now()
        invitacion.save()
        return jsonify(serialize_invitacion_data(invitacion))
    except DoesNotExist:
        return jsonify({'error': 'Invitación no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al marcar asistencia: {str(e)}'}), 500

# ✅ 13. Obtener asistencias recientes de un evento
@invitados_bp.route('/invitaciones/evento/<int:evento_id>/asistencias', methods=['GET'])
def obtener_asistencias_recientes(evento_id):
    try:
        # Obtener las últimas 20 asistencias del evento, ordenadas por hora más reciente
        asistencias = (Invitacion
                      .select(Invitacion, Invitado)
                      .join(Invitado)
                      .where(
                          (Invitacion.evento_id == evento_id) & 
                          (Invitacion.asistio == True)
                      )
                      .order_by(Invitacion.hora_asistencia.desc())
                      .limit(20))
        
        resultado = []
        for inv in asistencias:
            asistencia_data = serialize_invitacion_data(inv)
            # Agregar información adicional para el panel de asistencias
            asistencia_data['dni'] = inv.invitado.dni
            resultado.append(asistencia_data)
            
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': f'Error al obtener asistencias: {str(e)}'}), 500