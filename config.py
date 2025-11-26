import os

# Clave secreta para JWT - ¡IMPORTANTE!
# Esta clave se usa para firmar los tokens de autenticación
SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-secreta-para-desarrollo-eventos'

# Configuración de base de datos MySQL con XAMPP
DATABASE = {
    'name': 'eventos',           # Nombre de tu base de datos
    'user': 'root',              # Usuario de MySQL (root es el default en XAMPP)
    'password': '',              # Contraseña (vacía es el default en XAMPP)
    'host': 'localhost',         # Servidor
    'port': 3306,                # Puerto de MySQL
    'engine': 'peewee.MySQLDatabase'  # Tipo de base de datos
}