<template>
  <div class="crear-invitacion-vista">
    <h2>Crear Nueva Invitación</h2>

    <div v-if="errorApi" class="error-message">
      ⚠️ Error al cargar datos: {{ errorApi }}
    </div>
    
    <div v-if="cargando" class="loading-message">
      Cargando eventos e invitados... ⏳
    </div>

    <form @submit.prevent="crearInvitacion" class="invitacion-form" v-else>
      <!-- 1. Dropdown de Eventos (SOLO SI NO HAY EVENTO EN URL) -->
      <div class="form-group" v-if="!eventoDesdeUrl">
        <label class="form-label">
          Evento:
          <select v-model="form.evento_id" required class="form-select">
            <option :value="null" disabled>Seleccionar evento</option>
            <option v-for="e in eventos" :key="e.id" :value="e.id">
              {{ e.nombre }} ({{ formatoFecha(e.fecha) }} - {{ e.hora }})
            </option>
          </select>
        </label>
      </div>

      <!-- Mostrar evento automático si viene de URL -->
      <div v-if="eventoDesdeUrl" class="evento-automatico">
        <div class="info-box">
          <h4>🎯 Evento Seleccionado Automáticamente</h4>
          <p><strong>{{ eventoDesdeUrl.nombre }}</strong></p>
          <p>📅 {{ formatoFecha(eventoDesdeUrl.fecha) }} - 🕒 {{ eventoDesdeUrl.hora }}</p>
          <p v-if="eventoDesdeUrl.lugar">📍 {{ eventoDesdeUrl.lugar }}</p>
        </div>
      </div>

      <!-- 2. Dropdown de Invitados -->
      <div class="form-group">
        <label class="form-label">
          Invitado:
          <select v-model="form.invitado_id" required class="form-select">
            <option :value="null" disabled>Seleccionar invitado</option>
            <option v-for="i in invitados" :key="i.id" :value="i.id">
              {{ i.nombre }} {{ i.apellido }} - DNI: {{ i.dni }}
            </option>
          </select>
        </label>
      </div>

      <!-- 3. Campo Ubicación -->
      <div class="form-group">
        <label class="form-label">
          Ubicación:
          <input 
            v-model="form.ubicacion" 
            type="text" 
            placeholder="Ej: Mesa 5, Fila A, Asiento 12" 
            class="form-input"
          />
        </label>
      </div>

      <!-- 4. Checkboxes -->
      <div class="checkbox-group">
        <label class="checkbox-label">
          <input v-model="form.confirmo" type="checkbox" class="checkbox" />
          ✅ Confirmado
        </label>
        
        <label class="checkbox-label">
          <input v-model="form.asistio" type="checkbox" class="checkbox" />
          🎉 Asistió
        </label>
      </div>

      <!-- Información de ayuda -->
      <div class="info-ayuda">
        <p>💡 <strong>Consejo:</strong> Solo marca "Asistió" si el invitado ya estuvo presente en el evento.</p>
      </div>

      <!-- 5. Botón de envío -->
      <div class="form-actions">
        <button type="submit" :disabled="cargandoSubmit" class="btn-submit">
          <span v-if="cargandoSubmit">⏳ Creando...</span>
          <span v-else>📨 Crear Invitación</span>
        </button>
        
        <router-link to="/invitaciones" class="btn-cancelar">
          ↩️ Volver a la lista
        </router-link>
        
        <!-- Botón para volver al evento si venimos desde ahí -->
        <router-link v-if="eventoDesdeUrl" :to="`/eventos/${eventoDesdeUrl.id}`" class="btn-cancelar">
          ← Volver al Evento
        </router-link>
      </div>
    </form>

    <!-- Mensajes de resultado -->
    <div v-if="mensajeSubmit" :class="{'success-message': !errorSubmit, 'error-message': errorSubmit}">
      {{ mensajeSubmit }}
    </div>

    <!-- Vista previa de selección -->
    <div v-if="(eventoSeleccionado || eventoDesdeUrl) || invitadoSeleccionado" class="vista-previa">
      <h4>👀 Vista previa:</h4>
      <div class="previa-content">
        <div v-if="eventoSeleccionado || eventoDesdeUrl" class="previa-item">
          <strong>Evento:</strong> {{ (eventoSeleccionado || eventoDesdeUrl).nombre }}
        </div>
        <div v-if="invitadoSeleccionado" class="previa-item">
          <strong>Invitado:</strong> {{ invitadoSeleccionado.nombre }} {{ invitadoSeleccionado.apellido }}
        </div>
        <div v-if="form.ubicacion" class="previa-item">
          <strong>Ubicación:</strong> {{ form.ubicacion }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
// 🟢 URLs RELATIVAS para el proxy - CORREGIDAS
const API_URL_EVENTOS = '/api/eventos';
const API_URL_INVITADOS = '/api/invitados';
const API_URL_INVITACIONES = '/api/invitaciones';

export default {
  name: 'CrearInvitacion',
  data() {
    return {
      form: {
        evento_id: null,
        invitado_id: null,
        ubicacion: '',
        confirmo: false,
        asistio: false,
      },
      cargando: true,
      cargandoSubmit: false,
      errorApi: null,
      mensajeSubmit: '',
      errorSubmit: false,
      eventos: [],
      invitados: [],
      eventoDesdeUrl: null
    }
  },
  computed: {
    eventoSeleccionado() {
      return this.eventos.find(e => e.id === this.form.evento_id);
    },
    invitadoSeleccionado() {
      return this.invitados.find(i => i.id === this.form.invitado_id);
    }
  },
  async mounted() {
    await this.cargarDatosIniciales();
    this.procesarParametrosUrl();
  },
  methods: {
    procesarParametrosUrl() {
      // Obtener parámetros de la URL
      const urlParams = new URLSearchParams(window.location.search);
      const eventoId = urlParams.get('evento');
      
      if (eventoId) {
        console.log('🎯 Evento detectado en URL:', eventoId);
        // Buscar el evento en la lista cargada
        const evento = this.eventos.find(e => e.id == eventoId);
        if (evento) {
          this.eventoDesdeUrl = evento;
          this.form.evento_id = evento.id;
          console.log('✅ Evento automáticamente seleccionado:', evento.nombre);
        }
      }
    },

    async cargarDatosIniciales() {
      try {
        this.cargando = true;
        this.errorApi = null;

        const [resEventos, resInvitados] = await Promise.all([
          fetch(API_URL_EVENTOS),
          fetch(API_URL_INVITADOS)
        ]);

        if (!resEventos.ok) throw new Error(`Error eventos: ${resEventos.status}`);
        if (!resInvitados.ok) throw new Error(`Error invitados: ${resInvitados.status}`);

        this.eventos = await resEventos.json();
        this.invitados = await resInvitados.json();
        
        console.log('✅ Eventos cargados:', this.eventos.length);
        console.log('✅ Invitados cargados:', this.invitados.length);
        
      } catch (err) {
        console.error('❌ Error cargando datos:', err);
        this.errorApi = err.message;
      } finally {
        this.cargando = false;
      }
    },

    async crearInvitacion() {
      // Validación básica
      if (!this.form.evento_id || !this.form.invitado_id) {
        this.mostrarMensaje('❌ Debes seleccionar un evento y un invitado', true);
        return;
      }

      this.cargandoSubmit = true;
      this.mensajeSubmit = '⏳ Creando invitación...';
      this.errorSubmit = false;

      // 🟢 PAYLOAD CORREGIDO
      const payload = {
        evento: this.form.evento_id,
        invitado: this.form.invitado_id,
        ubicacion: this.form.ubicacion,
        confirmo: this.form.confirmo,
        asistio: this.form.asistio
      };

      console.log('📤 Payload enviado:', payload);
      console.log('🌐 URL:', API_URL_INVITACIONES);

      try {
        const response = await fetch(API_URL_INVITACIONES, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(payload)
        });

        console.log('📥 Respuesta HTTP:', response.status, response.statusText);

        const data = await response.json();
        console.log('📦 Datos respuesta:', data);

        if (!response.ok) {
          throw new Error(data.error || `Error ${response.status}: ${response.statusText}`);
        }

        // ✅ Éxito
        this.mostrarMensaje(`🎉 ¡Invitación creada exitosamente!`, false);
        this.limpiarFormulario();
        
        // Redirigir después de 2 segundos (al evento si venimos de ahí)
        setTimeout(() => {
          if (this.eventoDesdeUrl) {
            this.$router.push(`/eventos/${this.eventoDesdeUrl.id}`);
          } else {
            this.$router.push('/invitaciones');
          }
        }, 2000);

      } catch (error) {
        console.error('❌ Error al crear invitación:', error);
        this.mostrarMensaje(`❌ Error: ${error.message}`, true);
      } finally {
        this.cargandoSubmit = false;
      }
    },

    mostrarMensaje(mensaje, esError) {
      this.mensajeSubmit = mensaje;
      this.errorSubmit = esError;
      
      if (!esError) {
        setTimeout(() => {
          this.mensajeSubmit = '';
        }, 5000);
      }
    },

    limpiarFormulario() {
      // Mantener el evento si viene de URL, limpiar lo demás
      this.form = {
        evento_id: this.eventoDesdeUrl ? this.eventoDesdeUrl.id : null,
        invitado_id: null,
        ubicacion: '',
        confirmo: false,
        asistio: false,
      };
    },

    formatoFecha(fechaString) {
      if (!fechaString) return 'Fecha no definida';
      try {
        return new Date(fechaString).toLocaleDateString('es-ES');
      } catch (e) {
        return fechaString;
      }
    }
  }
}
</script>

<style scoped>
.crear-invitacion-vista {
  max-width: 800px;
  margin: 30px auto;
  padding: 30px;
  border: 1px solid #625e5eff;
  border-radius: 12px;
  background: #fcfaf9ff;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.crear-invitacion-vista h2 {
  color: #2c3e50;
  text-align: center;
  margin-bottom: 30px;
  font-size: 2em;
  border-bottom: 2px solid #3498db;
  padding-bottom: 15px;
}

.invitacion-form {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-label {
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 8px;
  font-size: 1.1em;
}

.form-select,
.form-input {
  padding: 12px 15px;
  border: 2px solid #ddd;
  border-radius: 8px;
  font-size: 1em;
  margin-top: 5px;
  background: white;
  transition: all 0.3s ease;
}

.form-select:focus,
.form-input:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
  transform: translateY(-2px);
}

/* Estilos para el evento automático */
.evento-automatico {
  margin-bottom: 20px;
}

.info-box {
  background: linear-gradient(135deg, #e8f4fd, #d1ecf1);
  border: 2px solid #3498db;
  border-radius: 10px;
  padding: 20px;
  margin: 15px 0;
}

.info-box h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 1.2em;
}

.info-box p {
  margin: 5px 0;
  color: #2c3e50;
}

.checkbox-group {
  display: flex;
  gap: 30px;
  margin: 15px 0;
  flex-wrap: wrap;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: normal;
  cursor: pointer;
  padding: 10px 15px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: background-color 0.3s;
}

.checkbox-label:hover {
  background: #e9ecef;
}

.checkbox {
  width: 20px;
  height: 20px;
  cursor: pointer;
}

.info-ayuda {
  background: #e8f4fd;
  padding: 15px;
  border-radius: 8px;
  border-left: 4px solid #3498db;
  margin: 10px 0;
}

.info-ayuda p {
  margin: 0;
  color: #2c3e50;
  font-size: 0.95em;
}

.form-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  align-items: center;
  margin-top: 20px;
  flex-wrap: wrap;
}

.btn-submit {
  padding: 15px 30px;
  background: linear-gradient(135deg, #3498db, #2980b9);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
  font-size: 1.1em;
  transition: all 0.3s ease;
  min-width: 200px;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(52, 152, 219, 0.3);
  background: linear-gradient(135deg, #2980b9, #3498db);
}

.btn-submit:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
  transform: none;
}

.btn-cancelar {
  padding: 15px 25px;
  background: #95a5a6;
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: bold;
  transition: all 0.3s ease;
}

.btn-cancelar:hover {
  background: #7f8c8d;
  transform: translateY(-2px);
}

.loading-message,
.error-message,
.success-message {
  text-align: center;
  padding: 20px;
  margin: 20px 0;
  border-radius: 8px;
  font-weight: bold;
}

.loading-message {
  color: #555;
  background-color: #f8f9fa;
  border: 2px solid #e9ecef;
}

.error-message {
  color: #dc3545;
  background-color: #f8d7da;
  border: 2px solid #f5c6cb;
}

.success-message {
  color: #155724;
  background-color: #d4edda;
  border: 2px solid #c3e6cb;
}

.vista-previa {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  margin-top: 30px;
  border-left: 4px solid #27ae60;
}

.vista-previa h4 {
  margin: 0 0 15px 0;
  color: #2c3e50;
}

.previa-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.previa-item {
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
  border: 1px solid #e9ecef;
}

/* Estilos responsive */
@media (max-width: 768px) {
  .crear-invitacion-vista {
    margin: 15px;
    padding: 20px;
  }
  
  .checkbox-group {
    flex-direction: column;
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
  
  .form-select,
  .form-input {
    padding: 10px 12px;
  }
}

@media (max-width: 480px) {
  .crear-invitacion-vista h2 {
    font-size: 1.6em;
  }
  
  .form-label {
    font-size: 1em;
  }
  
  .info-box {
    padding: 15px;
  }
  
  .info-box h4 {
    font-size: 1.1em;
  }
}
</style>