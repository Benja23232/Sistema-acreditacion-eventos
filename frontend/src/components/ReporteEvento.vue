<template>
  <div class="page-container">
    <!-- Header -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">Reportes de Eventos</h1>
        <p class="page-subtitle">Genera reportes detallados y análisis de tus eventos</p>
      </div>
    </div>

    <!-- Selector de Evento -->
    <div class="selector-section">
      <div class="card-minimal">
        <div class="card-header">
          <h3 class="card-title">Seleccionar Evento</h3>
          <p class="card-subtitle">Elige el evento para generar el reporte</p>
        </div>
        <div class="card-body">
          <select v-model="eventoId" @change="cargarEvento" class="form-select-minimal">
            <option value="">-- Seleccionar evento --</option>
            <option v-for="evento in todosLosEventos" :key="evento.id" :value="evento.id">
              {{ evento.nombre }} - {{ formatoFechaCorta(evento.fecha) }}
              {{ eventoFinalizado(evento) ? '✓' : '⏳' }}
            </option>
          </select>

          <div v-if="todosLosEventos.length === 0 && !cargando" class="empty-state">
            <p>No hay eventos creados</p>
            <button @click="irAGestionEventos" class="btn btn-primary">
              Crear Primer Evento
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Panel de Reportes -->
    <div v-if="eventoSeleccionado" class="content-section">
      
      <!-- Información del Evento -->
      <div class="evento-info">
        <div class="evento-header">
          <h2 class="evento-nombre">{{ eventoSeleccionado.nombre }}</h2>
          <div class="evento-meta">
            <span class="evento-estado" :class="eventoFinalizado(eventoSeleccionado) ? 'estado-finalizado' : 'estado-activo'">
              {{ eventoFinalizado(eventoSeleccionado) ? 'Finalizado' : 'En curso' }}
            </span>
            <span class="evento-fecha">{{ formatoFecha(eventoSeleccionado.fecha) }}</span>
            <span class="evento-lugar">{{ eventoSeleccionado.lugar || 'Ubicación no especificada' }}</span>
          </div>
        </div>
      </div>

      <!-- Tipo de Reporte -->
      <div class="tabs-section">
        <div class="tabs-container">
          <button 
            @click="tipoReporte = 'lista'"
            class="tab-button"
            :class="{ active: tipoReporte === 'lista' }"
          >
            Lista de Invitados
          </button>
          <button 
            v-if="eventoFinalizado(eventoSeleccionado)"
            @click="tipoReporte = 'evaluacion'"
            class="tab-button"
            :class="{ active: tipoReporte === 'evaluacion' }"
          >
            Evaluación Final
          </button>
          <button 
            v-else
            class="tab-button disabled"
            disabled
          >
            Evaluación Final
          </button>
        </div>
      </div>

      <!-- Modal para Observaciones -->
      <div v-if="mostrarModalExportar" class="modal-overlay">
        <div class="modal-content">
          <div class="modal-header">
            <h3>Configuración del Reporte</h3>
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
            <div class="form-group">
              <label class="form-checkbox">
                <input type="checkbox" v-model="incluirAnalisis" class="checkbox-input">
                <span class="checkmark"></span>
                Incluir análisis por tipo de invitado
              </label>
            </div>
          </div>
          <div class="modal-footer">
            <button @click="cerrarModal" class="btn btn-secondary">Cancelar</button>
            <button @click="confirmarExportarPDF" class="btn btn-danger">
              <span v-if="exportando">
                <span class="spinner"></span>
                Generando...
              </span>
              <span v-else>📄 Generar PDF</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Reporte: Lista de Invitados -->
      <div v-if="tipoReporte === 'lista'" class="reporte-section">
        <div class="card-minimal">
          <div class="card-header">
            <h3 class="card-title">Lista de Invitados</h3>
          </div>
          <div class="card-body">
            
            <!-- Resumen Estadístico -->
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-value">{{ estadisticas.totalInvitados }}</div>
                <div class="stat-label">Total Invitados</div>
              </div>
              <div class="stat-item">
                <div class="stat-value text-success">{{ estadisticas.confirmados }}</div>
                <div class="stat-label">Confirmados</div>
              </div>
              <div class="stat-item">
                <div class="stat-value text-warning">{{ estadisticas.pendientes }}</div>
                <div class="stat-label">Pendientes</div>
              </div>
              <div class="stat-item">
                <div class="stat-value text-info">{{ estadisticas.asistieron }}</div>
                <div class="stat-label">Asistieron</div>
              </div>
            </div>

            <!-- Lista Detallada -->
            <div class="table-section">
              <div class="table-container">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th>Nombre Completo</th>
                      <th>DNI</th>
                      <th>Email</th>
                      <th>Teléfono</th>
                      <th>Carácter</th>
                      <th>Ubicación</th>
                      <th>Confirmación</th>
                      <th>Asistencia</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="invitacion in todosLosInvitados" :key="invitacion.id">
                      <td>
                        <strong>{{ invitacion.invitado.nombre }} {{ invitacion.invitado.apellido }}</strong>
                      </td>
                      <td>
                        <code>{{ invitacion.invitado.dni }}</code>
                      </td>
                      <td>{{ invitacion.invitado.correo || '-' }}</td>
                      <td>{{ invitacion.invitado.telefono || '-' }}</td>
                      <td>
                        <span class="badge-minimal">{{ invitacion.invitado.caracter || 'Invitado' }}</span>
                      </td>
                      <td>{{ invitacion.ubicacion || '-' }}</td>
                      <td>
                        <span class="status-badge" :class="invitacion.confirmo ? 'status-success' : 'status-warning'">
                          {{ invitacion.confirmo ? 'Confirmado' : 'Pendiente' }}
                        </span>
                      </td>
                      <td>
                        <span class="status-badge" :class="invitacion.asistio ? 'status-info' : 'status-default'">
                          {{ invitacion.asistio ? 'Asistió' : 'No asistió' }}
                        </span>
                        <div v-if="invitacion.asistio" class="time-text">
                          {{ formatoHora(invitacion.hora_asistencia) }}
                        </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Reporte: Evaluación Final -->
      <div v-if="tipoReporte === 'evaluacion'" class="reporte-section">
        <div class="card-minimal">
          <div class="card-header">
            <h3 class="card-title">Evaluación Final del Evento</h3>
          </div>
          <div class="card-body">
            
            <!-- Métricas Principales -->
            <div class="metrics-grid">
              <div class="metric-card">
                <div class="metric-value">{{ estadisticas.totalInvitados }}</div>
                <div class="metric-label">Invitados</div>
              </div>
              <div class="metric-card">
                <div class="metric-value text-success">{{ estadisticas.confirmados }}</div>
                <div class="metric-label">Confirmados</div>
                <div class="metric-subtext">{{ estadisticas.porcentajeConfirmados }}%</div>
              </div>
              <div class="metric-card">
                <div class="metric-value text-info">{{ estadisticas.asistieron }}</div>
                <div class="metric-label">Asistieron</div>
                <div class="metric-subtext">{{ estadisticas.porcentajeAsistencia }}%</div>
              </div>
              <div class="metric-card">
                <div class="metric-value text-warning">{{ estadisticas.noAsistieron }}</div>
                <div class="metric-label">No Asistieron</div>
                <div class="metric-subtext">{{ estadisticas.porcentajeNoAsistencia }}%</div>
              </div>
              <div class="metric-card">
                <div class="metric-value text-danger">{{ estadisticas.noConfirmados }}</div>
                <div class="metric-label">Sin Confirmar</div>
                <div class="metric-subtext">{{ estadisticas.porcentajePendientes }}%</div>
              </div>
              <div class="metric-card">
                <div class="metric-value" :class="estadisticas.porcentajeAsistencia >= 70 ? 'text-success' : 'text-warning'">
                  {{ estadisticas.porcentajeAsistencia }}%
                </div>
                <div class="metric-label">Tasa Asistencia</div>
              </div>
            </div>

            <!-- Gráficos -->
            <div class="charts-grid">
              <div class="chart-card">
                <h5>Estado de Confirmaciones</h5>
                <div class="chart-container">
                  <div class="chart-item">
                    <div class="chart-label">Confirmados</div>
                    <div class="chart-bar-container">
                      <div 
                        class="chart-bar bg-success" 
                        :style="{ width: estadisticas.porcentajeConfirmados + '%' }"
                      ></div>
                    </div>
                    <div class="chart-value">{{ estadisticas.confirmados }}</div>
                  </div>
                  <div class="chart-item">
                    <div class="chart-label">Pendientes</div>
                    <div class="chart-bar-container">
                      <div 
                        class="chart-bar bg-warning" 
                        :style="{ width: estadisticas.porcentajePendientes + '%' }"
                      ></div>
                    </div>
                    <div class="chart-value">{{ estadisticas.pendientes }}</div>
                  </div>
                </div>
              </div>

              <div class="chart-card">
                <h5>Resultado de Asistencia</h5>
                <div class="chart-container">
                  <div class="chart-item">
                    <div class="chart-label">Presentes</div>
                    <div class="chart-bar-container">
                      <div 
                        class="chart-bar bg-info" 
                        :style="{ width: estadisticas.porcentajeAsistencia + '%' }"
                      ></div>
                    </div>
                    <div class="chart-value">{{ estadisticas.asistieron }}</div>
                  </div>
                  <div class="chart-item">
                    <div class="chart-label">Ausentes</div>
                    <div class="chart-bar-container">
                      <div 
                        class="chart-bar bg-danger" 
                        :style="{ width: estadisticas.porcentajeNoAsistencia + '%' }"
                      ></div>
                    </div>
                    <div class="chart-value">{{ estadisticas.noAsistieron }}</div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Análisis por Carácter -->
            <div v-if="Object.keys(estadisticas.porCaracter).length > 0" class="analysis-section">
              <h5>Análisis por Tipo de Invitado</h5>
              <div class="table-container">
                <table class="data-table compact">
                  <thead>
                    <tr>
                      <th>Carácter</th>
                      <th>Total</th>
                      <th>Confirmados</th>
                      <th>Asistieron</th>
                      <th>Tasa Asistencia</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(stats, caracter) in estadisticas.porCaracter" :key="caracter">
                      <td><strong>{{ caracter || 'Invitado' }}</strong></td>
                      <td>{{ stats.total }}</td>
                      <td>{{ stats.confirmados }}</td>
                      <td>{{ stats.asistieron }}</td>
                      <td>
                        <span :class="stats.porcentajeAsistencia >= 70 ? 'text-success' : 'text-warning'">
                          {{ stats.porcentajeAsistencia }}%
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Acciones de Exportación -->
      <div class="actions-section">
        <div class="card-minimal">
          <div class="card-body">
            <div class="actions-header">
              <h4>Exportar Reporte</h4>
              <p>Descarga el reporte en diferentes formatos</p>
            </div>
            <div class="actions-grid">
              <button @click="abrirModalExportar" class="btn btn-danger" :disabled="exportando">
                <span v-if="exportando">
                  <span class="spinner"></span>
                  Generando...
                </span>
                <span v-else>📄 PDF</span>
              </button>
              <button @click="exportarExcel" class="btn btn-success" :disabled="exportando">
                <span v-if="exportando">
                  <span class="spinner"></span>
                  Generando...
                </span>
                <span v-else>📊 Excel</span>
              </button>
              <button @click="imprimirReporte" class="btn btn-secondary">
                🖨️ Imprimir
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Estado Vacío -->
    <div v-else-if="!cargando" class="empty-state">
      <div class="empty-content">
        <h3>Selecciona un evento</h3>
        <p>Elige un evento de la lista para generar reportes y análisis.</p>
      </div>
    </div>

    <!-- Cargando -->
    <div v-if="cargando" class="loading-state">
      <div class="spinner-large"></div>
      <p>Cargando datos del evento...</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'ReporteEvento',
  data() {
    return {
      eventoId: '',
      eventoSeleccionado: null,
      todosLosEventos: [],
      todosLosInvitados: [],
      tipoReporte: 'lista',
      cargando: false,
      exportando: false,
      // Nuevas propiedades para el modal
      mostrarModalExportar: false,
      observacionesPDF: '',
      incluirEstadisticas: true,
      incluirAnalisis: true
    }
  },
  computed: {
    estadisticas() {
      const totalInvitados = this.todosLosInvitados.length
      const confirmados = this.todosLosInvitados.filter(inv => inv.confirmo).length
      const asistieron = this.todosLosInvitados.filter(inv => inv.asistio).length
      const noAsistieron = this.todosLosInvitados.filter(inv => !inv.asistio && inv.confirmo).length
      const noConfirmados = this.todosLosInvitados.filter(inv => !inv.confirmo).length
      const pendientes = noConfirmados

      const porcentajeConfirmados = totalInvitados > 0 ? Math.round((confirmados / totalInvitados) * 100) : 0
      const porcentajeAsistencia = totalInvitados > 0 ? Math.round((asistieron / totalInvitados) * 100) : 0
      const porcentajeNoAsistencia = totalInvitados > 0 ? Math.round((noAsistieron / totalInvitados) * 100) : 0
      const porcentajePendientes = totalInvitados > 0 ? Math.round((pendientes / totalInvitados) * 100) : 0

      const porCaracter = {}
      this.todosLosInvitados.forEach(invitacion => {
        const caracter = invitacion.invitado.caracter || 'Invitado'
        if (!porCaracter[caracter]) {
          porCaracter[caracter] = { total: 0, confirmados: 0, asistieron: 0 }
        }
        porCaracter[caracter].total++
        if (invitacion.confirmo) porCaracter[caracter].confirmados++
        if (invitacion.asistio) porCaracter[caracter].asistieron++
      })

      Object.keys(porCaracter).forEach(caracter => {
        const stats = porCaracter[caracter]
        stats.porcentajeAsistencia = stats.total > 0 ? Math.round((stats.asistieron / stats.total) * 100) : 0
      })

      return {
        totalInvitados,
        confirmados,
        asistieron,
        noAsistieron,
        noConfirmados,
        pendientes,
        porcentajeConfirmados,
        porcentajeAsistencia,
        porcentajeNoAsistencia,
        porcentajePendientes,
        porCaracter
      }
    }
  },
  methods: {
    async cargarTodosLosEventos() {
      try {
        this.cargando = true
        const response = await axios.get('/api/eventos')
        this.todosLosEventos = response.data
      } catch (error) {
        console.error('Error al cargar eventos:', error)
      } finally {
        this.cargando = false
      }
    },

    async cargarEvento() {
      if (!this.eventoId) return
      
      try {
        this.cargando = true
        this.eventoSeleccionado = this.todosLosEventos.find(e => e.id == this.eventoId)
        
        if (this.eventoSeleccionado) {
          await this.cargarTodosLosInvitados()
          if (this.eventoFinalizado(this.eventoSeleccionado)) {
            this.tipoReporte = 'evaluacion'
          }
        }
      } catch (error) {
        console.error('Error al cargar evento:', error)
      } finally {
        this.cargando = false
      }
    },

    async cargarTodosLosInvitados() {
      try {
        const response = await axios.get(`/api/invitaciones/evento/${this.eventoId}`)
        this.todosLosInvitados = response.data
      } catch (error) {
        console.error('Error al cargar invitaciones:', error)
        this.todosLosInvitados = []
      }
    },

    eventoFinalizado(evento) {
      if (!evento.fecha) return false
      const fechaEvento = new Date(evento.fecha)
      const hoy = new Date()
      return fechaEvento < hoy
    },

    // Métodos para el modal y exportación PDF
    abrirModalExportar() {
      this.mostrarModalExportar = true
      this.observacionesPDF = ''
      this.incluirEstadisticas = true
      this.incluirAnalisis = true
    },

    cerrarModal() {
      this.mostrarModalExportar = false
      this.observacionesPDF = ''
    },

    async confirmarExportarPDF() {
      await this.exportarPDF()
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
              <title>Reporte - ${this.eventoSeleccionado.nombre}</title>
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
                .analysis-table {
                  margin: 20px 0;
                  font-size: 11px;
                }
                .analysis-table th {
                  background: #2c3e50;
                  color: white;
                  padding: 8px;
                }
                .analysis-table td {
                  padding: 8px;
                  border: 1px solid #ddd;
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

      const tipoReporteTexto = this.tipoReporte === 'lista' ? 'Lista de Invitados' : 'Evaluación Final'

      return `
        <div class="header">
          <h1>${this.eventoSeleccionado.nombre}</h1>
          <p><strong>Tipo de Reporte:</strong> ${tipoReporteTexto}</p>
          <p><strong>Fecha del evento:</strong> ${this.formatoFecha(this.eventoSeleccionado.fecha)}</p>
          <p><strong>Hora:</strong> ${this.eventoSeleccionado.hora || 'No especificada'} | <strong>Lugar:</strong> ${this.eventoSeleccionado.lugar || 'No especificado'}</p>
          ${this.eventoSeleccionado.descripcion ? `<p><strong>Descripción:</strong> ${this.eventoSeleccionado.descripcion}</p>` : ''}
        </div>
        
        ${this.observacionesPDF ? `
        <div class="section">
          <div class="observaciones">
            <h3>Observaciones</h3>
            <p>${this.observacionesPDF.replace(/\n/g, '<br>')}</p>
          </div>
        </div>
        ` : ''}
        
        ${this.incluirEstadisticas ? `
        <div class="section">
          <h2>Resumen del Evento</h2>
          <div class="stats">
            <div class="stat-item">
              <h3>${this.estadisticas.totalInvitados}</h3>
              <p>Total Invitados</p>
            </div>
            <div class="stat-item">
              <h3>${this.estadisticas.confirmados}</h3>
              <p>Confirmados</p>
            </div>
            <div class="stat-item">
              <h3>${this.estadisticas.asistieron}</h3>
              <p>Asistieron</p>
            </div>
            <div class="stat-item">
              <h3>${this.estadisticas.porcentajeAsistencia}%</h3>
              <p>Tasa Asistencia</p>
            </div>
          </div>
        </div>
        ` : ''}
        
        ${this.incluirAnalisis && Object.keys(this.estadisticas.porCaracter).length > 0 ? `
        <div class="section">
          <h2>Análisis por Tipo de Invitado</h2>
          <table class="table analysis-table">
            <thead>
              <tr>
                <th>Carácter</th>
                <th>Total</th>
                <th>Confirmados</th>
                <th>Asistieron</th>
                <th>Tasa Asistencia</th>
              </tr>
            </thead>
            <tbody>
              ${Object.keys(this.estadisticas.porCaracter).map(caracter => {
                const stats = this.estadisticas.porCaracter[caracter]
                return `
                  <tr>
                    <td><strong>${caracter || 'Invitado'}</strong></td>
                    <td>${stats.total}</td>
                    <td>${stats.confirmados}</td>
                    <td>${stats.asistieron}</td>
                    <td>
                      <span class="badge ${stats.porcentajeAsistencia >= 70 ? 'badge-success' : 'badge-warning'}">
                        ${stats.porcentajeAsistencia}%
                      </span>
                    </td>
                  </tr>
                `
              }).join('')}
            </tbody>
          </table>
        </div>
        ` : ''}
        
        <div class="section">
          <h2>${this.tipoReporte === 'lista' ? 'Lista de Invitados' : 'Detalle de Asistencia'}</h2>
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
              ${this.todosLosInvitados.map(inv => `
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
                    ${inv.asistio && inv.hora_asistencia ? `<br><small>${this.formatoHora(inv.hora_asistencia)}</small>` : ''}
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
        
        <div class="footer">
          <p><strong>Generado el:</strong> ${fechaGeneracion}</p>
          <p>Sistema de Gestión de Eventos</p>
        </div>
      `
    },

    async exportarExcel() {
      try {
        this.exportando = true
        
        // Crear contenido CSV (formato simple compatible con Excel)
        const csvContent = this.generarContenidoExcel()
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
        const link = document.createElement('a')
        const url = URL.createObjectURL(blob)
        
        link.setAttribute('href', url)
        link.setAttribute('download', `reporte-${this.eventoSeleccionado.nombre}-${new Date().toISOString().split('T')[0]}.csv`)
        link.style.visibility = 'hidden'
        
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        
        alert('✅ Archivo Excel descargado exitosamente')
        
      } catch (error) {
        console.error('Error exportando Excel:', error)
        alert('❌ Error al exportar Excel')
      } finally {
        this.exportando = false
      }
    },

    generarContenidoExcel() {
      const headers = ['Nombre', 'Apellido', 'DNI', 'Email', 'Teléfono', 'Carácter', 'Ubicación', 'Confirmado', 'Asistió', 'Hora Asistencia']
      const rows = this.todosLosInvitados.map(inv => [
        `"${inv.invitado.nombre}"`,
        `"${inv.invitado.apellido}"`,
        `"${inv.invitado.dni}"`,
        `"${inv.invitado.correo || ''}"`,
        `"${inv.invitado.telefono || ''}"`,
        `"${inv.invitado.caracter || 'Invitado'}"`,
        `"${inv.ubicacion || ''}"`,
        inv.confirmo ? 'Sí' : 'No',
        inv.asistio ? 'Sí' : 'No',
        inv.asistio ? `"${this.formatoHora(inv.hora_asistencia)}"` : ''
      ])
      
      return [headers.join(','), ...rows.map(row => row.join(','))].join('\n')
    },

    imprimirReporte() {
      window.print()
    },

    irAGestionEventos() {
      this.$router.push('/eventos')
    },

    formatoHora(fechaString) {
      if (!fechaString) return ''
      try {
        return new Date(fechaString).toLocaleTimeString('es-ES', {
          hour: '2-digit',
          minute: '2-digit'
        })
      } catch {
        return ''
      }
    },

    formatoFecha(fechaString) {
      if (!fechaString) return 'Sin fecha'
      try {
        return new Date(fechaString).toLocaleDateString('es-ES', {
          year: 'numeric',
          month: 'long',
          day: 'numeric'
        })
      } catch {
        return 'Fecha inválida'
      }
    },

    formatoFechaCorta(fechaString) {
      if (!fechaString) return ''
      try {
        return new Date(fechaString).toLocaleDateString('es-ES')
      } catch {
        return ''
      }
    }
  },
  mounted() {
    this.cargarTodosLosEventos()
  }
}
</script>

<style scoped>
.page-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  min-height: calc(100vh - 80px);
}

/* Header */
.page-header {
  margin-bottom: 2rem;
  text-align: center;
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

/* Selector Section */
.selector-section {
  margin-bottom: 2rem;
}

.card-minimal {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
}

.card-header {
  padding: 1.5rem 1.5rem 0.5rem 1.5rem;
}

.card-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 0.5rem;
}

.card-subtitle {
  color: #718096;
  font-size: 0.9rem;
  margin: 0;
}

.card-body {
  padding: 0 1.5rem 1.5rem 1.5rem;
}

.form-select-minimal {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 0.9rem;
  transition: border-color 0.2s ease;
}

.form-select-minimal:focus {
  outline: none;
  border-color: #3182ce;
}

/* Content Section */
.content-section {
  margin-top: 2rem;
}

/* Evento Info */
.evento-info {
  margin-bottom: 1.5rem;
}

.evento-header {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
}

.evento-nombre {
  font-size: 1.5rem;
  font-weight: 600;
  color: #1a202c;
  margin-bottom: 1rem;
}

.evento-meta {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.evento-estado {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 500;
}

.estado-finalizado {
  background: #c6f6d5;
  color: #276749;
}

.estado-activo {
  background: #feebc8;
  color: #744210;
}

.evento-fecha,
.evento-lugar {
  color: #718096;
  font-size: 0.9rem;
  display: flex;
  align-items: center;
}

/* Tabs */
.tabs-section {
  margin-bottom: 1.5rem;
}

.tabs-container {
  display: flex;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 0.5rem;
}

.tab-button {
  flex: 1;
  padding: 0.75rem 1rem;
  border: none;
  background: transparent;
  color: #718096;
  font-weight: 500;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab-button.active {
  background: #3182ce;
  color: white;
}

.tab-button.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.tab-button:not(.active):not(.disabled):hover {
  background: #f7fafc;
  color: #4a5568;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-item {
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

/* Metrics Grid */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.metric-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
}

.metric-value {
  font-size: 1.75rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.25rem;
}

.metric-label {
  color: #718096;
  font-size: 0.875rem;
  margin-bottom: 0.25rem;
}

.metric-subtext {
  font-size: 0.75rem;
  color: #a0aec0;
  font-weight: 600;
}

/* Charts */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.chart-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
}

.chart-card h5 {
  margin: 0 0 1rem 0;
  color: #2d3748;
  font-size: 1rem;
  font-weight: 600;
}

.chart-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.chart-item {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.chart-label {
  font-size: 0.875rem;
  color: #4a5568;
  min-width: 80px;
}

.chart-bar-container {
  flex: 1;
  background: #f7fafc;
  border-radius: 4px;
  height: 24px;
  overflow: hidden;
}

.chart-bar {
  height: 100%;
  transition: width 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 0.75rem;
  font-weight: 600;
}

.chart-value {
  font-size: 0.875rem;
  font-weight: 600;
  color: #4a5568;
  min-width: 40px;
  text-align: right;
}

/* Table Section */
.table-section {
  margin-bottom: 2rem;
}

.table-container {
  overflow-x: auto;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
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

.data-table.compact th,
.data-table.compact td {
  padding: 0.75rem;
  font-size: 0.875rem;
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

.status-badge {
  padding: 0.375rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
  display: inline-block;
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

.time-text {
  font-size: 0.75rem;
  color: #718096;
  margin-top: 0.25rem;
}

/* Analysis Section */
.analysis-section {
  margin-bottom: 2rem;
}

.analysis-section h5 {
  margin: 0 0 1rem 0;
  color: #2d3748;
  font-size: 1rem;
  font-weight: 600;
}

/* Actions Section */
.actions-section {
  margin-top: 2rem;
}

.actions-header {
  text-align: center;
  margin-bottom: 1.5rem;
}

.actions-header h4 {
  margin: 0 0 0.5rem 0;
  color: #2d3748;
  font-size: 1.25rem;
  font-weight: 600;
}

.actions-header p {
  color: #718096;
  margin: 0;
}

.actions-grid {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

/* Buttons */
.btn {
  padding: 0.75rem 1.5rem;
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

.btn-success {
  background: #38a169;
  color: white;
  border-color: #38a169;
}

.btn-success:hover {
  background: #2f855a;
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

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

/* Empty State */
.empty-state {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 3rem 2rem;
  text-align: center;
}

.empty-content h3 {
  color: #2d3748;
  margin-bottom: 0.5rem;
}

.empty-content p {
  color: #718096;
  margin-bottom: 1.5rem;
}

/* Loading State */
.loading-state {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 3rem 2rem;
  text-align: center;
}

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
.text-danger { color: #e53e3e; }

/* Background Colors */
.bg-success { background-color: #38a169; }
.bg-warning { background-color: #d69e2e; }
.bg-info { background-color: #3182ce; }
.bg-danger { background-color: #e53e3e; }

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
  
  .evento-meta {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .tabs-container {
    flex-direction: column;
  }
  
  .stats-grid,
  .metrics-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    flex-direction: column;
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
  .stats-grid,
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-item {
    flex-direction: column;
    align-items: stretch;
    gap: 0.5rem;
  }
  
  .chart-label {
    min-width: auto;
  }
}

/* Print Styles */
@media print {
  .page-header,
  .selector-section,
  .tabs-section,
  .actions-section {
    display: none !important;
  }
  
  .page-container {
    padding: 0;
    margin: 0;
  }
  
  .card-minimal {
    border: none !important;
    box-shadow: none !important;
  }
  
  .data-table {
    border: 1px solid #000 !important;
  }
  
  .data-table th {
    background: #f0f0f0 !important;
    color: #000 !important;
  }
}
</style>