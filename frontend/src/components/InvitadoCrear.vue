<template>
  <div class="invitado-crear-vista">
    <h2>Registrar Nuevo Invitado 📝</h2>

    <form @submit.prevent="crearInvitado" class="invitado-form">
      <h3>Datos Personales *</h3>
      <div class="form-row">
        <div class="form-group">
          <label for="nombre">Nombre *</label>
          <input type="text" id="nombre" v-model="form.nombre" required />
        </div>
        <div class="form-group">
          <label for="apellido">Apellido *</label>
          <input type="text" id="apellido" v-model="form.apellido" required />
        </div>
      </div>
      
      <div class="form-row">
        <div class="form-group">
          <label for="dni">DNI *</label>
          <input type="text" id="dni" v-model="form.dni" required />
        </div>
        <div class="form-group">
          <label for="correo">Correo *</label>
          <input type="email" id="correo" v-model="form.correo" required />
        </div>
      </div>
      
      <div class="form-group">
        <label for="telefono">Teléfono (Opcional)</label>
        <input type="tel" id="telefono" v-model="form.telefono" />
      </div>

      <h3>Clasificación de Invitado *</h3>
      <div class="form-group">
        <label for="caracter">Carácter *</label>
        <input type="text" id="caracter" v-model="form.caracter" required placeholder="Ej: Expositor, Estudiante, VIP" />
      </div>

      <button type="submit" :disabled="cargando">
        {{ cargando ? 'Registrando...' : 'Crear Invitado' }}
      </button>
      
      <p v-if="mensajeExito" class="success-message">{{ mensajeExito }}</p>
      <p v-if="errorForm" class="error-message">{{ errorForm }}</p>
    </form>
    
    <router-link to="/invitados" class="back-link">← Volver a la Lista de Invitados</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'InvitadoCrear',
  data() {
    return {
      form: {
        nombre: '',
        apellido: '',
        dni: '',
        correo: '',
        telefono: '', // Inicializar como string vacío
        caracter: ''
      },
      cargando: false,
      errorForm: null,
      mensajeExito: null
    };
  },
  methods: {
    crearInvitado() {
      this.cargando = true;
      this.errorForm = null;
      this.mensajeExito = null;

      // Clonamos el formulario para modificar el campo opcional
      const dataToSend = { ...this.form };
      
      // Si el teléfono está vacío, lo eliminamos para que Flask no intente guardarlo como cadena vacía
      if (!dataToSend.telefono) {
        delete dataToSend.telefono;
      }

      // La URL de tu API es POST /api/invitados/
      axios.post('http://localhost:5000/api/invitados/', dataToSend)
        .then(() => {
          this.mensajeExito = 'El invitado fue registrado exitosamente. Redireccionando...';
          // Limpiar el formulario y redirigir
          this.form = { nombre: '', apellido: '', dni: '', correo: '', telefono: '', caracter: '' };
          setTimeout(() => {
            this.$router.push('/invitados'); 
          }, 1500); 
        })
        .catch(err => {
          // Captura el error específico que envía tu controlador de Flask
          const msg = err.response && err.response.data && err.response.data.error 
                      ? err.response.data.error 
                      : 'Error de conexión o servidor.';
          this.errorForm = 'Fallo en el registro: ' + msg;
          console.error(err);
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  }
};
</script>

<style scoped>
.invitado-crear-vista {
    max-width: 600px;
    margin: 10px auto 0 auto;
    padding: 20px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}
.invitado-form {
    padding: 20px 0;
}
h3 {
    margin-top: 20px;
    border-bottom: 1px solid #eee;
    padding-bottom: 5px;
    color: #34495e;
}
.form-row {
    display: flex;
    gap: 15px;
}
.form-group {
    flex: 1;
    margin-bottom: 15px;
}
.form-group label {
    display: block;
    margin-bottom: 5px;
    font-weight: bold;
}
.form-group input {
    width: 100%;
    padding: 10px;
    border: 1px solid #ccc;
    border-radius: 5px;
    box-sizing: border-box;
}
button[type="submit"] {
    width: 100%;
    padding: 12px 20px;
    background-color: #3498db; 
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 1em;
    font-weight: bold;
    margin-top: 10px;
    transition: background-color 0.3s;
}
button[type="submit"]:hover:not(:disabled) {
    background-color: #2980b9;
}
button[type="submit"]:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
}
.success-message {
    color: #27ae60;
    font-weight: bold;
    margin-top: 10px;
}
.error-message {
    color: #e74c3c;
    font-weight: bold;
    margin-top: 10px;
}
.back-link {
    display: block;
    margin-top: 20px;
    text-align: center;
    color: #3498db;
    text-decoration: none;
}
</style>