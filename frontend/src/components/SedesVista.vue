<template>
  <div class="sedes-vista">
    <h2>Gestión de Sedes 🏛️</h2>

    <div class="header-actions">  

      <div class="left-actions">
        <router-link to="/sedes/crear" class="btn-crear">
          + Nueva Sede
        </router-link>
      </div>
      
      <div class="stats">
        <span class="stat-item" style="display:none;">📊 Total: {{ sedes.length }} sedes</span>
        <span class="stat-item" style="display:none;">💺 Capacidad total: {{ capacidadTotal }} personas</span>
      </div>
    </div>

    <div v-if="cargando" class="loading">
      <div class="spinner"></div>
      Cargando sedes...
    </div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ {{ error }}
    </div>

    <div v-else-if="sedes.length" class="sedes-container">
      <div class="search-bar">
        <input 
          v-model="busqueda" 
          type="text" 
          placeholder="🔍 Buscar sede por nombre..." 
          class="search-input"
        >
      </div>

      <div class="sedes-grid">
        <div 
          v-for="sede in sedesFiltradas" 
          :key="sede.id" 
          class="sede-card"
          :class="{ 'sin-direccion': !sede.direccion }"
        >
          <div class="card-header">
            <div class="sede-info">
              <h3 class="sede-nombre">{{ sede.nombre }}</h3>
              <div class="capacidad-info">
                <span class="capacidad-badge asientos">💺 {{ sede.asientos }} asientos</span>
                <span class="capacidad-badge capacidad">👥 {{ sede.capacidad }} personas</span>
              </div>
            </div>
            <div class="sede-status" v-if="!sede.direccion">
              <span class="status-warning">⚠️ Sin dirección</span>
            </div>
          </div>
          
          <div class="card-body">
            <!-- Información de Contacto -->
            <div class="info-section">
              <h4>📞 Contacto</h4>
              <div class="contact-info">
                <p v-if="sede.telefono" class="contact-item">
                  <strong>Teléfono:</strong> {{ sede.telefono }}
                </p>
                <p v-if="sede.correo" class="contact-item">
                  <strong>Email:</strong> {{ sede.correo }}
                </p>
                <p v-if="!sede.telefono && !sede.correo" class="no-info">
                  No hay información de contacto
                </p>
              </div>
            </div>
            
            <!-- Dirección -->
            <div class="info-section" v-if="sede.direccion">
              <h4>📍 Dirección</h4>
              <div class="direccion-info">
                <p class="direccion-linea">
                  {{ sede.direccion.calle }} {{ sede.direccion.altura }}
                </p>
                <p class="direccion-linea">
                  {{ sede.direccion.ciudad }}, {{ sede.direccion.provincia }}
                </p>
                <p v-if="sede.direccion.observaciones" class="observaciones">
                  📝 {{ sede.direccion.observaciones }}
                </p>
              </div>
            </div>

            <div class="info-section" v-else>
              <h4>📍 Dirección</h4>
              <p class="no-direccion">No se ha asignado dirección</p>
            </div>
          </div>

          <div class="card-actions">
            <router-link 
              :to="'/sedes/editar/' + sede.id" 
              class="btn-action btn-editar"
              title="Editar sede"
            >
              ✏️ Editar
            </router-link>
            <button 
              @click="verDisponibilidad(sede)" 
              class="btn-action btn-disponibilidad"
              title="Ver disponibilidad"
            >
              📅 Disponibilidad
            </button>
            <button 
              @click="eliminarSede(sede.id, sede.nombre)" 
              class="btn-action btn-eliminar"
              title="Eliminar sede"
            >
              🗑️ Eliminar
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="empty-state">
      <div class="empty-icon">🏛️</div>
      <h3>No hay sedes registradas</h3>
      <p>Comienza agregando la primera sede a tu sistema.</p>
      <router-link to="/sedes/crear" class="btn-crear-empty">
        + Crear Primera Sede
      </router-link>
    </div>

    <!-- Modal de Disponibilidad -->
    <div v-if="mostrarModalDisponibilidad" class="modal-overlay">
      <div class="modal">
        <div class="modal-header">
          <h3>Disponibilidad de {{ sedeSeleccionada?.nombre }}</h3>
          <button @click="cerrarModal" class="btn-cerrar">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>Fecha:</label>
            <input type="date" v-model="fechaConsulta" class="form-input">
          </div>
          <div class="form-group">
            <label>Hora:</label>
            <input type="time" v-model="horaConsulta" class="form-input">
          </div>
          <button 
            @click="verificarDisponibilidad" 
            :disabled="!fechaConsulta || !horaConsulta"
            class="btn-verificar"
          >
            🔍 Verificar Disponibilidad
          </button>
          
          <div v-if="resultadoDisponibilidad" class="resultado-disponibilidad">
            <p :class="{
              'disponible': resultadoDisponibilidad.disponible,
              'ocupado': !resultadoDisponibilidad.disponible
            }">
              {{ resultadoDisponibilidad.mensaje }}
            </p>
          </div>
        </div>
      </div>
    </div>

    <router-link to="/" class="btn-volver">← Volver al Inicio</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'SedesLista',
  data() {
    return {
      sedes: [],
      cargando: true,
      error: null,
      busqueda: '',
      mostrarModalDisponibilidad: false,
      sedeSeleccionada: null,
      fechaConsulta: '',
      horaConsulta: '',
      resultadoDisponibilidad: null
    }
  },
  computed: {
    sedesFiltradas() {
      if (!this.busqueda) return this.sedes;
      return this.sedes.filter(sede => 
        sede.nombre.toLowerCase().includes(this.busqueda.toLowerCase())
      );
    },
    capacidadTotal() {
      return this.sedes.reduce((total, sede) => total + sede.capacidad, 0);
    }
  },
  async mounted() {
    await this.cargarSedes();
  },
  methods: {
    async cargarSedes() {
      try {
        this.cargando = true;
        const response = await axios.get('http://localhost:5000/api/sedes/');
        this.sedes = response.data;
      } catch (err) {
        console.error('Error al cargar sedes:', err);
        this.error = 'No se pudieron cargar las sedes. Verifica que el servidor esté funcionando.';
      } finally {
        this.cargando = false;
      }
    },

    verDisponibilidad(sede) {
      this.sedeSeleccionada = sede;
      this.mostrarModalDisponibilidad = true;
      this.resultadoDisponibilidad = null;
      // Establecer fecha de hoy por defecto
      this.fechaConsulta = new Date().toISOString().split('T')[0];
      this.horaConsulta = '10:00';
    },

    cerrarModal() {
      this.mostrarModalDisponibilidad = false;
      this.sedeSeleccionada = null;
      this.resultadoDisponibilidad = null;
    },

    async verificarDisponibilidad() {
      try {
        const response = await axios.post(
          `http://localhost:5000/api/sedes/${this.sedeSeleccionada.id}/disponibilidad`,
          {
            fecha: this.fechaConsulta,
            hora: this.horaConsulta
          }
        );
        this.resultadoDisponibilidad = response.data;
      } catch (err) {
        console.error('Error al verificar disponibilidad:', err);
        alert('Error al verificar la disponibilidad');
      }
    },

    async eliminarSede(sedeId, sedeNombre) {
      if (!confirm(`¿Estás seguro de que quieres eliminar la sede "${sedeNombre}"? Esta acción no se puede deshacer.`)) {
        return;
      }

      try {
        await axios.delete(`http://localhost:5000/api/sedes/${sedeId}`);
        await this.cargarSedes(); // Recargar lista
        this.$notify({
          title: '✅ Éxito',
          message: 'Sede eliminada correctamente',
          type: 'success'
        });
      } catch (err) {
        console.error('Error al eliminar sede:', err);
        const mensajeError = err.response?.data?.error || 'Error al eliminar la sede';
        
        this.$notify({
          title: '❌ Error',
          message: mensajeError,
          type: 'error'
        });
      }
    }
  }
}
</script>

<style scoped>
.sedes-vista {
  max-width: 1200px;
  margin: 30px auto;
  padding: 20px;
}

h2{
  text-align:center;
  padding:10px;
}
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
}

.left-actions {
  display: flex;
  gap: 15px;
  align-items:right;
}

.btn-crear {
  display: inline-block;
  padding: 12px 20px;
  background-color: #3498db;
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.btn-crear:hover {
  background-color: #2980b9;
}

.stats {
  display: flex;
  gap: 20px;
}

.stat-item {
  padding: 8px 15px;
  background: #f8f9fa;
  border-radius: 6px;
  font-size: 0.9em;
  color: #495057;
}

/* Search */
.search-bar {
  margin-bottom: 20px;
}

.search-input {
  width: 100%;
  max-width: 400px;
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1em;
}

/* Sedes Grid */
.sedes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 20px;
}

.sede-card {
  background: white;
  border: 1px solid #e0e0e0;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.sede-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.sede-card.sin-direccion {
  border-left: 4px solid #ffc107;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.sede-nombre {
  color: #2c3e50;
  margin: 0 0 10px 0;
  font-size: 1.3em;
  font-weight: 600;
}

.capacidad-info {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.capacidad-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 0.8em;
  font-weight: 500;
}

.capacidad-badge.asientos {
  background-color: #e8f4fd;
  color: #2980b9;
}

.capacidad-badge.capacidad {
  background-color: #e8f5e8;
  color: #27ae60;
}

.status-warning {
  padding: 4px 8px;
  background-color: #fff3cd;
  color: #856404;
  border-radius: 12px;
  font-size: 0.8em;
  font-weight: 500;
}

/* Card Body */
.card-body {
  margin-bottom: 20px;
}

.info-section {
  margin-bottom: 15px;
}

.info-section h4 {
  color: #34495e;
  margin-bottom: 8px;
  font-size: 0.95em;
  font-weight: 600;
}

.contact-item, .direccion-linea {
  margin: 4px 0;
  font-size: 0.9em;
}

.no-info, .no-direccion {
  color: #6c757d;
  font-style: italic;
  font-size: 0.9em;
}

.observaciones {
  font-style: italic;
  color: #6c757d;
  font-size: 0.85em;
  margin-top: 5px;
}

/* Card Actions */
.card-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  flex-wrap: wrap;
}

.btn-action {
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  font-size: 0.85em;
  cursor: pointer;
  text-decoration: none;
  transition: background-color 0.2s;
}

.btn-editar {
  background-color: #f39c12;
  color: white;
}

.btn-disponibilidad {
  background-color: #3498db;
  color: white;
}

.btn-eliminar {
  background-color: #e74c3c;
  color: white;
}

.btn-action:hover {
  opacity: 0.9;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 12px;
  padding: 0;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
  color: #2c3e50;
}

.btn-cerrar {
  background: none;
  border: none;
  font-size: 1.5em;
  cursor: pointer;
  color: #6c757d;
}

.modal-body {
  padding: 20px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 500;
}

.form-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 1em;
}

.btn-verificar {
  width: 100%;
  padding: 10px;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1em;
  cursor: pointer;
  margin-bottom: 15px;
}

.btn-verificar:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.resultado-disponibilidad {
  text-align: center;
  padding: 10px;
  border-radius: 6px;
}

.disponible {
  color: #27ae60;
  font-weight: 600;
}

.ocupado {
  color: #e74c3c;
  font-weight: 600;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
}

.empty-icon {
  font-size: 4em;
  margin-bottom: 20px;
}

.empty-state h3 {
  color: #495057;
  margin-bottom: 10px;
}

.btn-crear-empty {
  display: inline-block;
  padding: 12px 24px;
  background-color: #3498db;
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: bold;
  margin-top: 15px;
}

/* Loading */
.loading {
  text-align: center;
  padding: 40px;
  color: #6c757d;
}

.spinner {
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

.btn-volver {
  display: inline-block;
  margin-top: 30px;
  padding: 10px 20px;
  background-color: #95a5a6;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-weight: bold;
}

/* Responsive */
@media (max-width: 768px) {
  .header-actions {
    flex-direction: column;
    align-items: stretch;
  }
  
  .stats {
    justify-content: space-around;
  }
  
  .sedes-grid {
    grid-template-columns: 1fr;
  }
  
  .card-actions {
    justify-content: center;
  }
}
</style>