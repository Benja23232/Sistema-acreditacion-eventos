<template>
  <div class="page-container">
    <!-- Header -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">Gestión de Invitaciones</h1>
        <p class="page-subtitle">Administra y gestiona todas las invitaciones del sistema</p>
      </div>
      <div class="header-actions">
        <router-link to="/invitaciones/crear" class="btn btn-primary">
          + Nueva Invitación
        </router-link>
        <router-link to="/invitados" class="btn btn-outline">
          👥 Gestionar Invitados
        </router-link>
      </div>
    </div>

    <!-- Debug Info -->
    <!--<div v-if="invitaciones.length > 0" class="debug-info">
      <p><strong>Debug:</strong> Se cargaron {{ invitaciones.length }} invitaciones</p>
      <p><strong>Primera invitación:</strong> {{ JSON.stringify(invitaciones[0]) }}</p>
    </div>-->

    <!-- Filtros -->
    <div class="filters-section">
      <div class="filters-grid">
        <div class="filter-group">
          <label class="filter-label">Filtrar por Evento</label>
          <select v-model="filtroEvento" class="filter-select">
            <option value="">Todos los eventos</option>
            <option v-for="evento in eventos" :key="evento.id" :value="evento.id">
              {{ evento.nombre }}
            </option>
          </select>
        </div>
        <div class="filter-group">
          <label class="filter-label">Filtrar por Estado</label>
          <select v-model="filtroEstado" class="filter-select">
            <option value="">Todos los estados</option>
            <option value="confirmado">Confirmados</option>
            <option value="pendiente">Pendientes</option>
            <option value="asistio">Asistieron</option>
          </select>
        </div>
        <div class="filter-group">
          <label class="filter-label">Buscar Invitado</label>
          <input 
            v-model="filtroBusqueda" 
            type="text" 
            class="filter-input" 
            placeholder="Nombre, email o DNI..."
          >
        </div>
      </div>
    </div>

    <!-- Contenido Principal -->
    <div class="content-section">
      <!-- Estados de Carga y Error -->
      <div v-if="cargando" class="loading-state">
        <div class="spinner"></div>
        <p>Cargando invitaciones...</p>
      </div>

      <div v-else-if="error" class="error-state">
        <div class="error-content">
          <h4>Error al cargar invitaciones</h4>
          <p>{{ error }}</p>
          <button @click="cargarInvitaciones" class="btn btn-warning">Reintentar</button>
        </div>
      </div>

      <!-- Tabla de Invitaciones -->
      <div v-else class="table-section">
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Invitado</th>
                <th>Evento</th>
                <th>Contacto</th>
                <th>Ubicación</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="invitacion in invitacionesFiltradas" :key="invitacion.id">
                <td>
                  <div class="cell-content">
                    <div class="cell-primary">{{ getInvitadoNombre(invitacion) }}</div>
                    <div class="cell-secondary">DNI: {{ getInvitadoDni(invitacion) }}</div>
                  </div>
                </td>
                
                <td>
                  <div class="cell-content">
                    <div class="cell-primary">{{ getEventoNombre(invitacion) }}</div>
                    <router-link 
                      v-if="getEventoId(invitacion)"
                      :to="'/eventos/' + getEventoId(invitacion)" 
                      class="link-small"
                    >
                      Ver evento
                    </router-link>
                  </div>
                </td>
                
                <td>
                  <div class="cell-content">
                    <div v-if="getInvitadoCorreo(invitacion)" class="cell-secondary">
                      {{ getInvitadoCorreo(invitacion) }}
                    </div>
                    <div v-if="getInvitadoTelefono(invitacion)" class="cell-secondary">
                      {{ getInvitadoTelefono(invitacion) }}
                    </div>
                  </div>
                </td>
                
                <td>
                  <span v-if="invitacion.ubicacion" class="cell-primary">
                    {{ invitacion.ubicacion }}
                  </span>
                  <span v-else class="text-muted">—</span>
                </td>
                
                <td>
                  <div class="status-group">
                    <span 
                      class="status-badge" 
                      :class="invitacion.confirmo ? 'status-confirmed' : 'status-pending'"
                    >
                      {{ invitacion.confirmo ? 'Confirmado' : 'Pendiente' }}
                    </span>
                    <span 
                      class="status-badge" 
                      :class="invitacion.asistio ? 'status-attended' : 'status-default'"
                    >
                      {{ invitacion.asistio ? 'Asistió' : 'No asistió' }}
                    </span>
                  </div>
                </td>
                
                <td>
                  <div class="actions-group">
                    <button 
                      v-if="!invitacion.confirmo"
                      @click="confirmarAsistencia(invitacion.id)"
                      class="btn-action btn-success"
                      title="Confirmar Asistencia"
                    >
                      Confirmar
                    </button>
                    
                    <button 
                      v-if="!invitacion.asistio && invitacion.confirmo"
                      @click="marcarAsistencia(invitacion.id)"
                      class="btn-action btn-info"
                      title="Marcar como Asistió"
                    >
                      Asistió
                    </button>

                    <button 
                      @click="editarInvitacion(invitacion.id)"
                      class="btn-action btn-outline"
                      title="Editar Invitación"
                    >
                      Editar
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Estado vacío -->
        <div v-if="invitacionesFiltradas.length === 0" class="empty-state">
          <div class="empty-content">
            <h3>No se encontraron invitaciones</h3>
            <p v-if="filtroEvento || filtroEstado || filtroBusqueda">
              Intenta ajustar los filtros de búsqueda
            </p>
            <router-link to="/invitaciones/crear" class="btn btn-primary">
              + Crear Primera Invitación
            </router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- Estadísticas -->
    <div class="stats-section">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-value">{{ totalInvitaciones }}</div>
          <div class="stat-label">Total Invitaciones</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ confirmadasCount }}</div>
          <div class="stat-label">Confirmadas</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ asistieronCount }}</div>
          <div class="stat-label">Asistieron</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ pendientesCount }}</div>
          <div class="stat-label">Pendientes</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'InvitacionesList',
  data() {
    return {
      invitaciones: [],
      eventos: [],
      cargando: true,
      error: null,
      filtroEvento: '',
      filtroEstado: '',
      filtroBusqueda: ''
    }
  },
    computed: {
		invitacionesFiltradas() {
			let filtradas = this.invitaciones

			// Filtrar por evento
			if (this.filtroEvento) {
				filtradas = filtradas.filter(inv =>
					this.getEventoId(inv) == this.filtroEvento
				)
			}

			// Filtrar por estado
			if (this.filtroEstado) {
				if (this.filtroEstado === 'confirmado') {
					filtradas = filtradas.filter(inv => inv.confirmo)
				} else if (this.filtroEstado === 'pendiente') {
					filtradas = filtradas.filter(inv => !inv.confirmo)
				} else if (this.filtroEstado === 'asistio') {
					filtradas = filtradas.filter(inv => inv.asistio)
				}
			}

			// Filtrar por búsqueda - CORREGIDO
			if (this.filtroBusqueda) {
				const busqueda = this.filtroBusqueda.toLowerCase()
				filtradas = filtradas.filter(inv => {
					const nombre = this.getInvitadoNombre(inv) || ''
					const correo = this.getInvitadoCorreo(inv) || ''
					const dni = this.getInvitadoDni(inv) || ''

					return nombre.toLowerCase().includes(busqueda) ||
						correo.toLowerCase().includes(busqueda) ||
						dni.includes(busqueda)
				})
			}

			return filtradas
		},
  // ... el resto de tus computed properties
    totalInvitaciones() {
      return this.invitaciones.length
    },
    confirmadasCount() {
      return this.invitaciones.filter(inv => inv.confirmo).length
    },
    asistieronCount() {
      return this.invitaciones.filter(inv => inv.asistio).length
    },
    pendientesCount() {
      return this.invitaciones.filter(inv => !inv.confirmo).length
    }
  },
  methods: {
    // Métodos seguros para acceder a datos del evento
    getEventoId(invitacion) {
      // Diferentes estructuras posibles
      return invitacion.evento_id || 
             (invitacion.evento && invitacion.evento.id) ||
             invitacion.evento;
    },

    getEventoNombre(invitacion) {
      return invitacion.evento_nombre || 
             (invitacion.evento && invitacion.evento.nombre) ||
             'Evento sin nombre';
    },

    // Métodos seguros para acceder a datos del invitado - NUEVOS
    getInvitadoNombre(invitacion) {
      return invitacion.invitado_nombre ||
             (invitacion.invitado && invitacion.invitado.nombre) ||
             (invitacion.invitado && `${invitacion.invitado.nombre} ${invitacion.invitado.apellido}`) ||
             'Invitado sin nombre';
    },

    getInvitadoDni(invitacion) {
      return invitacion.invitado_dni ||
             (invitacion.invitado && invitacion.invitado.dni) ||
             'Sin DNI';
    },

    getInvitadoCorreo(invitacion) {
      return invitacion.invitado_correo ||
             (invitacion.invitado && invitacion.invitado.correo) ||
             null;
    },

    getInvitadoTelefono(invitacion) {
      return invitacion.invitado_telefono ||
             (invitacion.invitado && invitacion.invitado.telefono) ||
             null;
    },

    async cargarInvitaciones() {
      try {
        this.cargando = true
        this.error = null
        
        console.log('🔄 Cargando invitaciones y eventos...');
        
        const [invitacionesRes, eventosRes] = await Promise.all([
          axios.get('/api/invitaciones'),
          axios.get('/api/eventos')
        ])

        this.invitaciones = invitacionesRes.data
        this.eventos = eventosRes.data

        console.log('✅ Invitaciones cargadas:', this.invitaciones.length);
        console.log('✅ Eventos cargados:', this.eventos.length);

        // Debug: Ver estructura de datos
        if (this.invitaciones.length > 0) {
          console.log('🔍 Estructura de la primera invitación:', this.invitaciones[0]);
          console.log('🔍 Campos disponibles:', Object.keys(this.invitaciones[0]));
        }

      } catch (error) {
        console.error('Error cargando invitaciones:', error)
        this.error = 'No se pudieron cargar las invitaciones. Verifica la conexión.'
      } finally {
        this.cargando = false
      }
    },

    async confirmarAsistencia(invitacionId) {
      try {
        await axios.put(`/api/invitaciones/${invitacionId}/confirmar`)
        
        const invitacion = this.invitaciones.find(inv => inv.id === invitacionId)
        if (invitacion) {
          invitacion.confirmo = true
        }
        
        alert('✅ Asistencia confirmada exitosamente')
      } catch (error) {
        console.error('Error confirmando asistencia:', error)
        alert('❌ Error al confirmar asistencia')
      }
    },

    async marcarAsistencia(invitacionId) {
      try {
        await axios.put(`/api/invitaciones/${invitacionId}/asistir`)
        
        const invitacion = this.invitaciones.find(inv => inv.id === invitacionId)
        if (invitacion) {
          invitacion.asistio = true
        }
        
        alert('✅ Asistencia registrada exitosamente')
      } catch (error) {
        console.error('Error marcando asistencia:', error)
        alert('❌ Error al marcar asistencia')
      }
    },

    editarInvitacion(invitacionId) {
      this.$router.push(`/invitaciones/editar/${invitacionId}`)
    }
  },
  mounted() {
    this.cargarInvitaciones()
  }
}
</script>

<style scoped>
/* Tus estilos minimalistas aquí (se mantienen igual) */
.page-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  min-height: calc(100vh - 80px);
}

/* Header */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 2rem;
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 1.75rem;
  font-weight: 600;
  color: #1a202c;
  margin-bottom: 0.5rem;
}

.page-subtitle {
  color: #718096;
  font-size: 1rem;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 0.75rem;
}

/* Debug Info */
.debug-info {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1.5rem;
  font-size: 0.875rem;
}

.debug-info p {
  margin: 0.25rem 0;
}

/* ... (el resto de tus estilos se mantienen igual) ... */

/* Botones */
.btn {
  padding: 0.75rem 1.25rem;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 500;
  font-size: 0.9rem;
  transition: all 0.2s ease;
  border: 1px solid transparent;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-primary {
  background: #3182ce;
  color: white;
  border-color: #3182ce;
}

.btn-primary:hover {
  background: #2c5aa0;
  transform: translateY(-1px);
}

.btn-outline {
  background: white;
  color: #4a5568;
  border-color: #e2e8f0;
}

.btn-outline:hover {
  border-color: #3182ce;
  color: #3182ce;
}

.btn-warning {
  background: #d69e2e;
  color: white;
  border-color: #d69e2e;
}

/* Filtros */
.filters-section {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.filters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.filter-label {
  font-weight: 500;
  color: #4a5568;
  font-size: 0.9rem;
}

.filter-select,
.filter-input {
  padding: 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 0.9rem;
  transition: border-color 0.2s ease;
}

.filter-select:focus,
.filter-input:focus {
  outline: none;
  border-color: #3182ce;
}

/* Estados */
.loading-state,
.error-state,
.empty-state {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 3rem 2rem;
  text-align: center;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #e2e8f0;
  border-top: 3px solid #3182ce;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-content h4 {
  color: #e53e3e;
  margin-bottom: 0.5rem;
}

/* Tabla */
.table-section {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
}

.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th {
  background: #626262ff;
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #111112ff;
  font-size: 0.875rem;
  border-bottom: 1px solid #e2e8f0;
}

.data-table td {
  padding: 1rem;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: top;
}

.data-table tr:last-child td {
  border-bottom: none;
}

.data-table tr:hover {
  background: #f7fafc;
}

/* Contenido de celdas */
.cell-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.cell-primary {
  font-weight: 500;
  color: #2d3748;
}

.cell-secondary {
  font-size: 0.875rem;
  color: #718096;
}

.link-small {
  font-size: 0.875rem;
  color: #3182ce;
  text-decoration: none;
}

.link-small:hover {
  text-decoration: underline;
}

.text-muted {
  color: #a0aec0;
  font-style: italic;
}

/* Estados */
.status-group {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
  text-align: center;
}

.status-confirmed {
  background: #c6f6d5;
  color: #276749;
}

.status-pending {
  background: #feebc8;
  color: #744210;
}

.status-attended {
  background: #bee3f8;
  color: #2c5aa0;
}

.status-default {
  background: #e2e8f0;
  color: #4a5568;
}

/* Acciones */
.actions-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.btn-action {
  padding: 0.5rem 0.75rem;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 500;
  border: 1px solid transparent;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-success {
  background: #c6f6d5;
  color: #276749;
  border-color: #9ae6b4;
}

.btn-success:hover {
  background: #9ae6b4;
}

.btn-info {
  background: #bee3f8;
  color: #2c5aa0;
  border-color: #90cdf4;
}

.btn-info:hover {
  background: #90cdf4;
}

.btn-outline {
  background: white;
  color: #4a5568;
  border-color: #e2e8f0;
}

.btn-outline:hover {
  border-color: #3182ce;
  color: #3182ce;
}

/* Estadísticas */
.stats-section {
  margin-top: 2rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.stat-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: #3182ce;
  line-height: 1;
}

.stat-label {
  color: #718096;
  font-size: 0.875rem;
  margin-top: 0.5rem;
}

/* Responsive */
@media (max-width: 768px) {
  .page-container {
    padding: 1rem;
  }
  
  .page-header {
    flex-direction: column;
    gap: 1rem;
  }
  
  .header-actions {
    width: 100%;
    justify-content: stretch;
  }
  
  .header-actions .btn {
    flex: 1;
    justify-content: center;
  }
  
  .filters-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .actions-group {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .data-table {
    font-size: 0.875rem;
  }
}
</style>