<template>
  <div class="page-container">
    
    <!-- Estado: Cargando -->
    <div v-if="cargando" class="loading-state">
      <div class="spinner-large"></div>
      <p>Cargando detalles del evento...</p>
    </div>
    
    <!-- Estado: Error -->
    <div v-else-if="error" class="error-state">
      <h2>Error al cargar el evento</h2>
      <p>{{ error }}</p>
      <router-link to="/eventos" class="btn btn-secondary">Volver a la lista</router-link>
    </div>

    <!-- Estado: Datos cargados correctamente -->
    <div v-else-if="evento" class="content-section">
      <!-- Header del Evento -->
      <div class="page-header">
        <div class="header-content">
          <h1 class="page-title">{{ evento.nombre }}</h1>
          <div class="evento-meta">
            <span class="meta-item">📅 {{ formatoFecha(evento.fecha) }}</span>
            <span class="meta-item">🕒 {{ evento.hora }}</span>
            <span class="meta-item">📍 {{ evento.sede?.nombre || 'Por definir' }}</span>
          </div>
        </div>
        <div class="header-actions">
          <button @click="abrirModalExportar" class="btn btn-danger" :disabled="exportando">
            <span v-if="exportando">
              <span class="spinner"></span>
              Generando...
            </span>
            <span v-else>📄 Exportar PDF</span>
          </button>
        </div>
      </div>

      <!-- Descripción del Evento -->
      <div class="card-minimal" v-if="evento.descripcion">
        <div class="card-header">
          <h3 class="card-title">Descripción</h3>
        </div>
        <div class="card-body">
          <p class="description-text">{{ evento.descripcion }}</p>
        </div>
      </div>

      <!-- Estadísticas Rápidas -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-value">{{ invitados.length }}</div>
          <div class="stat-label">Total Invitados</div>
        </div>
        <div class="stat-card">
          <div class="stat-value text-success">{{ confirmadosCount }}</div>
          <div class="stat-label">Confirmados</div>
        </div>
        <div class="stat-card">
          <div class="stat-value text-info">{{ asistieronCount }}</div>
          <div class="stat-label">Asistieron</div>
        </div>
        <div class="stat-card">
          <div class="stat-value text-warning">{{ personalAsignado.length }}</div>
          <div class="stat-label">Staff Asignado</div>
        </div>
      </div>

      <!-- 🆕 SECCIÓN DE PERSONAL ASIGNADO -->
      <div class="card-minimal">
        <div class="card-header">
          <div class="card-header-content">
            <h3 class="card-title">Staff del Evento ({{ personalAsignado.length }})</h3>
            <div class="card-actions">
              <router-link :to="`/registrar-staff?evento=${evento.id}`" class="btn btn-primary">
                + Asignar Staff
              </router-link>
              <button @click="cargarPersonalDelEvento" class="btn btn-outline" :disabled="cargandoPersonal">
                <span v-if="cargandoPersonal">
                  <span class="spinner"></span>
                </span>
                Actualizar
              </button>
            </div>
          </div>
        </div>
        
        <div class="card-body">
          <!-- Lista de Personal Asignado -->
          <div v-if="personalAsignado.length" class="personal-grid">
            <div v-for="persona in personalAsignado" :key="persona.id" class="personal-card">
              <div class="personal-avatar">
                <div class="avatar-placeholder">
                  {{ getIniciales(persona.nombre, persona.apellido) }}
                </div>
              </div>
              <div class="personal-info">
                <h4>{{ persona.nombre }} {{ persona.apellido }}</h4>
                <p class="personal-role">{{ persona.rol }}</p>
                <p class="personal-contact">
                  <span v-if="persona.correo">{{ persona.correo }}</span>
                  <span v-if="persona.caracter" class="personal-caracter">• {{ persona.caracter }}</span>
                </p>
              </div>
              <div class="personal-status">
                <span class="status-badge" :class="persona.asistio ? 'status-success' : 'status-warning'">
                  {{ persona.asistio ? '✅ Asistió' : '⏳ Pendiente' }}
                </span>
                <button 
                  v-if="!persona.asistio"
                  @click="marcarAsistenciaStaff(persona.id)"
                  class="btn-action btn-success"
                  title="Marcar como asistió"
                  :disabled="marcandoAsistencia"
                >
                  Confirmar Asistencia
                </button>
              </div>
            </div>
          </div>

          <!-- Estados vacíos -->
          <div v-else-if="cargandoPersonal" class="loading-state">
            <div class="spinner"></div>
            <p>Cargando staff del evento...</p>
          </div>
          <div v-else class="empty-state">
            <h3>No hay staff asignado</h3>
            <p>Puedes asignar personal al evento para gestionar sus funciones y asistencia.</p>
            <router-link :to="`/registrar-staff?evento=${evento.id}`" class="btn btn-primary">
              + Asignar Primer Staff
            </router-link>
          </div>
        </div>
      </div>

      <!-- Sección de Invitados -->
      <div class="card-minimal">
        <div class="card-header">
          <div class="card-header-content">
            <h3 class="card-title">Invitados ({{ invitados.length }})</h3>
            <div class="card-actions">
              <router-link :to="`/invitaciones/crear?evento=${evento.id}`" class="btn btn-primary">
                + Nueva Invitación
              </router-link>
              <button @click="cargarInvitaciones" class="btn btn-outline" :disabled="cargandoInvitaciones">
                <span v-if="cargandoInvitaciones">
                  <span class="spinner"></span>
                </span>
                Actualizar
              </button>
            </div>
          </div>
        </div>
        
        <div class="card-body">
          <!-- Filtros de Invitados -->
          <div class="filters-grid">
            <div class="filter-group">
              <label class="filter-label">Filtrar por estado</label>
              <select v-model="filtroEstado" class="filter-select">
                <option value="todos">Todos los estados</option>
                <option value="confirmado">Confirmados</option>
                <option value="pendiente">Pendientes</option>
                <option value="asistio">Asistieron</option>
              </select>
            </div>
            <div class="filter-group">
              <label class="filter-label">Buscar invitado</label>
              <input 
                v-model="filtroBusqueda" 
                type="text" 
                placeholder="Nombre, DNI o email..." 
                class="filter-input"
              >
            </div>
          </div>

          <!-- Lista de Invitados -->
          <div v-if="invitadosFiltrados.length" class="table-section">
            <div class="table-container">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Invitado</th>
                    <th>Contacto</th>
                    <th>Carácter</th>
                    <th>Estado</th>
                    <th>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="invitacion in invitadosFiltrados" :key="invitacion.id">
                    <td>
                      <div class="cell-content">
                        <div class="cell-primary">{{ invitacion.invitado.nombre }} {{ invitacion.invitado.apellido }}</div>
                        <div class="cell-secondary">DNI: {{ invitacion.invitado.dni }}</div>
                      </div>
                    </td>
                    <td>
                      <div class="cell-content">
                        <div v-if="invitacion.invitado.correo" class="cell-secondary">
                          {{ invitacion.invitado.correo }}
                        </div>
                        <div v-if="invitacion.invitado.telefono" class="cell-secondary">
                          {{ invitacion.invitado.telefono }}
                        </div>
                      </div>
                    </td>
                    <td>
                      <span class="badge-minimal">{{ invitacion.invitado.caracter || 'Invitado' }}</span>
                    </td>
                    <td>
                      <div class="status-group">
                        <span class="status-badge" :class="invitacion.confirmo ? 'status-success' : 'status-warning'">
                          {{ invitacion.confirmo ? 'Confirmado' : 'Pendiente' }}
                        </span>
                        <span class="status-badge" :class="invitacion.asistio ? 'status-info' : 'status-default'">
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
                          title="Confirmar asistencia"
                        >
                          Confirmar
                        </button>
                        <button 
                          v-if="!invitacion.asistio && invitacion.confirmo"
                          @click="marcarAsistencia(invitacion.id)"
                          class="btn-action btn-info"
                          title="Marcar como asistió"
                        >
                          Asistió
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Estados vacíos -->
          <div v-else-if="cargandoInvitaciones" class="loading-state">
            <div class="spinner"></div>
            <p>Cargando lista de invitados...</p>
          </div>
          <div v-else-if="invitados.length === 0" class="empty-state">
            <h3>No hay invitados registrados</h3>
            <p>Puedes agregar invitados creando una nueva invitación.</p>
            <router-link :to="`/invitaciones/crear?evento=${evento.id}`" class="btn btn-primary">
              + Crear Primera Invitación
            </router-link>
          </div>
          <div v-else class="empty-state">
            <h3>No se encontraron invitados</h3>
            <p>Intenta ajustar los criterios de búsqueda.</p>
          </div>
        </div>
      </div>

      <!-- Acciones -->
      <div class="actions-section">
        <router-link to="/eventos" class="btn btn-secondary">Volver a la lista</router-link>
        <div class="actions-group">
          <router-link :to="`/acreditacion?evento=${evento.id}`" class="btn btn-danger">
            Ir a Acreditación
          </router-link>
          <router-link :to="'/eventos/editar/' + evento.id" class="btn btn-warning">
            Editar Evento
          </router-link>
        </div>
      </div>
    </div>

    <!-- Estado: No hay datos después de cargar -->
    <div v-else class="empty-state">
      <h2>No se encontraron datos</h2>
      <p>El evento no existe o no se pudieron cargar los datos.</p>
      <router-link to="/eventos" class="btn btn-secondary">Volver a la lista</router-link>
    </div>

    <!-- Modal para agregar observaciones -->
    <div v-if="mostrarModalObservaciones" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Agregar Observaciones al Reporte</h3>
          <button @click="cerrarModal" class="btn-close">&times;</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">Observaciones (opcional)</label>
            <textarea 
              v-model="observacionesPDF" 
              class="form-textarea" 
              placeholder="Ej: Evento realizado con éxito, alta participación del público, comentarios importantes..."
              rows="6"
              maxlength="500"
            ></textarea>
            <div class="char-counter">{{ observacionesPDF.length }}/500 caracteres</div>
          </div>
          <div class="form-group">
            <label class="form-checkbox">
              <input type="checkbox" v-model="incluirEstadisticas" class="checkbox-input">
              <span class="checkmark"></span>
              Incluir estadísticas resumidas
            </label>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="cerrarModal" class="btn btn-secondary">Cancelar</button>
          <button @click="exportarPDF" class="btn btn-danger">
            <span v-if="exportando">
              <span class="spinner"></span>
              Generando...
            </span>
            <span v-else>📄 Generar PDF</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'EventoDetalle',
  data() {
    return {
      evento: null, 
      invitados: [],
      personalAsignado: [],
      cargando: true,
      cargandoInvitaciones: false,
      cargandoPersonal: false,
      exportando: false,
      marcandoAsistencia: false,
      error: null,
      filtroEstado: 'todos',
      filtroBusqueda: '',
      mostrarModalObservaciones: false,
      observacionesPDF: '',
      incluirEstadisticas: true
    }
  },
  computed: {
    invitadosFiltrados() {
      let filtrados = this.invitados

      if (this.filtroEstado !== 'todos') {
        if (this.filtroEstado === 'confirmado') {
          filtrados = filtrados.filter(inv => inv.confirmo)
        } else if (this.filtroEstado === 'pendiente') {
          filtrados = filtrados.filter(inv => !inv.confirmo)
        } else if (this.filtroEstado === 'asistio') {
          filtrados = filtrados.filter(inv => inv.asistio)
        }
      }

      if (this.filtroBusqueda) {
        const busqueda = this.filtroBusqueda.toLowerCase()
        filtrados = filtrados.filter(inv =>
          inv.invitado.nombre.toLowerCase().includes(busqueda) ||
          inv.invitado.apellido.toLowerCase().includes(busqueda) ||
          inv.invitado.dni.includes(busqueda) ||
          (inv.invitado.correo && inv.invitado.correo.toLowerCase().includes(busqueda))
        )
      }

      return filtrados
    },

    confirmadosCount() {
      return this.invitados.filter(inv => inv.confirmo).length
    },
    asistieronCount() {
      return this.invitados.filter(inv => inv.asistio).length
    }
  },
  methods: {
    formatoFecha(fechaString) {
      if (!fechaString) return 'N/A';
      try {
        return new Date(fechaString).toLocaleDateString('es-ES', { 
          weekday: 'long', 
          year: 'numeric', 
          month: 'long', 
          day: 'numeric' 
        });
      } catch (e) {
        return fechaString;
      }
    },

    getIniciales(nombre, apellido) {
      const primeraLetraNombre = nombre ? nombre.charAt(0) : '';
      const primeraLetraApellido = apellido ? apellido.charAt(0) : '';
      return (primeraLetraNombre + primeraLetraApellido).toUpperCase();
    },

    async cargarEvento() {
      const id = this.$route.params.id
      
      try {
        this.cargando = true
        this.error = null
        
        const response = await axios.get(`/api/eventos/${id}`)
        this.evento = response.data
        await Promise.all([
          this.cargarInvitaciones(),
          this.cargarPersonalDelEvento()
        ])
        
      } catch (err) {
        console.error('Error al cargar el evento:', err)
        if (err.response?.status === 404) {
          this.error = 'El evento no fue encontrado.';
        } else {
          this.error = 'No se pudo cargar la información del evento.';
        }
      } finally {
        this.cargando = false
      }
    },

    // 🆕 MÉTODO CORREGIDO: Cargar personal del evento con diagnóstico
    async cargarPersonalDelEvento() {
      const eventoId = this.$route.params.id
      
      try {
        this.cargandoPersonal = true
        console.log('🔍 Iniciando carga de personal para evento:', eventoId)
        
        const response = await axios.get(`/api/eventos/${eventoId}/detalle`)
        console.log('✅ Respuesta completa del backend:', response)
        console.log('✅ Datos del personal recibidos:', response.data.personal)
        
        this.personalAsignado = response.data.personal || []
        console.log('✅ Personal asignado después de procesar:', this.personalAsignado)
        
      } catch (err) {
        console.error('❌ Error al cargar personal del evento:', err)
        console.error('❌ Detalles del error:', err.response)
        this.personalAsignado = []
      } finally {
        this.cargandoPersonal = false
      }
    },

    // 🆕 MÉTODO MEJORADO: Marcar asistencia del staff
    async marcarAsistenciaStaff(personalId) {
      try {
        this.marcandoAsistencia = true
        const eventoId = this.$route.params.id
        
        console.log('🔍 Marcando asistencia para personal:', personalId, 'en evento:', eventoId)
        
        await axios.put(`/api/eventos/${eventoId}/personal/${personalId}/asistencia`, {
          asistio: true
        })
        
        // Actualizar estado local
        const persona = this.personalAsignado.find(p => p.id === personalId)
        if (persona) {
          persona.asistio = true
        }
        
        alert('✅ Asistencia del staff registrada exitosamente')
      } catch (error) {
        console.error('❌ Error marcando asistencia del staff:', error)
        alert('❌ Error al registrar asistencia del staff')
      } finally {
        this.marcandoAsistencia = false
      }
    },

    async cargarInvitaciones() {
      const eventoId = this.$route.params.id
      
      try {
        this.cargandoInvitaciones = true
        const response = await axios.get(`/api/invitaciones/evento/${eventoId}`)
        this.invitados = response.data
      } catch (err) {
        console.error('Error al cargar invitaciones:', err)
        await this.intentarEndpointAlternativo(eventoId)
      } finally {
        this.cargandoInvitaciones = false
      }
    },

    async intentarEndpointAlternativo(eventoId) {
      try {
        const response = await axios.get(`/api/invitaciones`)
        this.invitados = response.data.filter(inv => 
          inv.evento && inv.evento.id == eventoId
        )
      } catch (err) {
        console.error('Error con endpoint alternativo:', err)
        this.invitados = []
      }
    },

    async confirmarAsistencia(invitacionId) {
      try {
        await axios.put(`/api/invitaciones/${invitacionId}/confirmar`)
        const invitacion = this.invitados.find(inv => inv.id === invitacionId)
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
        await axios.put(`/api/invitaciones/${invitacionId}`)
        const invitacion = this.invitados.find(inv => inv.id === invitacionId)
        if (invitacion) {
          invitacion.asistio = true
        }
        alert('✅ Asistencia registrada exitosamente')
      } catch (error) {
        console.error('Error marcando asistencia:', error)
        alert('❌ Error al marcar asistencia')
      }
    },

    abrirModalExportar() {
      this.mostrarModalObservaciones = true
      this.observacionesPDF = ''
      this.incluirEstadisticas = true
    },

    cerrarModal() {
      this.mostrarModalObservaciones = false
      this.observacionesPDF = ''
    },

    async exportarPDF() {
      try {
        this.exportando = true
        
        const ventana = window.open('', '_blank')
        const contenido = this.generarContenidoPDF()
        
        ventana.document.write(`
          <!DOCTYPE html>
          <html>
            <head>
              <title>Detalle Evento - ${this.evento.nombre}</title>
              <style>
                body { 
                  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                  margin: 20px; 
                  color: #333;
                  line-height: 1.4;
                }
                .header { 
                  text-align: center; 
                  margin-bottom: 30px; 
                  border-bottom: 2px solid #2c3e50; 
                  padding-bottom: 20px; 
                }
                .header h1 {
                  color: #2c3e50;
                  margin-bottom: 10px;
                  font-size: 24px;
                }
                .section { 
                  margin: 25px 0; 
                  page-break-inside: avoid;
                }
                .section h2 {
                  color: #2c3e50;
                  border-bottom: 1px solid #ddd;
                  padding-bottom: 8px;
                  margin-bottom: 15px;
                  font-size: 18px;
                }
                .stats { 
                  display: flex; 
                  justify-content: space-around; 
                  margin: 20px 0; 
                  flex-wrap: wrap;
                }
                .stat-item { 
                  text-align: center; 
                  padding: 15px;
                  margin: 5px;
                  background: #f8f9fa;
                  border-radius: 8px;
                  min-width: 120px;
                }
                .stat-item h3 {
                  font-size: 24px;
                  margin: 0;
                  color: #2c3e50;
                }
                .table { 
                  width: 100%; 
                  border-collapse: collapse; 
                  margin: 15px 0;
                  font-size: 12px;
                }
                .table th, .table td { 
                  border: 1px solid #ddd; 
                  padding: 10px 8px; 
                  text-align: left; 
                }
                .table th { 
                  background-color: #2c3e50; 
                  color: white;
                  font-weight: bold;
                }
                .table tr:nth-child(even) {
                  background-color: #f8f9fa;
                }
                .badge { 
                  padding: 4px 8px; 
                  border-radius: 12px; 
                  font-size: 10px; 
                  font-weight: bold;
                }
                .badge-success { background: #d4edda; color: #155724; }
                .badge-warning { background: #fff3cd; color: #856404; }
                .badge-info { background: #d1ecf1; color: #0c5460; }
                .observaciones { 
                  background: #f8f9fa; 
                  padding: 15px; 
                  border-radius: 8px; 
                  border-left: 4px solid #3182ce;
                  margin: 20px 0;
                }
                .observaciones h3 {
                  margin-top: 0;
                  color: #2c3e50;
                }
                .footer { 
                  margin-top: 30px; 
                  text-align: center; 
                  color: #666;
                  font-size: 12px;
                  border-top: 1px solid #ddd;
                  padding-top: 15px;
                }
                @media print {
                  body { margin: 0.5in; }
                  .header { margin-bottom: 20px; }
                  .section { margin: 20px 0; }
                }
              </style>
            </head>
            <body>
              ${contenido}
            </body>
          </html>
        `)
        
        ventana.document.close()
        setTimeout(() => {
          ventana.print()
        }, 500)
        
        this.cerrarModal()
        
      } catch (error) {
        console.error('Error exportando PDF:', error)
        alert('❌ Error al generar PDF')
      } finally {
        this.exportando = false
      }
    },

    generarContenidoPDF() {
      const fechaGeneracion = new Date().toLocaleDateString('es-ES', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })

      return `
        <div class="header">
          <h1>${this.evento.nombre}</h1>
          <p><strong>Fecha del evento:</strong> ${this.formatoFecha(this.evento.fecha)}</p>
          <p><strong>Hora:</strong> ${this.evento.hora} | <strong>Lugar:</strong> ${this.evento.sede?.nombre || 'No especificado'}</p>
          ${this.evento.descripcion ? `<p><strong>Descripción:</strong> ${this.evento.descripcion}</p>` : ''}
        </div>
        
        ${this.incluirEstadisticas ? `
        <div class="section">
          <h2>Resumen del Evento</h2>
          <div class="stats">
            <div class="stat-item">
              <h3>${this.invitados.length}</h3>
              <p>Total Invitados</p>
            </div>
            <div class="stat-item">
              <h3>${this.confirmadosCount}</h3>
              <p>Confirmados</p>
            </div>
            <div class="stat-item">
              <h3>${this.asistieronCount}</h3>
              <p>Asistieron</p>
            </div>
            <div class="stat-item">
              <h3>${this.personalAsignado.length}</h3>
              <p>Staff Asignado</p>
            </div>
          </div>
        </div>
        ` : ''}
        
        ${this.observacionesPDF ? `
        <div class="section">
          <div class="observaciones">
            <h3>Observaciones</h3>
            <p>${this.observacionesPDF.replace(/\n/g, '<br>')}</p>
          </div>
        </div>
        ` : ''}
        
        <div class="section">
          <h2>Staff del Evento</h2>
          <table class="table">
            <thead>
              <tr>
                <th>Nombre</th>
                <th>Función</th>
                <th>Carácter</th>
                <th>Asistencia</th>
              </tr>
            </thead>
            <tbody>
              ${this.personalAsignado.map(persona => `
                <tr>
                  <td>${persona.nombre} ${persona.apellido}</td>
                  <td>${persona.rol}</td>
                  <td>${persona.caracter || '-'}</td>
                  <td>
                    <span class="badge ${persona.asistio ? 'badge-success' : 'badge-warning'}">
                      ${persona.asistio ? 'Asistió' : 'Pendiente'}
                    </span>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
        
        <div class="section">
          <h2>Lista de Invitados</h2>
          <table class="table">
            <thead>
              <tr>
                <th>Nombre Completo</th>
                <th>DNI</th>
                <th>Email</th>
                <th>Teléfono</th>
                <th>Carácter</th>
                <th>Confirmación</th>
                <th>Asistencia</th>
              </tr>
            </thead>
            <tbody>
              ${this.invitados.map(inv => `
                <tr>
                  <td>${inv.invitado.nombre} ${inv.invitado.apellido}</td>
                  <td>${inv.invitado.dni}</td>
                  <td>${inv.invitado.correo || '-'}</td>
                  <td>${inv.invitado.telefono || '-'}</td>
                  <td>${inv.invitado.caracter || 'Invitado'}</td>
                  <td>
                    <span class="badge ${inv.confirmo ? 'badge-success' : 'badge-warning'}">
                      ${inv.confirmo ? 'Confirmado' : 'Pendiente'}
                    </span>
                  </td>
                  <td>
                    <span class="badge ${inv.asistio ? 'badge-info' : 'badge-warning'}">
                      ${inv.asistio ? 'Asistió' : 'No asistió'}
                    </span>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
        
        <div class="footer">
          <p><strong>Generado el:</strong> ${fechaGeneracion}</p>
        </div>
      `
    }
  },
  mounted() {
    this.cargarEvento()
  }
}
</script>

<style scoped>
/* 🆕 ESTILOS NUEVOS PARA LA SECCIÓN DE PERSONAL */

.personal-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
}

.personal-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.25rem;
  transition: all 0.2s ease;
}

.personal-card:hover {
  border-color: #3182ce;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.personal-avatar {
  flex-shrink: 0;
}

.avatar-placeholder {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 1rem;
}

.personal-info {
  flex: 1;
  min-width: 0;
}

.personal-info h4 {
  margin: 0 0 0.25rem 0;
  color: #2d3748;
  font-size: 1rem;
  font-weight: 600;
}

.personal-role {
  margin: 0 0 0.25rem 0;
  color: #3182ce;
  font-weight: 500;
  font-size: 0.9rem;
}

.personal-contact {
  margin: 0;
  color: #718096;
  font-size: 0.8rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.personal-caracter {
  color: #38a169;
}

.personal-status {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.5rem;
  flex-shrink: 0;
}

/* 🆕 FIN ESTILOS NUEVOS */

/* El resto de tus estilos existentes se mantienen igual */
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

.evento-meta {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.meta-item {
  color: #718096;
  font-size: 0.9rem;
}

.header-actions {
  display: flex;
  gap: 0.75rem;
}

/* Cards */
.card-minimal {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 1.5rem;
}

.card-header {
  padding: 1.5rem 1.5rem 0.5rem 1.5rem;
}

.card-header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.card-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.card-actions {
  display: flex;
  gap: 0.75rem;
}

.card-body {
  padding: 0 1.5rem 1.5rem 1.5rem;
}

.description-text {
  line-height: 1.6;
  color: #4a5568;
  margin: 0;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.5rem;
}

.stat-label {
  color: #718096;
  font-size: 0.875rem;
}

/* Filters */
.filters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
  padding: 1rem;
  background: #f7fafc;
  border-radius: 8px;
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

/* Table */
.table-section {
  margin-bottom: 1rem;
}

.table-container {
  overflow-x: auto;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  background: white;
}

.data-table th {
  background: #f7fafc;
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #4a5568;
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

/* Cell Content */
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

/* Badges */
.badge-minimal {
  padding: 0.25rem 0.5rem;
  background: #e2e8f0;
  color: #4a5568;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 500;
}

.status-group {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.status-badge {
  padding: 0.375rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
  text-align: center;
}

.status-success {
  background: #c6f6d5;
  color: #276749;
}

.status-warning {
  background: #feebc8;
  color: #744210;
}

.status-info {
  background: #bee3f8;
  color: #2c5aa0;
}

.status-default {
  background: #e2e8f0;
  color: #4a5568;
}

/* Actions */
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

/* Buttons */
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

.btn-danger {
  background: #e53e3e;
  color: white;
  border-color: #e53e3e;
}

.btn-danger:hover {
  background: #c53030;
  transform: translateY(-1px);
}

.btn-warning {
  background: #d69e2e;
  color: white;
  border-color: #d69e2e;
}

.btn-warning:hover {
  background: #b7941e;
  transform: translateY(-1px);
}

.btn-secondary {
  background: #718096;
  color: white;
  border-color: #718096;
}

.btn-secondary:hover {
  background: #4a5568;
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

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

/* Actions Section */
.actions-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 2rem;
  padding-top: 2rem;
  border-top: 1px solid #e2e8f0;
  flex-wrap: wrap;
  gap: 1rem;
}

/* States */
.loading-state,
.error-state,
.empty-state {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 3rem 2rem;
  text-align: center;
}

.error-state {
  border-color: #fed7d7;
  background: #fff5f5;
}

.error-state h2 {
  color: #c53030;
  margin-bottom: 1rem;
}

.empty-state h2,
.empty-state h3 {
  color: #2d3748;
  margin-bottom: 1rem;
}

.empty-state p {
  color: #718096;
  margin-bottom: 1.5rem;
}

/* Spinners */
.spinner-large {
  width: 40px;
  height: 40px;
  border: 3px solid #e2e8f0;
  border-top: 3px solid #3182ce;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top: 2px solid currentColor;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  display: inline-block;
  margin-right: 0.5rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Text Colors */
.text-success { color: #38a169; }
.text-warning { color: #d69e2e; }
.text-info { color: #3182ce; }

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #e2e8f0;
}

.modal-header h3 {
  margin: 0;
  color: #2d3748;
  font-size: 1.25rem;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #718096;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-close:hover {
  color: #4a5568;
}

.modal-body {
  padding: 1.5rem;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  padding: 1.5rem;
  border-top: 1px solid #e2e8f0;
}

/* Form Styles */
.form-group {
  margin-bottom: 1.5rem;
}

.form-label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #4a5568;
}

.form-textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-family: inherit;
  font-size: 0.9rem;
  resize: vertical;
  transition: border-color 0.2s ease;
}

.form-textarea:focus {
  outline: none;
  border-color: #3182ce;
}

.char-counter {
  text-align: right;
  font-size: 0.75rem;
  color: #718096;
  margin-top: 0.25rem;
}

.form-checkbox {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-size: 0.9rem;
  color: #4a5568;
}

.checkbox-input {
  margin-right: 0.5rem;
}

.checkmark {
  width: 16px;
  height: 16px;
  border: 2px solid #e2e8f0;
  border-radius: 3px;
  margin-right: 0.5rem;
  position: relative;
}

.checkbox-input:checked + .checkmark {
  background: #3182ce;
  border-color: #3182ce;
}

.checkbox-input:checked + .checkmark::after {
  content: '';
  position: absolute;
  left: 4px;
  top: 1px;
  width: 4px;
  height: 8px;
  border: solid white;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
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
  
  .card-header-content {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .card-actions {
    width: 100%;
    justify-content: space-between;
  }
  
  .filters-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .personal-grid {
    grid-template-columns: 1fr;
  }
  
  .personal-card {
    flex-direction: column;
    text-align: center;
    gap: 0.75rem;
  }
  
  .personal-status {
    align-items: center;
  }
  
  .actions-section {
    flex-direction: column;
    align-items: stretch;
  }
  
  .actions-group {
    width: 100%;
    flex-direction: row;
    justify-content: space-between;
  }
  
  .data-table {
    font-size: 0.875rem;
  }
  
  .modal-content {
    margin: 1rem;
  }
  
  .modal-footer {
    flex-direction: column;
  }
  
  .modal-footer .btn {
    width: 100%;
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .evento-meta {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .card-actions {
    flex-direction: column;
  }
  
  .actions-group {
    flex-direction: column;
  }
}
</style>