<template>
  <div class="personal-crear-vista">
    <h2>Crear Nuevo Personal</h2>

    <div v-if="errorCarga" class="error-message">
      ⚠️ Error: {{ errorCarga }}
    </div>

    <form @submit.prevent="crearPersonal" class="personal-form">
      <div class="form-row">
        <div class="form-group">
          <label class="form-label">
            Nombre:
            <input 
              v-model="form.nombre" 
              type="text" 
              required 
              class="form-input"
              placeholder="Ingrese el nombre"
            />
          </label>
        </div>

        <div class="form-group">
          <label class="form-label">
            Apellido:
            <input 
              v-model="form.apellido" 
              type="text" 
              required 
              class="form-input"
              placeholder="Ingrese el apellido"
            />
          </label>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label class="form-label">
            DNI:
            <input 
              v-model="form.dni" 
              type="text" 
              required 
              class="form-input"
              placeholder="Ingrese el DNI"
              maxlength="15"
            />
          </label>
        </div>

        <div class="form-group">
          <label class="form-label">
            Carácter:
            <select v-model="form.caracter" required class="form-select">
              <option value="" disabled>Seleccionar carácter</option>
              <option value="Administrativo">Administrativo</option>
              <option value="Docente">Docente</option>
              <option value="Técnico">Técnico</option>
              <option value="Seguridad">Seguridad</option>
              <option value="Limpieza">Limpieza</option>
              <option value="Coordinador">Coordinador</option>
              <option value="Otro">Otro</option>
            </select>
          </label>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label class="form-label">
            Correo electrónico:
            <input 
              v-model="form.correo" 
              type="email" 
              class="form-input"
              placeholder="ejemplo@correo.com"
            />
          </label>
        </div>

        <div class="form-group">
          <label class="form-label">
            Teléfono:
            <input 
              v-model="form.telefono" 
              type="tel" 
              class="form-input"
              placeholder="Ingrese el teléfono"
            />
          </label>
        </div>
      </div>

      <div class="form-actions">
        <button 
          type="submit" 
          :disabled="cargando" 
          class="btn-submit"
        >
          {{ cargando ? 'Creando...' : 'Crear Personal' }}
        </button>
        
        <router-link to="/personal" class="btn-cancelar">
          Cancelar
        </router-link>
      </div>
    </form>

    <div v-if="mensaje" :class="['feedback-message', mensajeTipo]">
      {{ mensaje }}
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'PersonalCrear',
  data() {
    return {
      form: {
        nombre: '',
        apellido: '',
        dni: '',
        caracter: '',
        correo: '',
        telefono: ''
      },
      cargando: false,
      errorCarga: null,
      mensaje: '',
      mensajeTipo: 'success'
    }
  },
  methods: {
    async crearPersonal() {
      this.cargando = true;
      this.mensaje = '';
      this.errorCarga = null;

      try {
        await axios.post('http://localhost:5000/api/personal/', this.form);
        
        // Éxito
        this.mensaje = '✅ Personal creado exitosamente';
        this.mensajeTipo = 'success';
        
        // Limpiar formulario
        this.form = {
          nombre: '',
          apellido: '',
          dni: '',
          caracter: '',
          correo: '',
          telefono: ''
        };

        // Redirigir después de 2 segundos
        setTimeout(() => {
          this.$router.push('/personal');
        }, 2000);

      } catch (error) {
        console.error('Error al crear personal:', error);
        const msg = error.response && error.response.data && error.response.data.error 
                    ? error.response.data.error 
                    : 'Error de conexión o servidor.';
        this.mensaje = `❌ ${msg}`;
        this.mensajeTipo = 'error';
      } finally {
        this.cargando = false;
      }
    }
  }
}
</script>

<style scoped>
.personal-crear-vista {
  max-width: 800px;
  margin: 30px auto;
  padding: 20px;
  border: 1px solid #625e5eff;
  border-radius: 8px;
  background: #fcfaf9ff;
}

.personal-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-label {
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.form-input,
.form-select {
  padding: 10px;
  border: 1px solid #5c5959ff;
  border-radius: 5px;
  font-size: 1em;
  background: white;
  transition: border-color 0.3s;
}

.form-input:focus,
.form-select:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 5px rgba(52, 152, 219, 0.3);
}

.form-actions {
  display: flex;
  gap: 15px;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e0e0e0;
}

.btn-submit {
  padding: 12px 30px;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 5px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
  font-size: 1em;
}

.btn-submit:hover:not(:disabled) {
  background-color: #2980b9;
}

.btn-submit:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.btn-cancelar {
  padding: 12px 30px;
  background-color: #95a5a6;
  color: white;
  text-decoration: none;
  border-radius: 5px;
  font-weight: bold;
  transition: background-color 0.3s;
  text-align: center;
}

.btn-cancelar:hover {
  background-color: #7f8c8d;
}

.feedback-message {
  padding: 15px;
  margin-top: 20px;
  border-radius: 5px;
  font-weight: bold;
  text-align: center;
}

.feedback-message.success {
  color: #155724;
  background-color: #d4edda;
  border: 1px solid #c3e6cb;
}

.feedback-message.error {
  color: #dc3545;
  background-color: #f8d7da;
  border: 1px solid #f5c6cb;
}

.error-message {
  color: #dc3545;
  background-color: #f8d7da;
  border: 1px solid #f5c6cb;
  padding: 15px;
  border-radius: 5px;
  margin-bottom: 20px;
  font-weight: bold;
}

/* Responsive */
@media (max-width: 768px) {
  .personal-crear-vista {
    margin: 15px;
    padding: 15px;
  }

  .form-row {
    grid-template-columns: 1fr;
    gap: 15px;
  }

  .form-actions {
    flex-direction: column;
  }

  .btn-submit,
  .btn-cancelar {
    width: 100%;
    text-align: center;
  }
}
</style>