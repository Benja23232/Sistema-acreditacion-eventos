<template>
  <div class="acreditar-asistencia">
    <!-- Header -->
    <div class="header">
      <h1>🎫 Control de Acceso - Recepción</h1>
      <p class="page-subtitle" v-if="eventoDesdeUrl">
        Acreditando para: <strong>{{ eventoDesdeUrl.nombre }}</strong>
      </p>
      <p class="page-subtitle" v-else>
        Sistema de verificación de invitados
      </p>
    </div>

    <!-- Selector de Evento (SOLO SI NO HAY EVENTO EN URL) -->
    <div class="selector-evento" v-if="!eventoDesdeUrl">
      <div class="card">
        <div class="card-body">
          <h3>📅 Seleccionar Evento</h3>
          <p class="text-muted">Selecciona el evento para tomar asistencia</p>
          
          <select v-model="eventoId" @change="cargarEvento" class="form-select">
            <option value="">-- Seleccionar evento --</option>
            <option v-for="evento in todosLosEventos" :key="evento.id" :value="evento.id">
              {{ evento.nombre }} - {{ formatoFecha(evento.fecha) }}
            </option>
          </select>

          <div v-if="todosLosEventos.length === 0 && !cargando" class="no-events">
            <p>❌ No hay eventos creados</p>
            <button @click="irAGestionEventos" class="btn btn-primary">
              📅 Crear Primer Evento
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Mostrar evento automático si viene de URL -->
    <div v-if="eventoDesdeUrl" class="evento-automatico" style="display:none;">
      <div class="info-box">
        <h4>🎯 Evento Seleccionado Automáticamente</h4>
        <p><strong>{{ eventoDesdeUrl.nombre }}</strong></p>
        <p>📅 {{ formatoFecha(eventoDesdeUrl.fecha) }} - 🕒 {{ eventoDesdeUrl.hora }}</p>
        <p v-if="eventoDesdeUrl.lugar">📍 {{ eventoDesdeUrl.lugar }}</p>
        <router-link :to="`/eventos/${eventoDesdeUrl.id}`" class="btn btn-outline-primary btn-sm mt-2">
          ← Volver al Evento
        </router-link>
      </div>
    </div>

    <!-- Panel de Acreditación -->
    <div v-if="eventoSeleccionado" class="panel-acreditacion">
      
      <!-- Información del Evento -->
      <div class="evento-header">
        <h2>🎯 {{ eventoSeleccionado.nombre }}</h2>
        <div class="evento-detalles">
          <span>📅 {{ formatoFecha(eventoSeleccionado.fecha) }}</span>
          <span>👥 {{ todosLosInvitados.length }} invitados</span>
          <span v-if="modoBusqueda" class="text-primary">
            🔍 Modo búsqueda activo
          </span>
        </div>
      </div>

      <!-- Búsqueda Rápida por DNI -->
      <div class="busqueda-rapida">
        <div class="card">
          <div class="card-body">
            <h4>🔍 Búsqueda Rápida por DNI</h4>
            <div class="input-group">
              <input 
                v-model="dniBusqueda" 
                placeholder="Ingresar DNI para búsqueda rápida..."
                @keyup.enter="buscarInvitadoRapido"
                ref="dniInput"
                class="form-control"
                :disabled="acreditando"
              >
              <button @click="buscarInvitadoRapido" class="btn btn-primary" :disabled="!dniBusqueda || acreditando">
                🔍 Buscar
              </button>
              <button 
                v-if="modoBusqueda" 
                @click="limpiarBusqueda" 
                class="btn btn-outline-secondary"
              >
                ↩️ Volver a lista completa
              </button>
            </div>
            <small class="text-muted">Presiona Enter para buscar automáticamente</small>
          </div>
        </div>
      </div>

      <!-- Debug de Estructura -->
      <div v-if="todosLosInvitados.length > 0" class="debug-estructura alert alert-info" style="display:none;">
        <h6>🔍 Estructura de Datos Disponible</h6>
        <p><strong>Campos en la primera invitación:</strong></p>
        <div class="small">
          <code>{{ JSON.stringify(Object.keys(todosLosInvitados[0])) }}</code>
        </div>
        <div class="debug-actions mt-2">
          <button @click="verDatosCompletos" class="btn btn-sm btn-outline-info">
            Ver datos completos en consola
          </button>
          <button @click="verEstructuraCompleta" class="btn btn-sm btn-outline-warning">
            🐛 Ver estructura completa
          </button>
          <button @click="probarEndpoint" class="btn btn-sm btn-outline-danger">
            🔧 Probar endpoint
          </button>
        </div>
      </div>

      <!-- Resultado de Búsqueda Destacado -->
      <div v-if="modoBusqueda && invitadoBuscado" class="resultado-busqueda-destacado">
        <div class="card border-primary shadow">
          <div class="card-header bg-primary text-white">
            <h5 class="mb-0">🎯 Invitado Encontrado</h5>
          </div>
          <div class="card-body">
            <div class="row">
              <!-- Información Personal -->
              <div class="col-md-6">
                <h4 class="text-primary">{{ invitadoBuscado.invitado.nombre }} {{ invitadoBuscado.invitado.apellido }}</h4>
                <div class="invitado-info-detallada">
                  <p><strong>📋 DNI:</strong> {{ invitadoBuscado.invitado.dni }}</p>
                  <p><strong>📧 Email:</strong> {{ invitadoBuscado.invitado.correo || 'No especificado' }}</p>
                  <p><strong>📞 Teléfono:</strong> {{ invitadoBuscado.invitado.telefono || 'No especificado' }}</p>
                  <p><strong>🎭 Carácter:</strong> {{ invitadoBuscado.invitado.caracter || 'Invitado' }}</p>
                  <p><strong>👤 ID Invitado:</strong> {{ invitadoBuscado.invitado.id }}</p>
                </div>
              </div>
              
              <!-- Información de Invitación -->
              <div class="col-md-6">
                <div class="invitacion-info">
                  <p><strong>📝 ID Invitación:</strong> {{ invitadoBuscado.id }}</p>
                  <p><strong>📍 Ubicación:</strong> {{ invitadoBuscado.ubicacion || 'No asignada' }}</p>
                  <p><strong>🕒 Hora Asistencia:</strong> 
                    {{ invitadoBuscado.hora_asistencia ? formatoHora(invitadoBuscado.hora_asistencia) : 'No registrada' }}
                  </p>
                </div>
                
                <div class="estados-destacados mt-3">
                  <span class="badge me-2 mb-2" :class="invitadoBuscado.confirmo ? 'bg-success' : 'bg-warning'">
                    {{ invitadoBuscado.confirmo ? '✅ Confirmado' : '⏳ Pendiente' }}
                  </span>
                  <span class="badge mb-2" :class="invitadoBuscado.asistio ? 'bg-info' : 'bg-secondary'">
                    {{ invitadoBuscado.asistio ? '🎉 Ya asistió' : '👋 Por acreditar' }}
                  </span>
                </div>
                
                <div class="acciones-destacadas text-center mt-4">
                  <div v-if="!invitadoBuscado.asistio">
                    <button 
                      @click="acreditarInvitado(invitadoBuscado)"
                      class="btn btn-success btn-lg w-100 mb-2"
                      :disabled="acreditando"
                    >
                      <span v-if="acreditando">
                        <span class="spinner-border spinner-border-sm me-2"></span>
                        Acreditando...
                      </span>
                      <span v-else>
                        ✅ Acreditar Asistencia
                      </span>
                    </button>
                    
                    <div v-if="!invitadoBuscado.confirmo" class="alert alert-warning">
                      <small>⚠️ Este invitado no había confirmado asistencia</small>
                    </div>
                  </div>
                  
                  <div v-else class="text-success">
                    <div class="fs-1 mb-2">✅</div>
                    <p><strong>Asistencia registrada</strong></p>
                    <small>{{ formatoHora(invitadoBuscado.hora_asistencia) }}</small>
                    <button @click="limpiarBusqueda" class="btn btn-outline-success btn-sm mt-2">
                      🔄 Buscar siguiente
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Mensaje de no encontrado -->
      <div v-if="modoBusqueda && !invitadoBuscado && dniBusqueda" class="alert alert-warning">
        <h5>❌ Invitado no encontrado</h5>
        <p>No se encontró ningún invitado con DNI: <strong>{{ dniBusqueda }}</strong> en este evento</p>
        <button @click="limpiarBusqueda" class="btn btn-outline-warning">
          ↩️ Volver a lista completa
        </button>
      </div>

      <!-- Lista Completa de Invitados -->
      <div v-if="!modoBusqueda" class="lista-completa">
        
        <!-- Filtros y Controles -->
        <div class="filtros-controles">
          <div class="row">
            <div class="col-md-8">
              <div class="btn-group" role="group">
                <button 
                  @click="filtroEstado = ''" 
                  class="btn" 
                  :class="filtroEstado === '' ? 'btn-primary' : 'btn-outline-primary'"
                >
                  Todos ({{ todosLosInvitados.length }})
                </button>
                <button 
                  @click="filtroEstado = 'pendiente'" 
                  class="btn" 
                  :class="filtroEstado === 'pendiente' ? 'btn-warning' : 'btn-outline-warning'"
                >
                  Por Acreditar ({{ invitadosPendientes.length }})
                </button>
                <button 
                  @click="filtroEstado = 'asistio'" 
                  class="btn" 
                  :class="filtroEstado === 'asistio' ? 'btn-success' : 'btn-outline-success'"
                >
                  Presentes ({{ invitadosPresentes.length }})
                </button>
              </div>
            </div>
            <div class="col-md-4 text-end">
              <button @click="mostrarTodosCampos = !mostrarTodosCampos" class="btn btn-outline-info btn-sm">
                {{ mostrarTodosCampos ? '👁️ Ocultar campos' : '👁️ Mostrar todos los campos' }}
              </button>
            </div>
          </div>
        </div>

        <!-- Lista de invitados -->
        <div class="lista-invitados mt-4">
          <div class="card">
            <div class="card-body">
              <h5>👥 Lista Completa de Invitados</h5>
              <p class="text-muted">Mostrando {{ invitadosFiltrados.length }} de {{ todosLosInvitados.length }} invitados</p>
              
              <div v-if="invitadosFiltrados.length" class="table-responsive">
                <table class="table table-hover table-sm">
                  <thead class="table-light">
                    <tr>
                      <!-- Campos Básicos (siempre visibles) -->
                      <th>Nombre Completo</th>
                      <th>DNI</th>
                      <th>Carácter</th>
                      <th>Confirmación</th>
                      <th>Asistencia</th>
                      <th>Acciones</th>
                      
                      <!-- Campos Extras (condicionales) -->
                      <th v-if="mostrarTodosCampos">Email</th>
                      <th v-if="mostrarTodosCampos">Teléfono</th>
                      <th v-if="mostrarTodosCampos">Ubicación</th>
                      <th v-if="mostrarTodosCampos">ID Invitado</th>
                      <th v-if="mostrarTodosCampos">ID Invitación</th>
                      <th v-if="mostrarTodosCampos">Hora Asistencia</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr 
                      v-for="invitacion in invitadosFiltrados" 
                      :key="invitacion.id"
                      :class="{ 
                        'table-success': invitacion.asistio,
                        'table-warning': !invitacion.confirmo && !invitacion.asistio
                      }"
                    >
                      <!-- Campos Básicos -->
                      <td>
                        <strong>{{ invitacion.invitado.nombre }} {{ invitacion.invitado.apellido }}</strong>
                      </td>
                      <td>
                        <code>{{ invitacion.invitado.dni }}</code>
                      </td>
                      <td>
                        <span class="badge bg-secondary">{{ invitacion.invitado.caracter || 'Invitado' }}</span>
                      </td>
                      <td>
                        <span class="badge" :class="invitacion.confirmo ? 'bg-success' : 'bg-warning'">
                          {{ invitacion.confirmo ? '✅' : '⏳' }}
                        </span>
                      </td>
                      <td>
                        <span class="badge" :class="invitacion.asistio ? 'bg-info' : 'bg-secondary'">
                          {{ invitacion.asistio ? '🎉' : '👋' }}
                        </span>
                        <div v-if="invitacion.asistio" class="small text-muted">
                          {{ formatoHora(invitacion.hora_asistencia) }}
                        </div>
                      </td>
                      <td>
                        <button 
                          v-if="!invitacion.asistio"
                          @click="acreditarInvitado(invitacion)"
                          class="btn btn-success btn-sm"
                          :disabled="acreditando"
                          title="Acreditar asistencia"
                        >
                          ✅ Acreditar
                        </button>
                        <span v-else class="text-success">
                          ✅
                        </span>
                      </td>
                      
                      <!-- Campos Extras -->
                      <td v-if="mostrarTodosCampos" class="small">
                        {{ invitacion.invitado.correo || '-' }}
                      </td>
                      <td v-if="mostrarTodosCampos" class="small">
                        {{ invitacion.invitado.telefono || '-' }}
                      </td>
                      <td v-if="mostrarTodosCampos" class="small">
                        {{ invitacion.ubicacion || '-' }}
                      </td>
                      <td v-if="mostrarTodosCampos" class="small text-muted">
                        <code>{{ invitacion.invitado.id }}</code>
                      </td>
                      <td v-if="mostrarTodosCampos" class="small text-muted">
                        <code>{{ invitacion.id }}</code>
                      </td>
                      <td v-if="mostrarTodosCampos" class="small text-muted">
                        {{ invitacion.hora_asistencia ? formatoHora(invitacion.hora_asistencia) : '-' }}
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
              
              <div v-else class="text-center py-4">
                <p class="text-muted">No hay invitados que coincidan con el filtro</p>
                <button @click="cargarTodosLosInvitados" class="btn btn-primary btn-sm">
                  🔄 Recargar
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Estadísticas -->
      <div class="row mt-4">
        <div class="col-md-3">
          <div class="card text-center">
            <div class="card-body">
              <h3>{{ todosLosInvitados.length }}</h3>
              <p class="text-muted">Total Invitados</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card text-center">
            <div class="card-body">
              <h3 class="text-success">{{ invitadosConfirmados.length }}</h3>
              <p class="text-muted">Confirmados</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card text-center">
            <div class="card-body">
              <h3 class="text-info">{{ invitadosPresentes.length }}</h3>
              <p class="text-muted">Presentes</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card text-center">
            <div class="card-body">
              <h3 :class="porcentajeAsistencia >= 50 ? 'text-success' : 'text-warning'">
                {{ porcentajeAsistencia }}%
              </h3>
              <p class="text-muted">Asistencia</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Asistencias Recientes (calculadas localmente) -->
      <div class="asistencias-recientes mt-4">
        <div class="card">
          <div class="card-body">
            <h5>📋 Últimas Asistencias Registradas</h5>
            <div v-if="asistenciasRecientes.length" class="list-group">
              <div 
                v-for="asistencia in asistenciasRecientes" 
                :key="asistencia.id"
                class="list-group-item"
              >
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <strong>{{ asistencia.invitado.nombre }} {{ asistencia.invitado.apellido }}</strong>
                    <small class="text-muted ms-2">DNI: {{ asistencia.invitado.dni }}</small>
                    <small class="text-muted ms-2">• {{ asistencia.invitado.caracter }}</small>
                  </div>
                  <span class="text-muted">{{ formatoHora(asistencia.hora_asistencia) }}</span>
                </div>
              </div>
            </div>
            <p v-else class="text-muted text-center mt-3">No hay asistencias registradas aún</p>
          </div>
        </div>
      </div>

      <!-- Botones de Control -->
      <div class="controles mt-4 text-center">
        <button @click="cambiarEvento" class="btn btn-warning me-2">
          🔄 Cambiar Evento
        </button>
        <button @click="limpiarBusqueda" class="btn btn-secondary" v-if="modoBusqueda">
          🧹 Limpiar Búsqueda
        </button>
        <router-link v-if="eventoDesdeUrl" :to="`/eventos/${eventoDesdeUrl.id}`" class="btn btn-outline-primary">
          ← Volver al Evento
        </router-link>
      </div>
    </div>

    <!-- Cargando -->
    <div v-if="cargando" class="text-center mt-4">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Cargando...</span>
      </div>
      <p class="mt-2">Cargando...</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AcreditarAsistencia',
  data() {
    return {
      eventoId: '',
      eventoSeleccionado: null,
      todosLosEventos: [],
      todosLosInvitados: [],
      dniBusqueda: '',
      invitadoBuscado: null,
      asistenciasRecientes: [],
      cargando: false,
      acreditando: false,
      filtroEstado: '',
      modoBusqueda: false,
      mostrarTodosCampos: false,
      eventoDesdeUrl: null
    }
  },
  computed: {
    invitadosFiltrados() {
      let invitaciones = this.todosLosInvitados
      
      if (this.filtroEstado === 'pendiente') {
        return invitaciones.filter(inv => !inv.asistio)
      } else if (this.filtroEstado === 'asistio') {
        return invitaciones.filter(inv => inv.asistio)
      }
      
      return invitaciones
    },
    
    invitadosPendientes() {
      return this.todosLosInvitados.filter(inv => !inv.asistio)
    },
    
    invitadosPresentes() {
      return this.todosLosInvitados.filter(inv => inv.asistio)
    },
    
    invitadosConfirmados() {
      return this.todosLosInvitados.filter(inv => inv.confirmo)
    },
    
    porcentajeAsistencia() {
      if (this.todosLosInvitados.length === 0) return 0
      return Math.round((this.invitadosPresentes.length / this.todosLosInvitados.length) * 100)
    }
  },
  methods: {
    procesarParametrosUrl() {
      // Obtener parámetros de la URL
      const urlParams = new URLSearchParams(window.location.search);
      const eventoId = urlParams.get('evento');
      
      if (eventoId) {
        console.log('🎯 Evento detectado en URL para acreditación:', eventoId);
        this.eventoId = eventoId;
      }
    },

    async cargarTodosLosEventos() {
      try {
        this.cargando = true
        const response = await axios.get('/api/eventos')
        this.todosLosEventos = response.data
        console.log('✅ Eventos cargados:', this.todosLosEventos.length)
        
        // Si hay evento en URL, cargarlo automáticamente
        if (this.eventoId) {
          await this.cargarEvento();
        }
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
          // Si el evento viene de URL, guardarlo en eventoDesdeUrl
          const urlParams = new URLSearchParams(window.location.search);
          const eventoIdUrl = urlParams.get('evento');
          if (eventoIdUrl && eventoIdUrl == this.eventoId) {
            this.eventoDesdeUrl = this.eventoSeleccionado;
          }
          
          await this.cargarTodosLosInvitados()
          await this.cargarAsistenciasRecientes()
          this.$nextTick(() => this.$refs.dniInput?.focus())
        }
      } catch (error) {
        console.error('Error al cargar evento:', error)
      } finally {
        this.cargando = false
      }
    },

    async cargarTodosLosInvitados() {
      try {
        console.log('🔄 Cargando invitaciones del evento...')
        
        const response = await axios.get(`/api/invitaciones/evento/${this.eventoId}`)
        this.todosLosInvitados = response.data
        
        console.log('✅ Invitaciones cargadas:', this.todosLosInvitados.length)
        if (this.todosLosInvitados.length > 0) {
          console.log('📋 Estructura de la primera invitación:', this.todosLosInvitados[0])
        }
        
      } catch (error) {
        console.error('❌ Error al cargar invitaciones:', error)
        this.todosLosInvitados = []
      }
    },

    async cargarAsistenciasRecientes() {
      try {
        this.asistenciasRecientes = this.todosLosInvitados
          .filter(inv => inv.asistio && inv.hora_asistencia)
          .sort((a, b) => new Date(b.hora_asistencia) - new Date(a.hora_asistencia))
          .slice(0, 10)
        
        console.log('✅ Asistencias recientes calculadas:', this.asistenciasRecientes.length)
        
      } catch (error) {
        console.error('Error al cargar asistencias recientes:', error)
        this.asistenciasRecientes = []
      }
    },

    async buscarInvitadoRapido() {
      if (!this.dniBusqueda.trim()) return

      this.invitadoBuscado = null
      this.modoBusqueda = true

      const invitacionEncontrada = this.todosLosInvitados.find(
        inv => inv.invitado.dni === this.dniBusqueda
      )

      if (invitacionEncontrada) {
        this.invitadoBuscado = invitacionEncontrada
        console.log('✅ Invitado encontrado en lista:', this.invitadoBuscado)
      } else {
        console.log('❌ Invitado no encontrado en el evento:', this.dniBusqueda)
      }

      this.dniBusqueda = ''
    },

    async acreditarInvitado(invitacion) {
      try {
        this.acreditando = true
        
        console.log('📋 Datos de invitación:', invitacion)
        console.log('🆔 ID de invitación:', invitacion.id)
        
        // 🔄 INTENTAR DIFERENTES ENDPOINTS
        let endpoint = ''
        let payload = {}
        
        // Opción 1: Endpoint de actualización completa
        endpoint = `/api/invitaciones/${invitacion.id}`
        payload = {
          asistio: true,
          hora_asistencia: new Date().toISOString()
        }
        
        console.log('🔗 Intentando endpoint:', endpoint)
        console.log('📦 Payload:', payload)
        
        const response = await axios.put(endpoint, payload)
        console.log('✅ Respuesta del servidor:', response.data)
        
        // Actualizar localmente
        invitacion.asistio = true
        invitacion.hora_asistencia = new Date().toISOString()
        
        console.log('✅ Asistencia acreditada:', invitacion.invitado.nombre)
        
        // Actualizar lista de asistencias recientes
        await this.cargarAsistenciasRecientes()
        
        // Limpiar búsqueda después de acreditar
        if (this.modoBusqueda) {
          setTimeout(() => {
            this.limpiarBusqueda()
          }, 2000)
        }
        
      } catch (error) {
        console.error('❌ Error completo al acreditar asistencia:', error)
        
        let mensajeError = 'Error al acreditar asistencia'
        
        if (error.response) {
          console.log('📡 Respuesta de error:', error.response)
          console.log('📊 Status:', error.response.status)
          console.log('📦 Data:', error.response.data)
          
          mensajeError = `Error ${error.response.status}: ${error.response.data?.message || 'Error del servidor'}`
        } else if (error.request) {
          console.log('🌐 Error de red:', error.request)
          mensajeError = 'Error de conexión con el servidor'
        } else {
          console.log('⚙️ Error de configuración:', error.message)
          mensajeError = error.message
        }
        
        alert(`❌ ${mensajeError}`)
      } finally {
        this.acreditando = false
      }
    },

    verDatosCompletos() {
      if (this.todosLosInvitados.length > 0) {
        console.log('🔍 Datos completos de la primera invitación:', this.todosLosInvitados[0])
        alert('Datos completos mostrados en la consola del navegador (F12)')
      }
    },

    verEstructuraCompleta() {
      if (this.todosLosInvitados.length > 0) {
        console.log('🔍 Estructura completa de datos:')
        console.log('📋 Todos los invitados:', this.todosLosInvitados)
        console.log('📝 Primera invitación:', this.todosLosInvitados[0])
        console.log('👤 Datos del invitado:', this.todosLosInvitados[0].invitado)
        console.log('🎯 Campos disponibles en invitación:', Object.keys(this.todosLosInvitados[0]))
        console.log('👤 Campos disponibles en invitado:', Object.keys(this.todosLosInvitados[0].invitado))
        
        alert('Estructura de datos mostrada en consola (F12)')
      }
    },

    async probarEndpoint() {
      if (!this.todosLosInvitados.length) {
        alert('No hay invitados para probar')
        return
      }
      
      const primeraInvitacion = this.todosLosInvitados[0]
      console.log('🧪 Probando endpoints para invitación:', primeraInvitacion.id)
      
      // Probar diferentes endpoints
      const endpoints = [
        {
          url: `/api/invitaciones/${primeraInvitacion.id}`,
          method: 'PUT',
          data: { asistio: true, hora_asistencia: new Date().toISOString() }
        },
        {
          url: `/api/asistencia/${primeraInvitacion.id}`,
          method: 'PUT',
          data: { asistio: true }
        },
        {
          url: `/api/invitaciones/${primeraInvitacion.id}/asistencia`,
          method: 'POST',
          data: { hora_asistencia: new Date().toISOString() }
        }
      ]
      
      for (let endpoint of endpoints) {
        try {
          console.log(`🔗 Probando: ${endpoint.method} ${endpoint.url}`)
          const response = await axios({
            method: endpoint.method,
            url: endpoint.url,
            data: endpoint.data
          })
          console.log(`✅ ${endpoint.method} ${endpoint.url} FUNCIONA:`, response.data)
          alert(`✅ Endpoint funciona: ${endpoint.method} ${endpoint.url}`)
          return
        } catch (error) {
          console.log(`❌ ${endpoint.method} ${endpoint.url} falló:`, error.response?.status)
        }
      }
      
      alert('❌ Ningún endpoint funcionó. Revisa la consola.')
    },

    limpiarBusqueda() {
      this.dniBusqueda = ''
      this.invitadoBuscado = null
      this.modoBusqueda = false
      this.$nextTick(() => this.$refs.dniInput?.focus())
    },

    cambiarEvento() {
      this.eventoSeleccionado = null
      this.eventoId = ''
      this.todosLosInvitados = []
      this.asistenciasRecientes = []
      this.dniBusqueda = ''
      this.invitadoBuscado = null
      this.filtroEstado = ''
      this.modoBusqueda = false
      this.mostrarTodosCampos = false
      this.eventoDesdeUrl = null
    },

    irAGestionEventos() {
      this.$router.push('/eventos')
    },

    formatoHora(fechaString) {
      if (!fechaString) return ''
      return new Date(fechaString).toLocaleTimeString('es-ES', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      })
    },

    formatoFecha(fechaString) {
      if (!fechaString) return 'Sin fecha'
      return new Date(fechaString).toLocaleDateString('es-ES')
    }
  },
  mounted() {
    this.procesarParametrosUrl();
    this.cargarTodosLosEventos()
  }
}
</script>

<style scoped>
.acreditar-asistencia {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
  background: #f8f9fa;
  min-height: 100vh;
}

.header {
  text-align: center;
  margin-bottom: 30px;
  padding: 20px;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header h1 {
  margin: 0;
  color: #2c3e50;
  font-size: 2rem;
}

.page-subtitle {
  color: #6c757d;
  font-size: 1.1rem;
  margin: 10px 0 0 0;
}

/* Cards generales */
.card {
  border: none;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 20px;
  background: white;
}

.card-body {
  padding: 1.5rem;
}

.card-header {
  background: #2c3e50;
  color: white;
  border-radius: 10px 10px 0 0 !important;
  padding: 1rem 1.5rem;
  font-weight: 600;
}

/* Selector de evento */
.selector-evento {
  margin-bottom: 25px;
}

.selector-evento h3 {
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.text-muted {
  color: #6c757d !important;
  font-size: 0.9rem;
}

.form-select {
  border-radius: 8px;
  border: 1px solid #ddd;
  padding: 10px;
  margin-top: 10px;
}

/* Evento automático */
.evento-automatico {
  margin-bottom: 25px;
}

.info-box {
  background: linear-gradient(135deg, #e8f4fd, #d1ecf1);
  border: 2px solid #3498db;
  border-radius: 10px;
  padding: 20px;
  margin: 15px 0;
  text-align: center;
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

/* Panel de acreditación */
.panel-acreditacion {
  background: white;
  padding: 25px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.evento-header {
  background: #e9ecef;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  text-align: center;
}

.evento-header h2 {
  margin: 0 0 10px 0;
  color: #2c3e50;
}

.evento-detalles {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.evento-detalles span {
  background: white;
  padding: 5px 12px;
  border-radius: 15px;
  font-size: 0.9rem;
}

/* Búsqueda rápida */
.busqueda-rapida {
  margin-bottom: 20px;
}

.busqueda-rapida h4 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.input-group {
  gap: 10px;
  margin-bottom: 0.5rem;
}

.form-control {
  border-radius: 8px;
  border: 1px solid #ddd;
  padding: 10px;
}

.btn {
  border-radius: 8px;
  padding: 10px 20px;
  font-weight: 500;
  border: none;
  transition: all 0.2s ease;
}

.btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0,0,0,0.2);
}

.btn-primary {
  background: #007bff;
}

.btn-success {
  background: #28a745;
}

.btn-warning {
  background: #ffc107;
  color: #212529;
}

.btn-outline-secondary {
  border: 1px solid #6c757d;
  color: #6c757d;
  background: transparent;
}

.btn-outline-secondary:hover {
  background: #6c757d;
  color: white;
}

/* Resultado de búsqueda */
.resultado-busqueda-destacado {
  margin-bottom: 20px;
}

.border-primary {
  border: 2px solid #007bff !important;
}

.bg-primary {
  background: #007bff !important;
}

/* Invitado info */
.invitado-info-detallada p,
.invitacion-info p {
  margin-bottom: 0.5rem;
  font-size: 0.95rem;
}

.estados-destacados {
  margin-top: 15px;
}

.badge {
  border-radius: 6px;
  padding: 6px 10px;
  font-size: 0.8rem;
  font-weight: 500;
}

.bg-success { background: #28a745 !important; }
.bg-warning { background: #ffc107 !important; color: #212529; }
.bg-info { background: #17a2b8 !important; }
.bg-secondary { background: #6c757d !important; }

/* Acciones destacadas */
.acciones-destacadas .btn-lg {
  padding: 12px 24px;
  font-size: 1.1rem;
}

/* Filtros y controles */
.filtros-controles {
  margin-bottom: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.btn-group .btn {
  margin: 2px;
}

/* Tabla */
.table-responsive {
  max-height: 500px;
  overflow-y: auto;
  border-radius: 8px;
}

.table {
  margin: 0 auto;
  width:100%;
  border-collapse: separate;
  border-spacing: 0;
}

.table thead th {
  background: #2c3e50;
  color: white;
  border: none;
  padding: 12px 8px;
  font-weight: 600;
  position: sticky;
  top: 0;
}

.table tbody td {
  padding: 10px 8px;
  vertical-align: middle;
  border-bottom: 1px solid #dee2e6;
}

.table-hover tbody tr:hover {
  background-color: rgba(0,123,255,0.05);
}

.table-sm th,
.table-sm td {
  padding: 0.5rem;
  font-size: 0.875rem;
}

/* Estados de la tabla */
.table-success {
  background-color: rgba(40, 167, 69, 0.05) !important;
}

.table-warning {
  background-color: rgba(255, 193, 7, 0.05) !important;
}

/* Estadísticas */
.row .card {
  border: none;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  text-align: center;
  transition: transform 0.2s ease;
}

.row .card:hover {
  transform: translateY(-2px);
}

.row .card-body {
  padding: 1.5rem;
}

.row .card-body h3 {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
}

/* Asistencias recientes */
.asistencias-recientes {
  margin-top: 20px;
}

.asistencias-recientes h5 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.list-group-item {
  border: none;
  border-bottom: 1px solid #e9ecef;
  padding: 12px 15px;
}

.list-group-item:hover {
  background-color: #f8f9fa;
}

/* Controles */
.controles {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 25px;
}

/* Alertas */
.alert {
  border: none;
  border-radius: 8px;
  padding: 1rem 1.25rem;
  margin-bottom: 1rem;
}

.alert-info {
  background: #d1ecf1;
  color: #0c5460;
  border-left: 4px solid #17a2b8;
}

.alert-warning {
  background: #fff3cd;
  color: #856404;
  border-left: 4px solid #ffc107;
}

/* Spinner */
.spinner-border {
  width: 1rem;
  height: 1rem;
  border-width: 0.15em;
}

/* Debug */
.debug-estructura {
  margin-bottom: 20px;
}

.small {
  font-size: 0.875rem;
}

code {
  background: #f8f9fa;
  padding: 2px 4px;
  border-radius: 4px;
  font-size: 0.8rem;
}

/* Responsive */
@media (max-width: 1200px) {
  .table-responsive {
    font-size: 0.85rem;
  }
}

@media (max-width: 768px) {
  .acreditar-asistencia {
    padding: 15px;
  }
  
  .evento-detalles {
    flex-direction: column;
    gap: 10px;
    align-items: center;
  }
  
  .busqueda-rapida .input-group {
    flex-direction: column;
  }
  
  .filtros-controles .btn-group {
    flex-direction: column;
    width: 100%;
  }
  
  .controles {
    flex-direction: column;
    align-items: center;
  }
  
  .table-responsive {
    font-size: 0.8rem;
  }
  
  .panel-acreditacion {
    padding: 15px;
  }
  
  .header h1 {
    font-size: 1.5rem;
  }
}

@media (max-width: 576px) {
  .card-body {
    padding: 1rem;
  }
  
  .table-responsive {
    font-size: 0.75rem;
  }
  
  .btn {
    width: 100%;
    margin-bottom: 5px;
  }
  
  .evento-header h2 {
    font-size: 1.3rem;
  }
}

/* Scrollbar personalizado para tablas */
.table-responsive::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.table-responsive::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.table-responsive::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.table-responsive::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* Focus states */
.form-control:focus,
.form-select:focus {
  border-color: #007bff;
  box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
}

/* Disabled states */
.btn:disabled,
.form-control:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

.btn:disabled:hover {
  box-shadow: none !important;
}
</style>