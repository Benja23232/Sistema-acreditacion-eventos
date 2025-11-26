from flask import Blueprint, jsonify, request
from orm.modelos import Personal, Persona
from peewee import DoesNotExist, IntegrityError

personal_bp = Blueprint('personal', __name__)

# --- FUNCIÓN DE SERIALIZACIÓN SIMPLIFICADA ---
def serialize_personal_data(p):
    """Convierte el objeto Personal a un diccionario serializable."""
    return {
        'id': p.id,  # 🟢 Ahora p.id funciona directamente
        'nombre': p.nombre,
        'apellido': p.apellido,
        'dni': p.dni,
        'correo': p.correo,
        'telefono': p.telefono,
        'caracter': p.caracter 
    }

# -----------------------------------

# ✅ 1. Listar todo el personal
@personal_bp.route('/', methods=['GET'])
def listar_personal():
    # 🟢 Consulta directa, no necesita JOIN
    personal_lista = Personal.select()
    
    resultado = [serialize_personal_data(p) for p in personal_lista]
    return jsonify(resultado)

# -----------------------------------

# ✅ 2. Listar personal por id
@personal_bp.route('/<int:personal_id>', methods=['GET'])
def ver_personal(personal_id):
    try:
        # 🟢 Consulta directa
        personal = Personal.get(Personal.id == personal_id)
        return jsonify(serialize_personal_data(personal))
    except DoesNotExist:
        return jsonify({'error': 'Miembro del personal no encontrado'}), 404

# -----------------------------------

# ✅ 3. Crear nuevo personal (SIMPLIFICADO)
@personal_bp.route('/', methods=['POST'])
def crear_personal():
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
        
        # 🟢 CREACIÓN DIRECTA - Peewee maneja la herencia automáticamente
        nuevo_personal = Personal.create(
            nombre=data['nombre'],
            apellido=data['apellido'],
            dni=data['dni'],
            correo=data.get('correo', ''),
            telefono=data.get('telefono', ''),
            caracter=data['caracter']
        )
        
        return jsonify(serialize_personal_data(nuevo_personal)), 201
        
    except IntegrityError as e:
        return jsonify({'error': f'Error de integridad: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Error al crear personal: {str(e)}'}), 500

# -----------------------------------

# ✅ 4. Actualizar personal (SIMPLIFICADO)
@personal_bp.route('/<int:personal_id>', methods=['PUT'])
def actualizar_personal(personal_id):
    try:
        data = request.get_json()
        
        # Buscar el personal
        personal = Personal.get(Personal.id == personal_id)
        
        # Actualizar campos
        if 'nombre' in data:
            personal.nombre = data['nombre']
        if 'apellido' in data:
            personal.apellido = data['apellido']
        if 'dni' in data:
            # Verificar que el DNI no esté en uso por otra persona
            if data['dni'] != personal.dni:
                existe = Persona.get_or_none(Persona.dni == data['dni'])
                if existe and existe.id != personal_id:
                    return jsonify({'error': 'El DNI ya está en uso por otra persona'}), 400
            personal.dni = data['dni']
        if 'correo' in data:
            personal.correo = data['correo']
        if 'telefono' in data:
            personal.telefono = data['telefono']
        if 'caracter' in data:
            personal.caracter = data['caracter']
        
        # Guardar cambios
        personal.save()
        
        return jsonify(serialize_personal_data(personal))
        
    except DoesNotExist:
        return jsonify({'error': 'Miembro del personal no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al actualizar personal: {str(e)}'}), 500

# -----------------------------------

# ✅ 5. Eliminar personal (SIMPLIFICADO)
@personal_bp.route('/<int:personal_id>', methods=['DELETE'])
def eliminar_personal(personal_id):
    try:
        personal = Personal.get(Personal.id == personal_id)
        personal.delete_instance()  # 🟢 Elimina automáticamente de ambas tablas
        
        return jsonify({'mensaje': 'Personal eliminado correctamente'}), 200
        
    except DoesNotExist:
        return jsonify({'error': 'Miembro del personal no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al eliminar personal: {str(e)}'}), 500