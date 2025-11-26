from peewee import *
from datetime import datetime 

# ------------------------
# Conexión a MySQL
# ------------------------
db = MySQLDatabase(
    'eventos',# Nombre de tu base de datos
    user='root',
    host='127.0.0.1',
    port=3306 
)


class Direccion(Model):
    calle= CharField(max_length=15)
    altura= CharField(max_length=15)
    ciudad=CharField(max_length=30)
    provincia= CharField(max_length=30)
    observaciones=CharField(null=True)

    class Meta:
        database= db

class Persona(Model): 
    nombre=CharField(max_length=40)
    apellido=CharField(max_length=40)
    dni=CharField(max_length=40)
    correo=CharField(max_length=50)
    telefono=CharField(max_length=30)

    class Meta:
        database= db

class Sede(Model):
    nombre=CharField(max_length=30)
    asientos=IntegerField()
    capacidad=IntegerField()
    telefono=CharField(max_length=40)
    correo=CharField(max_length=50)
    direccion=ForeignKeyField(Direccion, null=True)

    class Meta:
        database=db

class Ingreso(Model):
    calle=CharField(max_length=100)
    altura=CharField(max_length=10)
    observaciones=TextField(null=True)
    sede=ForeignKeyField(Sede, backref='ingresos',null=True)

    class Meta:
        database=db


# 🟢 CORRECCIÓN CLAVE: Herencia explícita para asegurar la FK/PK
class Invitado(Persona):
    caracter=CharField(max_length=50, null=True)

    class Meta:
        database=db

class Rol(Model):
    nombre=CharField(max_length=40)

    class Meta:
        database=db

class Usuario(Model):
    nombre=CharField(max_length=40)
    clave=CharField(max_length=50, unique=True)
    activo=BooleanField()
    rol=ForeignKeyField(Rol, null=True)

    class Meta:
        database=db


# 🟢 CORRECCIÓN CLAVE: Herencia explícita para asegurar la FK/PK
class Personal(Persona): 
    # CLAVE: El ID del Personal es una Clave Foránea a Persona y es la Clave Primaria de esta tabla.
    caracter=CharField(max_length=50)

    class Meta:
        database=db

class Evento(Model):
    fecha=DateTimeField()
    hora=CharField()
    sede=ForeignKeyField(Sede)
    nombre=CharField(max_length=40)

    class Meta:
        database=db


class PersonalEnEvento(Model):
    personal=ForeignKeyField(Personal,backref='asignaciones',null=True)
    evento=ForeignKeyField(Evento, backref='personal', null=True)
    asistio=BooleanField()
    rolEnELEvento=CharField(max_length=50)

    class Meta:
        database=db

class Invitacion(Model):
    evento=ForeignKeyField(Evento, backref='invitaciones')
    invitado=ForeignKeyField(Invitado, backref='invitaciones')
    confirmo=BooleanField(default=False)
    asistio=BooleanField(default=False)
    ubicacion=CharField(max_length=100, null=True)

    class Meta:
        database=db

db.connect()
db.create_tables([
    Direccion, 
    Persona, 
    Sede, 
    Ingreso, 
    Invitado, 
    Rol, 
    Usuario, 
    Personal, 
    Evento, 
    PersonalEnEvento, 
    Invitacion
])
print("Se creo exitosamente")