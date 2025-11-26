<template>
  <div class="evento-editar">
    <div class="header">
      <h1>✏️ Editar Evento</h1>
      <router-link to="/eventos" class="btn-volver">⬅️ Volver a la lista</router-link>
    </div>

    <!-- Estado: Cargando -->
    <div v-if="cargando" class="estado-cargando">
      <div class="loading-spinner"></div>
      <p>Cargando información del evento... ⏳</p>
    </div>

    <!-- Estado: Error -->
    <div v-else-if="error" class="estado-error">
      <h2>⚠️ Error al cargar el evento</h2>
      <p>{{ error }}</p>
      <router-link to="/eventos" class="btn-volver">⬅️ Volver a la lista</router-link>
    </div>

    <!-- Formulario de Edición -->
    <form v-else-if="evento" @submit.prevent="guardarCambios" class="formulario-evento">
      <div class="form-grid">
        
        <!-- Información Básica -->
        <div class="form-section">
          <h3>📋 Información Básica</h3>
          
          <div class="form-group">
            <label for="nombre">Nombre del Evento *</label>
            <input
              id="nombre"
              v-model="formData.nombre"
              type="text"
              required
              placeholder="Ingresa el nombre del evento"
            >
          </div>

          <div class="form-group">
            <label for="descripcion">Descripción</label>
            <textarea
              id="descripcion"
              v-model="formData.descripcion"
              rows="4"
              placeholder="Describe el evento..."
            ></textarea>
          </div>
        </div>

        <!-- Fecha y Hora -->
        <div class="form-section">
          <h3>📅 Fecha y Hora</h3>
          
          <div class="form-group">
            <label for="fecha">Fecha del Evento *</label>
            <input
              id="fecha"
              v-model="formData.fecha"
              type="date"
              required
            >
          </div>

          <div class="form-group">
            <label for="hora">Hora del Evento *</label>
            <input
              id="hora"
              v-model="formData.hora"
              type="time"
              required
            >
          </div>
        </div>

        <!-- Ubicación -->
        <div class="form-section">
          <h3>📍 Ubicación</h3>
          
          <div class="form-group">
            <label for="lugar">Lugar *</label>
            <input
              id="lugar"
              v-model="formData.lugar"
              type="text"
              required
              placeholder="Dirección o nombre del lugar"
            >
          </div>

          <div class="form-group">
            <label for="capacidad">Capacidad Máxima</label>
            <input
              id="capacidad"
              v-model="formData.capacidad"
              type="number"
              min="1"
              placeholder="Número de personas"
            >
          </div>
        </div>

        <!-- Configuraciones Adicionales -->
        <div class="form-section">
          <h3>⚙️ Configuraciones</h3>
          
          <div class="form-group checkbox-group">
            <label class="checkbox-label">
              <input
                v-model="formData.activo"
                type="checkbox"
              >
              <span class="checkmark"></span>
              Evento activo
            </label>
          </div>

          <div class="form-group">
            <label for="categoria">Categoría</label>
            <select id="categoria" v-model="formData.categoria">
              <option value="">Selecciona una categoría</option>
              <option value="conferencia">Conferencia</option>
              <option value="taller">Taller</option>
              <option value="seminario">Seminario</option>
              <option value="social">Evento Social</option>
              <option value="deportivo">Evento Deportivo</option>
              <option value="cultural">Evento Cultural</option>
            </select>
          </div>
        </div>

      </div>

      <!-- Botones de Acción -->
      <div class="acciones-formulario">
        <button
          type="button"
          @click="cancelarEdicion"
          class="btn-cancelar"
          :disabled="guardando"
        >
          ❌ Cancelar
        </button>
        
        <button
          type="submit"
          class="btn-guardar"
          :disabled="guardando"
        >
          <span v-if="guardando">⏳ Guardando...</span>
          <span v-else>💾 Guardar Cambios</span>
        </button>
      </div>
    </form>

    <!-- Estado: No hay datos -->
    <div v-else class="no-data">
      <h2>📭 No se encontró el evento</h2>
      <p>El evento que intentas editar no existe.</p>
      <router-link to="/eventos" class="btn-volver">⬅️ Volver a la lista</router-link>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'EventoEditar',
  data() {
    return {
      evento: null,
      formData: {
        nombre: '',
        descripcion: '',
        fecha: '',
        hora: '',
        lugar: '',
        capacidad: '',
        activo: true,
        categoria: ''
      },
      cargando: true,
      guardando: false,
      error: null
    }
  },
  methods: {
    // Cargar los datos del evento
    async cargarEvento() {
      const id = this.$route.params.id
      
      try {
        const response = await axios.get(`http://localhost:5000/api/eventos/${id}/detalle`)
        this.evento = response.data.evento
        
        // Llenar el formulario con los datos actuales
        this.formData = {
          nombre: this.evento.nombre || '',
          descripcion: this.evento.descripcion || '',
          fecha: this.formatearFechaParaInput(this.evento.fecha),
          hora: this.evento.hora || '',
          lugar: this.evento.lugar || '',
          capacidad: this.evento.capacidad || '',
          activo: this.evento.activo !== false, // Por defecto true
          categoria: this.evento.categoria || ''
        }
        
      } catch (error) {
        console.error('Error al cargar el evento:', error)
        if (error.response?.status === 404) {
          this.error = 'El evento no fue encontrado.'
        } else {
          this.error = 'Error al cargar la información del evento.'
        }
      } finally {
        this.cargando = false
      }
    },

    // Formatear fecha para input type="date"
    formatearFechaParaInput(fechaString) {
      if (!fechaString) return ''
      try {
        const fecha = new Date(fechaString)
        return fecha.toISOString().split('T')[0]
      } catch (e) {
        return fechaString
      }
    },

    // Guardar los cambios
    async guardarCambios() {
      this.guardando = true
      
      try {
        const id = this.$route.params.id
        
        // Preparar datos para enviar
        const datosActualizados = {
          nombre: this.formData.nombre,
          descripcion: this.formData.descripcion,
          fecha: this.formData.fecha,
          hora: this.formData.hora,
          lugar: this.formData.lugar,
          capacidad: this.formData.capacidad ? parseInt(this.formData.capacidad) : null,
          activo: this.formData.activo,
          categoria: this.formData.categoria
        }

        // Enviar actualización
        await axios.put(`http://localhost:5000/api/eventos/${id}`, datosActualizados)
        
        // Redirigir a la lista de eventos con mensaje de éxito
        this.$router.push({
          path: '/eventos',
          query: { actualizado: 'true' }
        })
        
      } catch (error) {
        console.error('Error al actualizar el evento:', error)
        alert('❌ Error al guardar los cambios. Por favor, intenta nuevamente.')
      } finally {
        this.guardando = false
      }
    },

    // Cancelar edición
    cancelarEdicion() {
      if (confirm('¿Estás seguro de que quieres cancelar? Los cambios no guardados se perderán.')) {
        this.$router.push('/eventos')
      }
    }
  },
  mounted() {
    this.cargarEvento()
  }
}
</script>

<style scoped>
.evento-editar {
  max-width: 1000px;
  margin: 20px auto;
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #e0e0e0;
}

.header h1 {
  color: #2c3e50;
  margin: 0;
}

.estado-cargando {
  text-align: center;
  padding: 40px;
}

.estado-error, .no-data {
  text-align: center;
  padding: 30px;
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 8px;
  color: #721c24;
}

.loading-spinner {
  border: 3px solid #f3f3f3;
  border-top: 3px solid #3498db;
  border-radius: 50%;
  width: 30px;
  height: 30px;
  animation: spin 1s linear infinite;
  margin: 0 auto 15px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.formulario-evento {
  background: white;
  padding: 30px;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 30px;
  margin-bottom: 30px;
}

.form-section {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #3498db;
}

.form-section h3 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #2c3e50;
  border-bottom: 1px solid #ddd;
  padding-bottom: 10px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: bold;
  color: #555;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 2px rgba(52, 152, 219, 0.2);
}

.form-group textarea {
  resize: vertical;
  min-height: 100px;
}

.checkbox-group {
  display: flex;
  align-items: center;
}

.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-weight: normal;
}

.checkbox-label input {
  width: auto;
  margin-right: 10px;
}

.acciones-formulario {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  padding-top: 20px;
  border-top: 1px solid #e0e0e0;
}

.btn-volver {
  padding: 10px 20px;
  background-color: #95a5a6;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.btn-volver:hover {
  background-color: #7f8c8d;
}

.btn-cancelar {
  padding: 12px 25px;
  background-color: #95a5a6;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
}

.btn-cancelar:hover:not(:disabled) {
  background-color: #7f8c8d;
}

.btn-guardar {
  padding: 12px 25px;
  background-color: #27ae60;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
}

.btn-guardar:hover:not(:disabled) {
  background-color: #219a52;
}

.btn-cancelar:disabled,
.btn-guardar:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Responsive */
@media (max-width: 768px) {
  .evento-editar {
    margin: 10px;
    padding: 15px;
  }

  .header {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .formulario-evento {
    padding: 20px;
  }

  .acciones-formulario {
    flex-direction: column;
  }

  .btn-cancelar,
  .btn-guardar {
    width: 100%;
  }
}
</style>