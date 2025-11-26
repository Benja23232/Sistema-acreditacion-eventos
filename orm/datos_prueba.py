import sys
import os
sys.path.append(os.path.dirname(__file__))

from modelos import *
from datetime import datetime

def crear_datos_prueba():
    try:
        print("🎪 Creando datos de prueba para el sistema de eventos...")
        
        # 🔥 VERIFICAR SI LA CONEXIÓN ESTÁ ABIERTA Y MANEJARLA
        if db.is_closed():
            db.connect()
            conexion_abierta = False
        else:
            conexion_abierta = True
            print("ℹ️  Usando conexión existente...")
        
        # 🔥 LIMPIAR DATOS EXISTENTES (opcional - comenta si quieres conservar datos)
        print("🗑️  Limpiando datos existentes...")
        try:
            # Orden inverso por dependencias
            Invitacion.delete().execute()
            PersonalEnEvento.delete().execute()
            Evento.delete().execute()
            Usuario.delete().execute()
            Ingreso.delete().execute()
            Sede.delete().execute()
            Direccion.delete().execute()
            Personal.delete().execute()
            Invitado.delete().execute()
            Persona.delete().execute()
            Rol.delete().execute()
            print("✅ Datos existentes eliminados")
        except Exception as e:
            print(f"⚠️  Error al limpiar datos (puede ser normal si no hay datos): {e}")
        
        # ========================
        # 1. CREAR ROLES
        # ========================
        print("\n👥 Creando roles...")
        rol_admin = Rol.create(nombre="Administrador")
        rol_organizador = Rol.create(nombre="Organizador")
        rol_invitado = Rol.create(nombre="Invitado")
        print("✅ Roles creados")
        
        # ========================
        # 2. CREAR USUARIOS
        # ========================
        print("\n👤 Creando usuarios...")
        usuario_admin = Usuario.create(
            nombre="Admin Principal",
            clave="admin123",
            activo=True,
            rol=rol_admin
        )
        usuario_org = Usuario.create(
            nombre="Organizador Eventos",
            clave="org123", 
            activo=True,
            rol=rol_organizador
        )
        print("✅ Usuarios creados")
        
        # ========================
        # 3. CREAR DIRECCIONES
        # ========================
        print("\n🏢 Creando direcciones...")
        direccion_centro = Direccion.create(
            calle="Av. Principal",
            altura="123",
            ciudad="Córdoba",
            provincia="Córdoba",
            observaciones="Frente a la plaza central"
        )
        direccion_norte = Direccion.create(
            calle="Av. Norte",
            altura="456",
            ciudad="Córdoba", 
            provincia="Córdoba",
            observaciones="Zona comercial"
        )
        direccion_sur = Direccion.create(
            calle="Av. Sur",
            altura="789",
            ciudad="Córdoba",
            provincia="Córdoba", 
            observaciones="Cerca del parque"
        )
        print("✅ Direcciones creadas")
        
        # ========================
        # 4. CREAR SEDES
        # ========================
        print("\n🏛️ Creando sedes...")
        sede_centro = Sede.create(
            nombre="Centro de Convenciones",
            asientos=500,
            capacidad=800,
            telefono="351-123-4567",
            correo="centro@eventos.com",
            direccion=direccion_centro
        )
        sede_norte = Sede.create(
            nombre="Salón Norte",
            asientos=200,
            capacidad=300,
            telefono="351-987-6543",
            correo="norte@eventos.com", 
            direccion=direccion_norte
        )
        sede_sur = Sede.create(
            nombre="Auditorio Sur",
            asientos=150,
            capacidad=250,
            telefono="351-555-8899",
            correo="sur@eventos.com",
            direccion=direccion_sur
        )
        print("✅ Sedes creadas")
        
        # ========================
        # 5. CREAR INGRESOS
        # ========================
        print("\n🚪 Creando ingresos...")
        Ingreso.create(
            calle="Av. Principal",
            altura="123",
            observaciones="Entrada principal",
            sede=sede_centro
        )
        Ingreso.create(
            calle="Calle Lateral", 
            altura="124",
            observaciones="Entrada secundaria",
            sede=sede_centro
        )
        print("✅ Ingresos creados")
        
        # ========================
        # 6. CREAR PERSONAL
        # ========================
        print("\n👔 Creando personal...")
        personal_1 = Personal.create(
            nombre="Ana",
            apellido="García",
            dni="30123456",
            correo="ana.garcia@empresa.com",
            telefono="351-111-2233",
            caracter="Coordinador"
        )
        personal_2 = Personal.create(
            nombre="Luis",
            apellido="Martínez", 
            dni="30234567",
            correo="luis.martinez@empresa.com",
            telefono="351-222-3344",
            caracter="Logística"
        )
        personal_3 = Personal.create(
            nombre="Marta",
            apellido="Rodríguez",
            dni="30345678",
            correo="marta.rodriguez@empresa.com", 
            telefono="351-333-4455",
            caracter="Seguridad"
        )
        personal_4 = Personal.create(
            nombre="Carlos",
            apellido="Fernández",
            dni="30456789",
            correo="carlos.fernandez@empresa.com",
            telefono="351-444-5566", 
            caracter="Atención al Público"
        )
        print("✅ Personal creado")
        
        # ========================
        # 7. CREAR INVITADOS
        # ========================
        print("\n🎫 Creando invitados...")
        invitado_1 = Invitado.create(
            nombre="María",
            apellido="López",
            dni="20123456",
            correo="maria.lopez@gmail.com",
            telefono="351-555-6677",
            caracter="VIP"
        )
        invitado_2 = Invitado.create(
            nombre="Juan",
            apellido="Pérez",
            dni="20234567", 
            correo="juan.perez@gmail.com",
            telefono="351-666-7788",
            caracter="Expositor"
        )
        invitado_3 = Invitado.create(
            nombre="Laura",
            apellido="Gómez",
            dni="20345678",
            correo="laura.gomez@gmail.com",
            telefono="351-777-8899", 
            caracter="Patrocinador"
        )
        invitado_4 = Invitado.create(
            nombre="Pedro",
            apellido="Sánchez",
            dni="20456789",
            correo="pedro.sanchez@gmail.com",
            telefono="351-888-9900",
            caracter="Prensa"
        )
        invitado_5 = Invitado.create(
            nombre="Sofia",
            apellido="Díaz",
            dni="20567890",
            correo="sofia.diaz@gmail.com", 
            telefono="351-999-0011",
            caracter="Invitado Especial"
        )
        print("✅ Invitados creados")
        
        # ========================
        # 8. CREAR EVENTOS
        # ========================
        print("\n🎭 Creando eventos...")
        evento_1 = Evento.create(
            nombre="Conferencia de Tecnología 2024",
            fecha=datetime(2024, 3, 15),
            hora="09:00",
            sede=sede_centro
        )
        evento_2 = Evento.create(
            nombre="Workshop de Marketing Digital",
            fecha=datetime(2024, 3, 20),
            hora="14:00", 
            sede=sede_norte
        )
        evento_3 = Evento.create(
            nombre="Gala de Premios Anuales",
            fecha=datetime(2024, 3, 25),
            hora="20:00",
            sede=sede_sur
        )
        print("✅ Eventos creados")
        
        # ========================
        # 9. ASIGNAR PERSONAL A EVENTOS
        # ========================
        print("\n🔧 Asignando personal a eventos...")
        PersonalEnEvento.create(
            personal=personal_1,
            evento=evento_1,
            asistio=True,
            rolEnELEvento="Coordinador General"
        )
        PersonalEnEvento.create(
            personal=personal_2,
            evento=evento_1, 
            asistio=True,
            rolEnELEvento="Logística"
        )
        PersonalEnEvento.create(
            personal=personal_3,
            evento=evento_1,
            asistio=False,
            rolEnELEvento="Seguridad"
        )
        PersonalEnEvento.create(
            personal=personal_1,
            evento=evento_2,
            asistio=True, 
            rolEnELEvento="Organizador"
        )
        PersonalEnEvento.create(
            personal=personal_4,
            evento=evento_3,
            asistio=False,
            rolEnELEvento="Recepcionista"
        )
        print("✅ Personal asignado a eventos")
        
        # ========================
        # 10. CREAR INVITACIONES
        # ========================
        print("\n📨 Creando invitaciones...")
        Invitacion.create(
            evento=evento_1,
            invitado=invitado_1,
            confirmo=True,
            asistio=True,
            ubicacion="Fila 1, Asiento 5"
        )
        Invitacion.create(
            evento=evento_1,
            invitado=invitado_2,
            confirmo=True,
            asistio=False,
            ubicacion="Fila 2, Asiento 3" 
        )
        Invitacion.create(
            evento=evento_1,
            invitado=invitado_3,
            confirmo=False,
            asistio=False,
            ubicacion="Fila 3, Asiento 8"
        )
        Invitacion.create(
            evento=evento_2,
            invitado=invitado_4,
            confirmo=True,
            asistio=True,
            ubicacion="Primera fila"
        )
        Invitacion.create(
            evento=evento_3,
            invitado=invitado_5,
            confirmo=False, 
            asistio=False,
            ubicacion="Mesa principal"
        )
        Invitacion.create(
            evento=evento_3,
            invitado=invitado_1,
            confirmo=True,
            asistio=True,
            ubicacion="Mesa 2"
        )
        print("✅ Invitaciones creadas")
        
        # ========================
        # 📊 RESUMEN FINAL
        # ========================
        print("\n" + "="*50)
        print("📊 RESUMEN DE DATOS CREADOS")
        print("="*50)
        print(f"👥 Roles: {Rol.select().count()}")
        print(f"👤 Usuarios: {Usuario.select().count()}")
        print(f"🏢 Direcciones: {Direccion.select().count()}")
        print(f"🏛️ Sedes: {Sede.select().count()}")
        print(f"🚪 Ingresos: {Ingreso.select().count()}")
        print(f"👔 Personal: {Personal.select().count()}")
        print(f"🎫 Invitados: {Invitado.select().count()}")
        print(f"🎭 Eventos: {Evento.select().count()}")
        print(f"🔧 Personal en eventos: {PersonalEnEvento.select().count()}")
        print(f"📨 Invitaciones: {Invitacion.select().count()}")
        print("="*50)
        print("🎉 ¡Datos de prueba creados exitosamente!")
        print("\n🔑 Credenciales de acceso:")
        print("   Usuario: Admin Principal")
        print("   Clave: admin123")
        print("   Rol: Administrador")
        
    except Exception as e:
        print(f"❌ Error creando datos de prueba: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 🔥 SOLO CERRAR LA CONEXIÓN SI NOSOTROS LA ABRIMOS
        if not conexion_abierta and not db.is_closed():
            db.close()
            print("🔌 Conexión cerrada")

if __name__ == '__main__':
    crear_datos_prueba()