<template>
  <div class="sede-form-vista">
    <h2>{{ esEdicion ? 'Editar Sede' : 'Crear Nueva Sede' }} 🏛️</h2>

    <form @submit.prevent="guardarSede" class="sede-form">
      <!-- Información Básica -->
      <div class="form-section">
        <h3>Información Básica</h3>
        
        <div class="form-row">
          <div class="form-group">
            <label for="nombre">Nombre de la Sede *</label>
            <input
              id="nombre"
              v-model="form.nombre"
              type="text"
              required
              placeholder="Ej: Centro de Convenciones Principal"
              class="form-input"
            >
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="asientos">Número de Asientos *</label>
            <input
              id="asientos"
              v-model.number="form.asientos"
              type="number"
              required
              min="1"
              placeholder="Ej: 500"
              class="form-input"
            >
          </div>
          
          <div class="form-group">
            <label for="capacidad">Capacidad Total *</label>
            <input
              id="capacidad"
              v-model.number="form.capacidad"
              type="number"
              required
              min="1"
              placeholder="Ej: 800"
              class="form-input"
            >
            <small class="form-help">Capacidad máxima incluyendo espacios de pie</small>
          </div>
        </div>
      </div>

      <!-- Información de Contacto -->
      <div class="form-section">
        <h3>Información de Contacto</h3>
        
        <div class="form-row">
          <div class="form-group">
            <label for="telefono">Teléfono</label>
            <input
              id="telefono"
              v-model="form.telefono"
              type="tel"
              placeholder="Ej: 351-123-4567"
              class="form-input"
            >
          </div>
          
          <div class="form-group">
            <label for="correo">Correo Electrónico</label>
            <input
              id="correo"
              v-model="form.correo"
              type="email"
              placeholder="Ej: info@sede.com"
              class="form-input"
            >
          </div>
        </div>
      </div>

      <!-- Dirección -->
      <div class="form-section">
        <div class="section-header">
          <h3>Dirección</h3>
          <button type="button" @click="form.direccion = form.direccion ? null : {}" class="btn-toggle">
            {{ form.direccion ? '❌ Remover Dirección' : '📍 Agregar Dirección' }}
          </button>
        </div>
        
        <div v-if="form.direccion" class="direccion-form">
          <div class="form-row">
            <div class="form-group">
              <label for="calle">Calle *</label>
              <input
                id="calle"
                v-model="form.direccion.calle"
                type="text"
                required
                placeholder="Ej: Av. Principal"
                class="form-input"
              >
            </div>
            
            <div class="form-group">
              <label for="altura">Altura *</label>
              <input
                id="altura"
                v-model="form.direccion.altura"
                type="text"
                required
                placeholder="Ej: 123"
                class="form-input"
              >
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="ciudad">Ciudad *</label>
              <input
                id="ciudad"
                v-model="form.direccion.ciudad"
                type="text"
                required
                placeholder="Ej: Córdoba"
                class="form-input"
              >
            </div>
            
            <div class="form-group">
              <label for="provincia">Provincia *</label>
              <input
                id="provincia"
                v-model="form.direccion.provincia"
                type="text"
                required
                placeholder="Ej: Córdoba"
                class="form-input"
              >
            </div>
          </div>

          <div class="form-group">
            <label for="observaciones">Observaciones</label>
            <textarea
              id="observaciones"
              v-model="form.direccion.observaciones"
              placeholder="Información adicional sobre la ubicación..."
              class="form-textarea"
              rows="3"
            ></textarea>
          </div>
        </div>
        
        <div v-else class="no-direccion">
          <p>📍 No se ha asignado dirección a esta sede</p>
        </div>
      </div>

      <!-- Acciones -->
      <div class="form-actions">
        <button 
          type="submit" 
          :disabled="guardando" 
          class="btn-guardar"
        >
          {{ guardando ? 'Guardando...' : (esEdicion ? 'Actualizar Sede' : 'Crear Sede') }}
        </button>
        
        <router-link to="/sedes" class="btn-cancelar">
          Cancelar
        </router-link>
      </div>
    </form>

    <!-- Mensajes de feedback -->
    <div v-if="mensaje" :class="['feedback-message', mensajeTipo]">
      {{ mensaje }}
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'SedeForm',
  props: {
    sedeId: {
      type: String,
      default: null
    }
  },
  data() {
    return {
      form: {
        nombre: '',
        asientos: null,
        capacidad: null,
        telefono: '',
        correo: '',
        direccion: null
      },
      guardando: false,
      mensaje: '',
      mensajeTipo: 'success', // 'success' o 'error'
      cargando: false
    }
  },
  computed: {
    esEdicion() {
      return this.sedeId !== null;
    }
  },
  async mounted() {
    if (this.esEdicion) {
      await this.cargarSede();
    }
  },
  methods: {
    async cargarSede() {
      try {
        this.cargando = true;
        const response = await axios.get(`http://localhost:5000/api/sedes/${this.sedeId}`);
        const sede = response.data;
        
        this.form = {
          nombre: sede.nombre,
          asientos: sede.asientos,
          capacidad: sede.capacidad,
          telefono: sede.telefono || '',
          correo: sede.correo || '',
          direccion: sede.direccion ? { ...sede.direccion } : null
        };
      } catch (err) {
        console.error('Error al cargar sede:', err);
        this.mostrarMensaje('Error al cargar la sede', 'error');
      } finally {
        this.cargando = false;
      }
    },

    async guardarSede() {
      try {
        this.guardando = true;
        this.mensaje = '';

        // Validaciones adicionales
        if (this.form.asientos > this.form.capacidad) {
          this.mostrarMensaje('El número de asientos no puede ser mayor que la capacidad total', 'error');
          return;
        }

        const url = this.esEdicion 
          ? `http://localhost:5000/api/sedes/${this.sedeId}`
          : 'http://localhost:5000/api/sedes/';
        
        const method = this.esEdicion ? 'PUT' : 'POST';

        const response = await axios({
          method,
          url,
          data: this.form
        });
        console.log("sede creada", response.data);

        const accion = this.esEdicion ? 'actualizada' : 'creada';
        this.mostrarMensaje(`✅ Sede ${accion} exitosamente`, 'success');
        
        // Redirigir después de 1.5 segundos
        setTimeout(() => {
          this.$router.push('/sedes');
        }, 1500);

      } catch (err) {
        console.error('Error al guardar sede:', err);
        const mensajeError = err.response?.data?.error || `Error al ${this.esEdicion ? 'actualizar' : 'crear'} la sede`;
        this.mostrarMensaje(mensajeError, 'error');
      } finally {
        this.guardando = false;
      }
    },

    mostrarMensaje(texto, tipo) {
      this.mensaje = texto;
      this.mensajeTipo = tipo;
    }
  }
}
</script>

<style scoped>
h2{
    margin:auto;
    text-align:center;
    padding:10px;
}
.sede-form-vista {
  max-width: 800px;
  margin: 30px auto;
  padding: 20px;
}

.sede-form {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.form-section {
  margin-bottom: 30px;
  padding-bottom: 25px;
  border-bottom: 1px solid #eee;
}

.form-section:last-of-type {
  border-bottom: none;
}

.form-section h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  font-size: 1.2em;
  border-left: 4px solid #3498db;
  padding-left: 10px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.btn-toggle {
  padding: 8px 12px;
  background-color: #95a5a6;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9em;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #34495e;
}

.form-input, .form-textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 1em;
  transition: border-color 0.2s;
}

.form-input:focus, .form-textarea:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 2px rgba(52, 152, 219, 0.2);
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
}

.form-help {
  display: block;
  margin-top: 5px;
  font-size: 0.8em;
  color: #6c757d;
}

.direccion-form {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.no-direccion {
  text-align: center;
  padding: 30px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 2px dashed #dee2e6;
  color: #6c757d;
}

.form-actions {
  display: flex;
  gap: 15px;
  justify-content: flex-end;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.btn-guardar {
  padding: 12px 30px;
  background-color: #27ae60;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1em;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-guardar:hover:not(:disabled) {
  background-color: #219653;
}

.btn-guardar:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.btn-cancelar {
  padding: 12px 30px;
  background-color: #95a5a6;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-weight: 600;
  transition: background-color 0.2s;
}

.btn-cancelar:hover {
  background-color: #7f8c8d;
}

.feedback-message {
  padding: 15px;
  margin-top: 20px;
  border-radius: 6px;
  font-weight: 600;
  text-align: center;
}

.feedback-message.success {
  background-color: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.feedback-message.error {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

/* Responsive */
@media (max-width: 768px) {
  .sede-form {
    padding: 20px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
    gap: 0;
  }
  
  .section-header {
    flex-direction: column;
    gap: 10px;
    align-items: stretch;
  }
  
  .form-actions {
    flex-direction: column;
  }
}
</style>