<template>
  <div class="invitado-detalle-vista">
    <router-link to="/invitados" class="back-link">← Volver a la Lista de Invitados</router-link>

    <div v-if="cargando" class="loading">Cargando detalles del invitado... 🕒</div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ Error: {{ error }}
    </div>

    <div v-else-if="invitado" class="detalle-card">
      <h2 class="card-title">Detalle de: {{ invitado.nombre }} {{ invitado.apellido }}</h2>
      
      <div class="info-group">
        <label>ID:</label>
        <span class="info-value">{{ invitado.id }}</span>
      </div>

      <div class="info-group">
        <label>DNI:</label>
        <span class="info-value">{{ invitado.dni || 'N/A' }}</span>
      </div>

      <div class="info-group">
        <label>Correo Electrónico:</label>
        <span class="info-value">{{ invitado.correo }}</span>
      </div>

      <div class="info-group">
        <label>Teléfono:</label>
        <span class="info-value">{{ invitado.telefono || 'N/A' }}</span>
      </div>

      <div class="info-group">
        <label>Carácter / Rol:</label>
        <span class="info-value caracter-tag">{{ invitado.caracter }}</span>
      </div>
      
      <div class="future-section">
        <h3>Invitaciones a Eventos</h3>
        <p>Aquí se listarán los eventos a los que este invitado ha sido convocado.</p>
      </div>
    </div>

    <div v-else class="not-found">
      <p>No se encontró el invitado con ID: {{ $route.params.id }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'InvitadoDetalle',
  data() {
    return {
      invitado: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchInvitado() {
      const invitadoId = this.$route.params.id;
      this.cargando = true;
      
      // La ruta GET para detalle: /api/invitados/<id>
      axios.get(`http://localhost:5000/api/invitados/${invitadoId}`)
        .then(response => {
          // Asume que tu controlador devuelve 'dni' y 'telefono'
          this.invitado = response.data; 
        })
        .catch(err => {
          if (err.response && err.response.status === 404) {
            this.error = 'El invitado solicitado no existe.';
          } else {
            this.error = 'Hubo un error al obtener los datos.';
            console.error(err);
          }
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchInvitado();
  }
};
</script>

<style scoped>
.invitado-detalle-vista {
    max-width: 600px;
    margin: 0 auto;
    padding: 20px;
}
.back-link {
    display: inline-block;
    margin-bottom: 20px;
    color: #3498db;
    text-decoration: none;
    font-weight: 600;
}
.detalle-card {
    background: white;
    padding: 25px;
    border-radius: 8px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}
.card-title {
    border-bottom: 2px solid #eee;
    padding-bottom: 10px;
    margin-bottom: 20px;
    color: #2c3e50;
}
.info-group {
    display: flex;
    margin-bottom: 12px;
}
.info-group label {
    font-weight: bold;
    color: #7f8c8d;
    min-width: 180px;
}
.info-value {
    color: #34495e;
}
.caracter-tag {
    background-color: #2ecc71;
    color: white;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 0.9em;
    font-weight: 600;
}
.future-section {
    margin-top: 30px;
    border-top: 1px solid #eee;
    padding-top: 15px;
}
.loading, .error-message {
    padding: 15px;
    border-radius: 5px;
    margin-top: 15px;
}
.error-message {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}
</style>