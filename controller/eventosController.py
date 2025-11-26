from flask import Blueprint, jsonify, request
# Importaciones de modelos (asumimos que 'orm.modelos' es correcto)
from orm.modelos import Evento, Sede, Direccion, Invitacion, Invitado, Persona, PersonalEnEvento, Personal
from peewee import IntegrityError, DoesNotExist
from datetime import datetime
from playhouse.shortcuts import model_to_dict
# El Blueprint se inicializa SIN prefijo de URL aquí
eventos_bp = Blueprint('eventos', __name__)

# 1. Listar todos los eventos
# Ruta corregida: '/' (será /api/evento en la URL final)
@eventos_bp.route('/', methods=['GET'])
def listar_eventos():
    eventos = (Evento
               .select(Evento, Sede, Direccion)
               .join(Sede)
               .join(Direccion))
    resultado = [{
        'id': e.id,
        'nombre': e.nombre,
        'fecha': e.fecha.strftime('%Y-%m-%d'),
        'hora': e.hora,
        'sede': {
            'nombre': e.sede.nombre,
            'ciudad': e.sede.direccion.ciudad,
            'provincia': e.sede.direccion.provincia
        }
    } for e in eventos]
    return jsonify(resultado)

# 2. Ver evento por ID
# Ruta corregida: '/<int:evento_id>' (será /api/evento/<id> en la URL final)
@eventos_bp.route('/<int:evento_id>', methods=['GET'])
def ver_evento(evento_id):
    e = (Evento
          .select(Evento, Sede, Direccion)
          .join(Sede)
          .join(Direccion)
          .where(Evento.id == evento_id)
          .get_or_none())
    if not e:
        return jsonify({'error': 'Evento no encontrado'}), 404

    return jsonify({
        'id': e.id,
        'nombre': e.nombre,
        'fecha': e.fecha.strftime('%Y-%m-%d'),
        'hora': e.hora,
        'sede': {
            'nombre': e.sede.nombre,
            'ciudad': e.sede.direccion.ciudad,
            'provincia': e.sede.direccion.provincia
        }
    })

# 3. Crear nuevo evento
# Ruta corregida: '/' (será /api/evento en la URL final)
# ... (Tus importaciones y el código de listar_eventos, ver_evento, detalle_evento)

# 3. Crear nuevo evento (VERSION CORREGIDA para formato de Hora)
@eventos_bp.route('/', methods=['POST'])
def crear_evento():
    data = request.json
    
    # 1. Validar campos obligatorios básicos
    if 'nombre' not in data or 'fecha' not in data or 'sede_id' not in data:
        return jsonify({'error': 'Faltan campos obligatorios: nombre, fecha y sede_id.'}), 400
    
    try:
        # 2. Verificar que la Sede exista
        sede_obj = Sede.get_by_id(data['sede_id'])

        # 3. Preparación de Fecha y Hora
        
        # a) Parsear la fecha (YYYY-MM-DD)
        fecha_solo = datetime.strptime(data['fecha'], '%Y-%m-%d')
        
        # b) Obtener la hora del JSON. Si está vacía o no existe, usamos '00:00'.
        hora_str = data.get('hora', '00:00')
        
        # ⚠️ CRUCIAL: Si viene vacío (""), forzamos '00:00' para evitar el ValueError
        if not hora_str.strip():
            hora_str = '00:00'
            
        try:
            # c) Analizar la hora (HH:MM) para crear el objeto datetime completo
            hora_solo = datetime.strptime(hora_str, '%H:%M').time()
            
            # d) Combinar Fecha y Hora para el campo DateTimeField 'fecha'
            fecha_hora_completa = datetime.combine(fecha_solo.date(), hora_solo)
        except ValueError:
            # Captura si el usuario ingresó algo como "8:30" o un texto inválido
            return jsonify({'error': 'Formato de hora inválido. Use HH:MM. (Ej: 08:30)'}), 400

        # 4. Crear el nuevo evento
        nuevo = Evento.create(
            nombre=data['nombre'],
            fecha=fecha_hora_completa, # Objeto DATETIME COMPLETO para el DateTimeField
            hora=hora_str,             # String de la hora para el CharField
            sede=sede_obj
        )
        
        return jsonify({'mensaje': 'Evento creado', 'id': nuevo.id}), 201
    
    except ValueError:
        return jsonify({'error': 'Formato de fecha inválido. Use YYYY-MM-DD.'}), 400
    except Sede.DoesNotExist:
        return jsonify({'error': f"La Sede con ID {data['sede_id']} no existe."}), 404
    except IntegrityError:
        # Captura otros errores de NOT NULL si hay campos más allá de los analizados.
        return jsonify({'error': 'Error de integridad general. Revise si hay otros campos obligatorios que falten.'}), 400
    except Exception as e:
        return jsonify({'error': f'Error interno al crear el evento: {str(e)}'}), 500
        
# 4. Detalle de evento con invitados y personal (RUTA CLAVE)
# Ruta corregida: '/<int:evento_id>/detalle' (será /api/evento/<id>/detalle en la URL final)
# 4. Detalle de evento con invitados y personal (RUTA CLAVE CORREGIDA)
@eventos_bp.route('/<int:evento_id>/detalle', methods=['GET'])
def detalle_evento(evento_id):
    # 1. Obtener el evento principal
    evento = Evento.get_or_none(Evento.id == evento_id)
    if not evento:
        return jsonify({'error': 'Evento no encontrado'}), 404

    print(f"🔍 DEBUG - Buscando evento ID: {evento_id}")

    # --- DEBUG: Ver estructura de las tablas ---
    print("🔍 DEBUG - Probando diferentes formas de JOIN...")

    # FORMA 1: Sin JOINs complejos - solo datos básicos
    print("🔍 DEBUG - FORMA 1: Consulta básica PersonalEnEvento:")
    personal_basico = PersonalEnEvento.select().where(PersonalEnEvento.evento == evento)
    for p in personal_basico:
        print(f"   - PersonalEnEvento: {p.id}, PersonalID: {p.personal.id}, Rol: {p.rolEnELEvento}")

    # FORMA 2: Intentar JOIN directo
    print("🔍 DEBUG - FORMA 2: Intentando JOIN con Personal:")
    try:
        personal_con_join = (PersonalEnEvento
                           .select(PersonalEnEvento, Personal)
                           .join(Personal)
                           .where(PersonalEnEvento.evento == evento))
        print(f"   - Resultados JOIN con Personal: {personal_con_join.count()}")
        
        for p in personal_con_join:
            print(f"   - Personal: {p.personal.id}, Nombre: {p.personal.nombre}")
            
    except Exception as e:
        print(f"❌ ERROR en JOIN con Personal: {str(e)}")

    # FORMA 3: Consulta corregida - probar acceso directo
    print("🔍 DEBUG - FORMA 3: Consulta corregida...")
    lista_personal = []
    
    personal_en_evento = PersonalEnEvento.select().where(PersonalEnEvento.evento == evento)
    
    for asignacion in personal_en_evento:
        try:
            # Acceder al personal directamente
            personal_obj = asignacion.personal
            
            # Construir datos manualmente
            personal_data = {
                'id': personal_obj.id,
                'nombre': personal_obj.nombre,
                'apellido': personal_obj.apellido,
                'correo': personal_obj.correo,
                'caracter': personal_obj.caracter,
                'rol': asignacion.rolEnELEvento,
                'asistio': asignacion.asistio
            }
            
            lista_personal.append(personal_data)
            print(f"✅ DEBUG - Personal agregado: {personal_data}")
            
        except Exception as e:
            print(f"❌ DEBUG - Error procesando asignación {asignacion.id}: {str(e)}")
            continue

    print(f"🔍 DEBUG - Lista personal final: {len(lista_personal)} elementos")

    # --- Invitados ---
    invitaciones = (Invitacion
                    .select(Invitacion, Invitado, Persona)
                    .join(Invitado)
                    .join(Persona, on=(Invitado.id == Persona.id))
                    .where(Invitacion.evento == evento))
                    
    lista_invitados = [{
        'id': i.invitado.id.id, 
        'nombre': i.invitado.id.nombre,
        'apellido': i.invitado.id.apellido,
        'correo': i.invitado.id.correo,
        'confirmo': i.confirmo,
        'asistio': i.asistio,
        'ubicacion': i.ubicacion
    } for i in invitaciones]

    print(f"🔍 DEBUG - Invitados encontrados: {len(lista_invitados)}")

    return jsonify({
        'evento': {
            'id': evento.id,
            'nombre': evento.nombre,
            'fecha': evento.fecha.strftime('%Y-%m-%d'),
            'hora': evento.hora
        },
        'invitados': lista_invitados,
        'personal': lista_personal
    })

@eventos_bp.route('/', methods=['GET'])
def get_eventos():
    eventos = [model_to_dict(e) for e in Evento.select()]
    return jsonify(eventos)

# ✅ 5. Actualizar evento
@eventos_bp.route('/<int:evento_id>', methods=['PUT'])
def actualizar_evento(evento_id):
    try:
        data = request.get_json()
        
        evento = Evento.get(Evento.id == evento_id)
        
        # Actualizar campos
        if 'nombre' in data:
            evento.nombre = data['nombre']
        if 'fecha' in data:
            fecha_solo = datetime.strptime(data['fecha'], '%Y-%m-%d')
            hora_str = data.get('hora', evento.hora)
            if not hora_str.strip():
                hora_str = '00:00'
            hora_solo = datetime.strptime(hora_str, '%H:%M').time()
            evento.fecha = datetime.combine(fecha_solo.date(), hora_solo)
        if 'hora' in data:
            evento.hora = data['hora']
        if 'sede_id' in data:
            sede = Sede.get(Sede.id == data['sede_id'])
            evento.sede = sede
        
        evento.save()
        
        return jsonify({
            'id': evento.id,
            'nombre': evento.nombre,
            'fecha': evento.fecha.strftime('%Y-%m-%d'),
            'hora': evento.hora,
            'sede': {
                'id': evento.sede.id,
                'nombre': evento.sede.nombre
            }
        })
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Sede.DoesNotExist:
        return jsonify({'error': 'Sede no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al actualizar evento: {str(e)}'}), 500

# ✅ 6. Eliminar evento
@eventos_bp.route('/<int:evento_id>', methods=['DELETE'])
def eliminar_evento(evento_id):
    try:
        evento = Evento.get(Evento.id == evento_id)
        
        # Verificar si hay invitaciones asociadas
        invitaciones_count = Invitacion.select().where(Invitacion.evento == evento).count()
        if invitaciones_count > 0:
            return jsonify({
                'error': f'No se puede eliminar el evento. Tiene {invitaciones_count} invitación(es) asociada(s).'
            }), 400
        
        evento.delete_instance()
        return jsonify({'mensaje': 'Evento eliminado correctamente'})
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al eliminar evento: {str(e)}'}), 500

# ✅ 7. Verificar disponibilidad de sede para evento
@eventos_bp.route('/disponibilidad', methods=['POST'])
def verificar_disponibilidad():
    try:
        data = request.get_json()
        
        if 'fecha' not in data or 'hora' not in data or 'sede_id' not in data:
            return jsonify({'error': 'Se requieren fecha, hora y sede_id'}), 400
        
        # Verificar si hay eventos en la misma sede, fecha y hora
        eventos_conflicto = Evento.select().where(
            (Evento.sede == data['sede_id']) &
            (Evento.fecha == data['fecha']) &
            (Evento.hora == data['hora'])
        )
        
        # Si estamos actualizando un evento, excluirlo del conflicto
        if 'evento_id' in data:
            eventos_conflicto = eventos_conflicto.where(Evento.id != data['evento_id'])
        
        eventos_conflicto_count = eventos_conflicto.count()
        disponible = eventos_conflicto_count == 0
        
        return jsonify({
            'disponible': disponible,
            'conflictos': eventos_conflicto_count,
            'mensaje': 'Sede disponible' if disponible else 'Sede ocupada en esa fecha/hora'
        })
        
    except Exception as e:
        return jsonify({'error': f'Error al verificar disponibilidad: {str(e)}'}), 500

# ✅ 8. Obtener estadísticas del evento
@eventos_bp.route('/<int:evento_id>/estadisticas', methods=['GET'])
def obtener_estadisticas(evento_id):
    try:
        evento = Evento.get(Evento.id == evento_id)
        
        total_invitados = Invitacion.select().where(Invitacion.evento == evento).count()
        confirmados = Invitacion.select().where(
            (Invitacion.evento == evento) & 
            (Invitacion.confirmo == True)
        ).count()
        asistieron = Invitacion.select().where(
            (Invitacion.evento == evento) & 
            (Invitacion.asistio == True)
        ).count()
        
        return jsonify({
            'total_invitados': total_invitados,
            'confirmados': confirmados,
            'asistieron': asistieron,
            'porcentaje_confirmacion': round((confirmados / total_invitados * 100) if total_invitados > 0 else 0, 1),
            'porcentaje_asistencia': round((asistieron / total_invitados * 100) if total_invitados > 0 else 0, 1)
        })
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al obtener estadísticas: {str(e)}'}), 500
    
# En tu controlador de eventos (eventos_bp)
@eventos_bp.route('/activos', methods=['GET'])
def obtener_eventos_activos():
    try:
        # Eventos con fecha hoy o futura
        eventos_activos = (Evento
                          .select()
                          .where(Evento.fecha >= datetime.now().date())
                          .order_by(Evento.fecha.asc()))
        
        resultado = []
        for evento in eventos_activos:
            resultado.append({
                'id': evento.id,
                'nombre': evento.nombre,
                'fecha': evento.fecha.isoformat(),
                'hora': evento.hora,
                'lugar': evento.lugar
            })
        
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': f'Error al obtener eventos activos: {str(e)}'}), 500
    
# ✅ 9. Asignar personal a evento (VERSIÓN CON DEBUG)
@eventos_bp.route('/<int:evento_id>/asignar-personal', methods=['POST'])
def asignar_personal_a_evento(evento_id):
    try:
        print("🔍 DEBUG: Llegó una petición a /asignar-personal")
        print(f"🔍 DEBUG: Headers: {dict(request.headers)}")
        print(f"🔍 DEBUG: Content-Type: {request.content_type}")
        print(f"🔍 DEBUG: Content-Length: {request.content_length}")
        
        # Verificar el content-type primero
        if not request.is_json:
            print("❌ DEBUG: No es una petición JSON")
            return jsonify({'error': 'Content-Type debe ser application/json'}), 400
        
        # Imprimir el body raw para debug
        raw_data = request.get_data(as_text=True)
        print(f"🔍 DEBUG: Raw body: '{raw_data}'")
        
        # Ahora intentar parsear JSON
        data = request.get_json(silent=True)
        print(f"🔍 DEBUG: Parsed JSON: {data}")
        
        if data is None:
            print("❌ DEBUG: No se pudo parsear JSON")
            return jsonify({'error': 'JSON inválido o vacío'}), 400
        
        # Validar campos obligatorios
        if 'personal_id' not in data:
            return jsonify({'error': 'Se requiere personal_id'}), 400
        if 'rol' not in data:
            return jsonify({'error': 'Se requiere rol'}), 400
        
        # Verificar que el evento exista
        evento = Evento.get_or_none(Evento.id == evento_id)
        if not evento:
            return jsonify({'error': 'Evento no encontrado'}), 404
        
        # Verificar que el personal exista
        personal = Personal.get_or_none(Personal.id == data['personal_id'])
        if not personal:
            return jsonify({'error': 'Personal no encontrado'}), 404
        
        # Verificar si ya está asignado a este evento
        asignacion_existente = PersonalEnEvento.get_or_none(
            (PersonalEnEvento.evento == evento) & 
            (PersonalEnEvento.personal == personal)
        )
        
        if asignacion_existente:
            return jsonify({'error': 'Este personal ya está asignado al evento'}), 400
        
        # Crear la asignación
        nueva_asignacion = PersonalEnEvento.create(
            evento=evento,
            personal=personal,
            rolEnELEvento=data['rol'],
            asistio=False
        )
        
        print("✅ DEBUG: Personal asignado correctamente")
        return jsonify({
            'success': True,
            'mensaje': 'Personal asignado al evento correctamente',
            'asignacion_id': nueva_asignacion.id
        }), 201
        
    except Exception as e:
        print(f"💥 DEBUG: Error inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error al asignar personal: {str(e)}'}), 500

# ✅ 10. Listar personal disponible para asignar (no asignado a este evento)
@eventos_bp.route('/<int:evento_id>/personal-disponible', methods=['GET'])
def obtener_personal_disponible(evento_id):
    try:
        # Verificar que el evento exista
        evento = Evento.get_or_none(Evento.id == evento_id)
        if not evento:
            return jsonify({'error': 'Evento no encontrado'}), 404
        
        # Obtener personal ya asignado a este evento
        personal_asignado = (PersonalEnEvento
                           .select(PersonalEnEvento.personal)
                           .where(PersonalEnEvento.evento == evento))
        
        personal_asignado_ids = [pa.personal.id for pa in personal_asignado]
        
        # Obtener personal NO asignado a este evento
        personal_disponible = (Personal
                             .select()
                             .where(Personal.id.not_in(personal_asignado_ids)))
        
        resultado = [{
            'id': p.id,
            'nombre': p.nombre,
            'apellido': p.apellido,
            'caracter': p.caracter,
            'correo': p.correo
        } for p in personal_disponible]
        
        return jsonify(resultado)
        
    except Exception as e:
        return jsonify({'error': f'Error al obtener personal disponible: {str(e)}'}), 500

# ✅ 11. Remover personal del evento
@eventos_bp.route('/<int:evento_id>/personal/<int:personal_id>', methods=['DELETE'])
def remover_personal_de_evento(evento_id, personal_id):
    try:
        # Verificar que exista la asignación
        asignacion = PersonalEnEvento.get_or_none(
            (PersonalEnEvento.evento == evento_id) & 
            (PersonalEnEvento.personal == personal_id)
        )
        
        if not asignacion:
            return jsonify({'error': 'Esta persona no está asignada a este evento'}), 404
        
        # Eliminar la asignación
        asignacion.delete_instance()
        
        return jsonify({'mensaje': 'Personal removido del evento correctamente'})
        
    except Exception as e:
        return jsonify({'error': f'Error al remover personal: {str(e)}'}), 500

# ✅ 12. Actualizar asistencia del personal
@eventos_bp.route('/<int:evento_id>/personal/<int:personal_id>/asistencia', methods=['PUT'])
def actualizar_asistencia_personal(evento_id, personal_id):
    try:
        data = request.get_json()
        
        if 'asistio' not in data:
            return jsonify({'error': 'Se requiere el campo asistio'}), 400
        
        # Verificar que exista la asignación
        asignacion = PersonalEnEvento.get_or_none(
            (PersonalEnEvento.evento == evento_id) & 
            (PersonalEnEvento.personal == personal_id)
        )
        
        if not asignacion:
            return jsonify({'error': 'Esta persona no está asignada a este evento'}), 404
        
        # Actualizar asistencia
        asignacion.asistio = data['asistio']
        asignacion.save()
        
        return jsonify({
            'mensaje': 'Asistencia actualizada correctamente',
            'asistio': asignacion.asistio
        })
        
    except Exception as e:
        return jsonify({'error': f'Error al actualizar asistencia: {str(e)}'}), 500
