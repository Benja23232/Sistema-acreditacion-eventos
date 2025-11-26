<template>
  <div class="eventos-vista">
    <h2>Gestión de Eventos 🎭</h2>

    <div class="header-actions">
      <!-- Estadísticas a la izquierda -->
       <div class="right-actions">
        <router-link to="/eventos/crear" class="btn-crear">
          + Nuevo Evento
        </router-link>
      </div>

      <div class="stats">
        <span class="stat-item">📊 Total: {{ eventos.length }} eventos</span>
        <span class="stat-item">👥 {{ totalInvitados }} invitados en total</span>
        <span class="stat-item">✅ {{ totalConfirmados }} confirmados</span>
      </div>
      
      <!-- Botón a la derecha -->
     
    </div>

    <div v-if="cargando" class="loading">
      <div class="spinner"></div>
      Cargando eventos...
    </div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ {{ error }}
    </div>

    <div v-else-if="eventos.length" class="eventos-container">
      <div class="search-bar">
        <input 
          v-model="busqueda" 
          type="text" 
          placeholder="🔍 Buscar evento por nombre..." 
          class="search-input"
        >
        <select v-model="filtroSede" class="filter-select">
          <option value="">Todas las sedes</option>
          <option v-for="sede in sedesUnicas" :key="sede" :value="sede">{{ sede }}</option>
        </select>
      </div>

      <div class="eventos-grid">
        <div 
          v-for="evento in eventosFiltrados" 
          :key="evento.id" 
          class="evento-card"
          :class="{ 'proximo': esEventoProximo(evento.fecha) }"
        >
          <div class="card-header">
            <div class="evento-info">
              <h3 class="evento-nombre">{{ evento.nombre }}</h3>
              <div class="evento-fecha">
                <span class="fecha">📅 {{ formatoFecha(evento.fecha) }}</span>
                <span class="hora">🕒 {{ evento.hora }}</span>
              </div>
            </div>
            <div class="evento-stats">
              <span class="stat-badge invitados">👥 {{ evento.total_invitados || 0 }}</span>
              <span class="stat-badge confirmados">✅ {{ evento.confirmados || 0 }}</span>
              <span class="stat-badge asistieron">🎉 {{ evento.asistieron || 0 }}</span>
            </div>
          </div>
          
          <div class="card-body">
            <div class="info-section">
              <h4>🏛️ Sede</h4>
              <p class="sede-info">
                <strong>{{ evento.sede.nombre }}</strong><br>
                {{ evento.sede.ciudad }}, {{ evento.sede.provincia }}
              </p>
            </div>
            
            <!-- ESTADÍSTICAS DE ASISTENCIA - CORREGIDAS -->
            <div class="info-section" v-if="evento.confirmados > 0">
              <h4>📈 Asistencia</h4>
              <div class="progress-container">
                <div class="progress-bar">
                  <div 
                    class="progress-fill asistencia"
                    :style="{ width: porcentajeAsistencia(evento) + '%' }"
                  ></div>
                </div>
                <span class="progress-text">
                  {{ porcentajeAsistencia(evento) }}% de asistencia 
                  <br><small>({{ evento.asistieron }} de {{ evento.confirmados }} confirmados)</small>
                </span>
              </div>
            </div>

            <!-- ESTADÍSTICAS DE CONFIRMACIÓN (opcional) -->
            <div class="info-section" v-if="evento.total_invitados > 0">
              <h4>📨 Confirmaciones</h4>
              <div class="progress-container">
                <div class="progress-bar">
                  <div 
                    class="progress-fill confirmados"
                    :style="{ width: porcentajeConfirmados(evento) + '%' }"
                  ></div>
                </div>
                <span class="progress-text">
                  {{ porcentajeConfirmados(evento) }}% de confirmación 
                  <br><small>({{ evento.confirmados }} de {{ evento.total_invitados }} invitados)</small>
                </span>
              </div>
            </div>
          </div>

          <div class="card-actions">
            <router-link 
              :to="'/eventos/' + evento.id" 
              class="btn-action btn-detalle"
              title="Ver detalles"
            >
              👁️ Detalles
            </router-link>
            <router-link 
              :to="'/eventos/editar/' + evento.id" 
              class="btn-action btn-editar"
              title="Editar evento"
            >
              ✏️ Editar
            </router-link>
            <button 
              @click="eliminarEvento(evento.id, evento.nombre)" 
              class="btn-action btn-eliminar"
              title="Eliminar evento"
            >
              🗑️ Eliminar
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="empty-state">
      <div class="empty-icon">🎭</div>
      <h3>No hay eventos programados</h3>
      <p>Comienza creando el primer evento para tu sistema.</p>
      <router-link to="/eventos/crear" class="btn-crear-empty">
        + Crear Primer Evento
      </router-link>
    </div>

    <router-link to="/" class="btn-volver">← Volver al Inicio</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'EventosLista',
  data() {
    return {
      eventos: [],
      cargando: true,
      error: null,
      busqueda: '',
      filtroSede: ''
    }
  },
  computed: {
    eventosFiltrados() {
      let filtrados = this.eventos;
      
      if (this.busqueda) {
        filtrados = filtrados.filter(evento =>
          evento.nombre.toLowerCase().includes(this.busqueda.toLowerCase())
        );
      }
      
      if (this.filtroSede) {
        filtrados = filtrados.filter(evento =>
          evento.sede.nombre === this.filtroSede
        );
      }
      
      return filtrados;
    },
    
    sedesUnicas() {
      const sedes = this.eventos.map(evento => evento.sede.nombre);
      return [...new Set(sedes)];
    },
    
    totalInvitados() {
      return this.eventos.reduce((total, evento) => total + (evento.total_invitados || 0), 0);
    },

    totalConfirmados() {
      return this.eventos.reduce((total, evento) => total + (evento.confirmados || 0), 0);
    }
  },
  async mounted() {
    await this.cargarEventosConEstadisticas();
  },
  methods: {
    async cargarEventosConEstadisticas() {
      try {
        this.cargando = true;
        
        console.log('🔄 Cargando eventos e invitaciones...');
        
        // 1. Cargar eventos
        const eventosResponse = await axios.get('/api/eventos/');
        const eventos = eventosResponse.data;
        console.log('✅ Eventos cargados:', eventos.length);
        
        // 2. Cargar todas las invitaciones
        let todasInvitaciones = [];
        try {
          const invitacionesResponse = await axios.get('/api/invitaciones');
          todasInvitaciones = invitacionesResponse.data;
          console.log('✅ Invitaciones cargadas:', todasInvitaciones.length);
        } catch (invitacionesError) {
          console.warn('⚠️ No se pudieron cargar las invitaciones:', invitacionesError.message);
        }
        
        // 3. Procesar cada evento con sus estadísticas
        this.eventos = eventos.map(evento => {
          // Filtrar invitaciones de este evento
          const invitacionesEvento = todasInvitaciones.filter(inv => {
            return (
              (inv.evento_id === evento.id) ||
              (inv.evento && inv.evento.id === evento.id) ||
              (inv.evento_id && inv.evento_id === evento.id)
            );
          });
          
          // Calcular estadísticas
          const total_invitados = invitacionesEvento.length;
          const confirmados = invitacionesEvento.filter(inv => inv.confirmo).length;
          const asistieron = invitacionesEvento.filter(inv => inv.asistio).length;
          
          return {
            ...evento,
            total_invitados,
            confirmados,
            asistieron
          };
        });
        
      } catch (err) {
        console.error('Error al cargar eventos:', err);
        this.error = 'No se pudieron cargar los eventos. Verifica que el servidor esté funcionando.';
      } finally {
        this.cargando = false;
      }
    },

    formatoFecha(fechaString) {
      const fecha = new Date(fechaString);
      return fecha.toLocaleDateString('es-ES', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      });
    },

    // NUEVO: Porcentaje de asistencia (sobre confirmados)
    porcentajeAsistencia(evento) {
      if (!evento.confirmados || evento.confirmados === 0) return 0;
      return Math.round((evento.asistieron / evento.confirmados) * 100);
    },

    // OPCIONAL: Porcentaje de confirmación (sobre total)
    porcentajeConfirmados(evento) {
      if (!evento.total_invitados || evento.total_invitados === 0) return 0;
      return Math.round((evento.confirmados / evento.total_invitados) * 100);
    },

    esEventoProximo(fechaString) {
      const fechaEvento = new Date(fechaString);
      const hoy = new Date();
      const diferencia = fechaEvento - hoy;
      const diasDiferencia = diferencia / (1000 * 60 * 60 * 24);
      return diasDiferencia >= 0 && diasDiferencia <= 7;
    },

    async eliminarEvento(eventoId, eventoNombre) {
      if (!confirm(`¿Estás seguro de que quieres eliminar el evento "${eventoNombre}"? Esta acción no se puede deshacer.`)) {
        return;
      }

      try {
        await axios.delete(`/api/eventos/${eventoId}`);
        await this.cargarEventosConEstadisticas();
        
        this.$notify({
          title: '✅ Éxito',
          message: 'Evento eliminado correctamente',
          type: 'success'
        });
      } catch (err) {
        console.error('Error al eliminar evento:', err);
        const mensajeError = err.response?.data?.error || 'Error al eliminar el evento';
        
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
/* Tus estilos existentes se mantienen igual */

/* Agregar nuevo color para la barra de asistencia */
.progress-fill.asistencia {
  background-color: #9b59b6; /* Color morado para asistencia */
}

.progress-fill.confirmados {
  background-color: #27ae60; /* Color verde para confirmaciones */
}

/* Estilo para el nuevo badge de asistieron */
.stat-badge.asistieron {
  background-color: #e8d4f5;
  color: #8e44ad;
}

.progress-text small {
  font-size: 0.7em;
  color: #7f8c8d;
}

.eventos-vista {
  max-width: 1200px;
  margin: 30px auto;
  padding: 20px;
}
h2{
  text-align:center;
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
  align-items: center;
}

.stats {
  display: flex;
  gap: 20px;
}

.btn-crear {
  display: inline-block;
  margin-top:15px;
  padding: 10px 20px;
  background-color: #9b59b6;
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.btn-crear:hover {
  background-color: #8e44ad;
}

.stat-item {
  padding: 8px 15px;
  background: #f8f9fa;
  border-radius: 6px;
  font-size: 0.9em;
  color: #495057;
}

.btn-crear:hover {
  background-color: #8e44ad;
}

/* Search and Filters */
.search-bar {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.search-input, .filter-select {
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1em;
}

.search-input {
  flex: 1;
  min-width: 250px;
}

.filter-select {
  min-width: 200px;
}

/* Eventos Grid */
.eventos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

.evento-card {
  background: white;
  border: 1px solid #e0e0e0;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.evento-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.evento-card.proximo {
  border-left: 4px solid #e74c3c;
  background: linear-gradient(135deg, #fff, #fdf2f2);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.evento-nombre {
  color: #2c3e50;
  margin: 0 0 10px 0;
  font-size: 1.3em;
  font-weight: 600;
}

.evento-fecha {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.fecha, .hora {
  font-size: 0.9em;
  color: #7f8c8d;
}

.evento-stats {
  display: flex;
  gap: 8px;
}

.stat-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 0.8em;
  font-weight: 500;
}

.stat-badge.invitados {
  background-color: #e8f4fd;
  color: #2980b9;
}

.stat-badge.confirmados {
  background-color: #e8f5e8;
  color: #27ae60;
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

.sede-info {
  font-size: 0.9em;
  line-height: 1.4;
}

/* Progress Bar */
.progress-container {
  margin-top: 8px;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background-color: #ecf0f1;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 5px;
}

.progress-fill {
  height: 100%;
  transition: width 0.3s ease;
}

.progress-fill.confirmados {
  background-color: #27ae60;
}

.progress-text {
  font-size: 0.8em;
  color: #7f8c8d;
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

.btn-detalle {
  background-color: #3498db;
  color: white;
}

.btn-editar {
  background-color: #f39c12;
  color: white;
}

.btn-eliminar {
  background-color: #e74c3c;
  color: white;
}

.btn-action:hover {
  opacity: 0.9;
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
  background-color: #9b59b6;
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
  border-top: 3px solid #9b59b6;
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
    gap: 15px;
  }
  
  .stats {
    justify-content: space-around;
  }
  
  .search-bar {
    flex-direction: column;
  }
  
  .eventos-grid {
    grid-template-columns: 1fr;
  }
  
  .card-actions {
    justify-content: center;
  }
  
  .card-header {
    flex-direction: column;
    gap: 10px;
  }
}
</style>