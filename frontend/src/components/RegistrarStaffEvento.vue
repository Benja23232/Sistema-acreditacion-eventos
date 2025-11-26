<template>
  <div class="registrar-staff-container">
    <div class="header">
      <h1>Registrar Staff en Evento</h1>
      <p>Asigna personal existente a eventos con funciones específicas</p>
    </div>

    <!-- 1. Selección de Evento -->
    <div class="section">
      <h2>1. Seleccionar Evento</h2>
      <div class="form-group">
        <label>Evento:</label>
        <select v-model="eventoSeleccionado" @change="cargarDatosEvento" class="select-field">
          <option value="">Selecciona un evento</option>
          <option v-for="evento in eventosActivos" :key="evento.id" :value="evento.id">
            {{ evento.nombre }} - {{ formatFecha(evento.fecha) }}
          </option>
        </select>
      </div>
    </div>

    <!-- Información del Evento Seleccionado -->
    <div v-if="eventoInfo" class="evento-info-card">
      <h3>Evento Seleccionado</h3>
      <div class="info-grid">
        <div><strong>Nombre:</strong> {{ eventoInfo.nombre }}</div>
        <div><strong>Fecha:</strong> {{ formatFecha(eventoInfo.fecha) }}</div>
        <div><strong>Hora:</strong> {{ eventoInfo.hora }}</div>
        <div><strong>Sede:</strong> {{ eventoInfo.sede.nombre }}</div>
      </div>
    </div>

    <!-- 2. Selección de Staff Existente -->
    <div v-if="eventoSeleccionado" class="section">
      <h2>2. Seleccionar Staff</h2>
      <div class="form-group">
        <label>Personal:</label>
        <select v-model="staffSeleccionado" class="select-field">
          <option value="">Selecciona personal</option>
          <option v-for="personal in personalDisponible" :key="personal.id" :value="personal">
            {{ personal.nombre }} {{ personal.apellido }} - {{ personal.caracter }}
          </option>
        </select>
      </div>
    </div>

    <!-- 3. Asignar Función/Rol -->
    <div v-if="staffSeleccionado" class="section">
      <h2>3. Asignar Función</h2>
      <div class="form-group">
        <label>Función/Rol en el evento:</label>
        <input 
          v-model="rolAsignado"
          placeholder="Ej: Coordinador, Recepcionista, Seguridad..."
          class="input-field"
        >
      </div>
    </div>

    <!-- 4. Confirmar Registro -->
    <div v-if="staffSeleccionado && rolAsignado" class="section">
      <h2>4. Confirmar Registro</h2>
      <div class="confirmacion-card">
        <h4>Resumen de la asignación:</h4>
        <p><strong>Evento:</strong> {{ eventoInfo.nombre }}</p>
        <p><strong>Staff:</strong> {{ staffSeleccionado.nombre }} {{ staffSeleccionado.apellido }}</p>
        <p><strong>Función:</strong> {{ rolAsignado }}</p>
        
        <button @click="registrarStaff" class="btn-registrar">
          ✅ Registrar Staff en Evento
        </button>
      </div>
    </div>

    <!-- Personal Ya Asignado -->
    <div v-if="eventoSeleccionado && personalAsignado.length > 0" class="section">
      <h2>Staff Ya Asignado a Este Evento</h2>
      <div class="personal-asignado-grid">
        <div v-for="persona in personalAsignado" :key="persona.id" class="asignado-card">
          <div class="persona-info">
            <h4>{{ persona.nombre }} {{ persona.apellido }}</h4>
            <p><strong>Función:</strong> {{ persona.rol }}</p>
            <p><strong>Asistió:</strong> {{ persona.asistio ? 'Sí' : 'No' }}</p>
          </div>
          <button 
            @click="removerStaff(persona.id)"
            class="btn-remover"
          >
            🗑️ Remover
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'RegistrarStaffEvento',
  setup() {
    // Estados
    const eventosActivos = ref([])
    const eventoSeleccionado = ref('')
    const eventoInfo = ref(null)
    const personalDisponible = ref([])
    const personalAsignado = ref([])
    const staffSeleccionado = ref(null)
    const rolAsignado = ref('')

    // Cargar eventos activos al iniciar
    onMounted(async () => {
      await cargarEventosActivos()
    })

    const cargarEventosActivos = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/eventos')
        eventosActivos.value = await response.json()
      } catch (error) {
        console.error('Error cargando eventos:', error)
        alert('Error al cargar eventos activos')
      }
    }

    const cargarDatosEvento = async () => {
      if (!eventoSeleccionado.value) return
      
      try {
        // Cargar info del evento
        const responseEvento = await fetch(`http://localhost:5000/api/eventos/${eventoSeleccionado.value}`)
        eventoInfo.value = await responseEvento.json()

        // Cargar personal disponible
        const responseDisponible = await fetch(`http://localhost:5000/api/eventos/${eventoSeleccionado.value}/personal-disponible`)
        personalDisponible.value = await responseDisponible.json()

        // Cargar personal ya asignado (usando el endpoint /detalle)
        const responseAsignado = await fetch(`http://localhost:5000/api/eventos/${eventoSeleccionado.value}/detalle`)
        const dataDetalle = await responseAsignado.json()
        personalAsignado.value = dataDetalle.personal || []

      } catch (error) {
        console.error('Error cargando datos del evento:', error)
        alert('Error al cargar información del evento')
      }
    }

    const registrarStaff = async () => {
      try {
        const response = await fetch(`http://localhost:5000/api/eventos/${eventoSeleccionado.value}/asignar-personal`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            personal_id: staffSeleccionado.value.id,
            rol: rolAsignado.value
          })
        })

        const data = await response.json()

        if (response.ok) {
          alert('✅ Staff registrado exitosamente en el evento')
          // Limpiar formulario
          staffSeleccionado.value = null
          rolAsignado.value = ''
          // Recargar datos
          await cargarDatosEvento()
        } else {
          alert(`❌ Error: ${data.error}`)
        }

      } catch (error) {
        console.error('Error registrando staff:', error)
        alert('Error al registrar staff en el evento')
      }
    }

    const removerStaff = async (personalId) => {
      if (!confirm('¿Estás seguro de remover a esta persona del evento?')) return

      try {
        const response = await fetch(`http://localhost:5000/api/eventos/${eventoSeleccionado.value}/personal/${personalId}`, {
          method: 'DELETE'
        })

        if (response.ok) {
          alert('✅ Staff removido del evento')
          await cargarDatosEvento()
        } else {
          const data = await response.json()
          alert(`❌ Error: ${data.error}`)
        }
      } catch (error) {
        console.error('Error removiendo staff:', error)
        alert('Error al remover staff del evento')
      }
    }

    const formatFecha = (fecha) => {
      return new Date(fecha).toLocaleDateString('es-ES')
    }

    return {
      eventosActivos,
      eventoSeleccionado,
      eventoInfo,
      personalDisponible,
      personalAsignado,
      staffSeleccionado,
      rolAsignado,
      cargarDatosEvento,
      registrarStaff,
      removerStaff,
      formatFecha
    }
  }
}
</script>

<style scoped>
.registrar-staff-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 2rem;
}

.header {
  text-align: center;
  margin-bottom: 2rem;
}

.header h1 {
  color: #2d3748;
  margin-bottom: 0.5rem;
}

.section {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  margin-bottom: 1.5rem;
}

.section h2 {
  color: #4a5568;
  margin-bottom: 1rem;
  border-bottom: 2px solid #e2e8f0;
  padding-bottom: 0.5rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #4a5568;
}

.select-field, .input-field {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 4px;
  font-size: 1rem;
}

.select-field:focus, .input-field:focus {
  outline: none;
  border-color: #4299e1;
  box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.1);
}

.evento-info-card, .confirmacion-card {
  background: #f7fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.btn-registrar {
  background: #48bb78;
  color: white;
  border: none;
  padding: 1rem 2rem;
  border-radius: 6px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  margin-top: 1rem;
  width: 100%;
}

.btn-registrar:hover {
  background: #38a169;
}

.personal-asignado-grid {
  display: grid;
  gap: 1rem;
}

.asignado-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 1rem;
}

.persona-info h4 {
  margin: 0 0 0.5rem 0;
  color: #2d3748;
}

.btn-remover {
  background: #f56565;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
}

.btn-remover:hover {
  background: #e53e3e;
}

.empty-state {
  text-align: center;
  color: #718096;
  padding: 2rem;
}
</style>