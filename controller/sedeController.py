from flask import Blueprint, jsonify, request
# 1. Importaciones necesarias: 
#    - Blueprint: Clase fundamental de Flask para organizar rutas.
#    - jsonify: Función para convertir resultados de Python (listas/diccionarios) a respuestas JSON.
#    - request: Objeto para manejar datos de entrada (aunque no se usa en los GET, es estándar).

from orm.modelos import Sede, Direccion 
# 2. Importa los modelos ORM (Peewee) necesarios para este controlador.
from peewee import JOIN # Importa JOIN para realizar consultas con JOIN en la base de datos.

# ----------------- INICIALIZACIÓN DEL BLUEPRINT -----------------

sedes_bp = Blueprint('sedes', __name__)
# 3. Define e inicializa el Blueprint (plano) llamado 'sedes'. 
#    Todas las rutas definidas aquí tendrán el prefijo `/api/sedes` (definido en app.py).

# ----------------- 1. RUTA PARA LISTAR TODAS LAS SEDES -----------------

@sedes_bp.route('/', methods=['GET'])
# 4. Decorador de ruta: Registra la función 'listar_sedes' para manejar peticiones GET a la URL base del Blueprint.
#    (Ruta final: http://localhost:5000/api/sedes/)
def listar_sedes():
# 5. Define la función manejadora de la ruta.
    
    # Usamos .join() para cargar la información de Direccion en la misma consulta
    sedes = Sede.select(Sede, Direccion).join(Direccion, JOIN.LEFT_OUTER)
# 6. Realiza la consulta a la base de datos: 
#    - Selecciona datos de Sede y Direccion.
#    - Usa JOIN.LEFT_OUTER: Incluye sedes incluso si no tienen una Dirección asignada (útil para `null=True`).
             
    resultado = [{
# 7. Inicia la construcción de la lista de diccionarios (respuesta JSON).
        'id': s.id,
        'nombre': s.nombre,
        'asientos': s.asientos,
        'capacidad': s.capacidad,
        'telefono': s.telefono,
        'correo': s.correo,
        # Manejo de la relación con Direccion (Foreign Key)
        'direccion': {
            'id': s.direccion.id,
            'calle': s.direccion.calle,
            'altura': s.direccion.altura,
            'ciudad': s.direccion.ciudad,
            'provincia': s.direccion.provincia,
        } if s.direccion else None 
# 8. Si existe una 's.direccion' (no es None), crea un diccionario anidado con los detalles de la dirección. Si no, retorna `None`.
    } for s in sedes]
# 9. List Comprehension: Itera sobre la lista de objetos `sedes` y convierte cada uno en el diccionario `resultado`.
    
    return jsonify(resultado)
# 10. Convierte la lista `resultado` en una respuesta JSON y la retorna con el código HTTP 200 (OK).

# ----------------- 2. RUTA PARA VER SEDE POR ID -----------------

@sedes_bp.route('/<int:sede_id>', methods=['GET'])
# 11. Decorador de ruta dinámico: Captura un entero (`<int:sede_id>`) de la URL.
#     (Ruta final: http://localhost:5000/api/sedes/1)
def ver_sede(sede_id):
# 12. Define la función, aceptando el ID capturado como argumento.
    
    sede = (Sede
            .select(Sede, Direccion)
            .join(Direccion, JOIN.LEFT_OUTER)
            .where(Sede.id == sede_id)
            .get_or_none())
# 13. Realiza la consulta: Busca una sola Sede que coincida con el ID y une los datos de Direccion. Si no la encuentra, retorna `None`.
    
    if not sede:
# 14. Verifica si el objeto Sede fue encontrado.
        return jsonify({'error': 'Sede no encontrada'}), 404
# 15. Si no se encuentra, retorna un JSON de error con el código de estado HTTP 404.

    resultado = {
# 16. Construye el diccionario para la sede individual (similar al paso 7).
        'id': sede.id,
        'nombre': sede.nombre,
        'asientos': sede.asientos,
        'capacidad': sede.capacidad,
        'telefono': sede.telefono,
        'correo': sede.correo,
        'direccion': {
            'id': sede.direccion.id,
            'calle': sede.direccion.calle,
            'altura': sede.direccion.altura,
            'ciudad': sede.direccion.ciudad,
            'provincia': sede.direccion.provincia,
        } if sede.direccion else None
    }
    return jsonify(resultado)
# 17. Retorna los detalles de la sede individual en formato JSON.
# ----------------- 3. RUTA PARA CREAR NUEVA SEDE -----------------

@sedes_bp.route('/', methods=['POST'])
def crear_sede():
    try:
        data = request.get_json()
        
        # Validar campos obligatorios
        campos_obligatorios = ['nombre', 'asientos', 'capacidad']
        for campo in campos_obligatorios:
            if campo not in data or not data[campo]:
                return jsonify({'error': f'El campo {campo} es obligatorio'}), 400
        
        # Crear dirección si se proporciona
        direccion_obj = None
        if 'direccion' in data and data['direccion']:
            direccion_data = data['direccion']
            direccion_obj = Direccion.create(
                calle=direccion_data.get('calle', ''),
                altura=direccion_data.get('altura', ''),
                ciudad=direccion_data.get('ciudad', ''),
                provincia=direccion_data.get('provincia', ''),
                observaciones=direccion_data.get('observaciones', '')
            )
        
        # Crear sede
        nueva_sede = Sede.create(
            nombre=data['nombre'],
            asientos=data['asientos'],
            capacidad=data['capacidad'],
            telefono=data.get('telefono', ''),
            correo=data.get('correo', ''),
            direccion=direccion_obj  # Puede ser None
        )
        
        # Retornar la sede creada con sus relaciones
        sede_completa = (Sede
                        .select(Sede, Direccion)
                        .join(Direccion, JOIN.LEFT_OUTER)
                        .where(Sede.id == nueva_sede.id)
                        .get())
        
        resultado = {
            'id': sede_completa.id,
            'nombre': sede_completa.nombre,
            'asientos': sede_completa.asientos,
            'capacidad': sede_completa.capacidad,
            'telefono': sede_completa.telefono,
            'correo': sede_completa.correo,
            'direccion': {
                'id': sede_completa.direccion.id,
                'calle': sede_completa.direccion.calle,
                'altura': sede_completa.direccion.altura,
                'ciudad': sede_completa.direccion.ciudad,
                'provincia': sede_completa.direccion.provincia,
                'observaciones': sede_completa.direccion.observaciones,
            } if sede_completa.direccion else None
        }
        
        return jsonify(resultado), 201
        
    except Exception as e:
        return jsonify({'error': f'Error al crear sede: {str(e)}'}), 500

# ----------------- 4. RUTA PARA ACTUALIZAR SEDE -----------------

@sedes_bp.route('/<int:sede_id>', methods=['PUT'])
def actualizar_sede(sede_id):
    try:
        data = request.get_json()
        
        # Obtener la sede existente
        sede = (Sede
                .select(Sede, Direccion)
                .join(Direccion, JOIN.LEFT_OUTER)
                .where(Sede.id == sede_id)
                .get())
        
        # Actualizar campos básicos de la sede
        if 'nombre' in data:
            sede.nombre = data['nombre']
        if 'asientos' in data:
            sede.asientos = data['asientos']
        if 'capacidad' in data:
            sede.capacidad = data['capacidad']
        if 'telefono' in data:
            sede.telefono = data['telefono']
        if 'correo' in data:
            sede.correo = data['correo']
        
        # Actualizar o crear dirección
        if 'direccion' in data:
            if sede.direccion and data['direccion']:
                # Actualizar dirección existente
                direccion_data = data['direccion']
                if 'calle' in direccion_data:
                    sede.direccion.calle = direccion_data['calle']
                if 'altura' in direccion_data:
                    sede.direccion.altura = direccion_data['altura']
                if 'ciudad' in direccion_data:
                    sede.direccion.ciudad = direccion_data['ciudad']
                if 'provincia' in direccion_data:
                    sede.direccion.provincia = direccion_data['provincia']
                if 'observaciones' in direccion_data:
                    sede.direccion.observaciones = direccion_data['observaciones']
                sede.direccion.save()
            elif data['direccion'] and not sede.direccion:
                # Crear nueva dirección
                direccion_data = data['direccion']
                nueva_direccion = Direccion.create(
                    calle=direccion_data.get('calle', ''),
                    altura=direccion_data.get('altura', ''),
                    ciudad=direccion_data.get('ciudad', ''),
                    provincia=direccion_data.get('provincia', ''),
                    observaciones=direccion_data.get('observaciones', '')
                )
                sede.direccion = nueva_direccion
        
        sede.save()
        
        # Retornar sede actualizada
        resultado = {
            'id': sede.id,
            'nombre': sede.nombre,
            'asientos': sede.asientos,
            'capacidad': sede.capacidad,
            'telefono': sede.telefono,
            'correo': sede.correo,
            'direccion': {
                'id': sede.direccion.id,
                'calle': sede.direccion.calle,
                'altura': sede.direccion.altura,
                'ciudad': sede.direccion.ciudad,
                'provincia': sede.direccion.provincia,
                'observaciones': sede.direccion.observaciones,
            } if sede.direccion else None
        }
        
        return jsonify(resultado)
        
    except Sede.DoesNotExist:
        return jsonify({'error': 'Sede no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al actualizar sede: {str(e)}'}), 500

# ----------------- 5. RUTA PARA ELIMINAR SEDE -----------------

@sedes_bp.route('/<int:sede_id>', methods=['DELETE'])
def eliminar_sede(sede_id):
    try:
        from orm.modelos import Evento  # Importar aquí para evitar circular imports
        
        sede = Sede.get(Sede.id == sede_id)
        
        # Verificar si la sede tiene eventos asociados (Caso de uso: "No se puede eliminar una sede asociada a un evento")
        eventos_asociados = Evento.select().where(Evento.sede == sede).count()
        if eventos_asociados > 0:
            return jsonify({
                'error': f'No se puede eliminar la sede. Tiene {eventos_asociados} evento(s) asociado(s).'
            }), 400
        
        # Eliminar sede y su dirección si existe
        direccion_a_eliminar = sede.direccion
        sede.delete_instance()
        
        if direccion_a_eliminar:
            direccion_a_eliminar.delete_instance()
        
        return jsonify({'mensaje': 'Sede eliminada correctamente'})
        
    except Sede.DoesNotExist:
        return jsonify({'error': 'Sede no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al eliminar sede: {str(e)}'}), 500

# ----------------- 6. RUTA PARA VERIFICAR DISPONIBILIDAD -----------------

@sedes_bp.route('/<int:sede_id>/disponibilidad', methods=['POST'])
def verificar_disponibilidad(sede_id):
    try:
        from orm.modelos import Evento
        from datetime import datetime
        
        data = request.get_json()
        
        # Validar campos requeridos
        if 'fecha' not in data or 'hora' not in data:
            return jsonify({'error': 'Se requieren fecha y hora para verificar disponibilidad'}), 400
        
        # Verificar si la sede existe
        sede = Sede.get_or_none(Sede.id == sede_id)
        if not sede:
            return jsonify({'error': 'Sede no encontrada'}), 404
        
        # Verificar si hay eventos en la misma sede, fecha y hora
        # (Caso de uso: "sede ocupada por otro evento")
        eventos_conflicto = Evento.select().where(
            (Evento.sede == sede_id) &
            (Evento.fecha == data['fecha']) &
            (Evento.hora == data['hora'])
        ).count()
        
        disponible = eventos_conflicto == 0
        
        return jsonify({
            'disponible': disponible,
            'sede_id': sede_id,
            'sede_nombre': sede.nombre,
            'fecha_consultada': data['fecha'],
            'hora_consultada': data['hora'],
            'mensaje': 'Sede disponible' if disponible else 'Sede ocupada en esa fecha/hora por otro evento'
        })
        
    except Exception as e:
        return jsonify({'error': f'Error al verificar disponibilidad: {str(e)}'}), 500