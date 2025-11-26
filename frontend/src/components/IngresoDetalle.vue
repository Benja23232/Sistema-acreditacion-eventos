<template>
  <div class="ingreso-detalle-vista">
    <router-link to="/ingresos" class="back-link">← Volver a Puntos de Ingreso</router-link>

    <div v-if="cargando" class="loading">Cargando detalles del ingreso... 🚪</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar el ingreso: {{ error }}
    </div>

    <div v-else class="detalle-card">
      <h1>Punto de Ingreso ID: {{ ingreso.id }}</h1>
      
      <div class="info-group">
        <strong>Dirección:</strong> {{ ingreso.calle }} {{ ingreso.altura }}
      </div>
      
      <div class="info-group">
        <strong>Sede Asignada:</strong> 
        <span v-if="ingreso.sede">{{ ingreso.sede.nombre }} (ID: {{ ingreso.sede.id }})</span>
        <span v-else class="no-sede">Sin asignar</span>
      </div>
      
      <div v-if="ingreso.observaciones" class="info-group">
        <strong>Observaciones:</strong> {{ ingreso.observaciones }}
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'IngresoDetalle',
  data() {
    return {
      ingreso: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchIngreso() {
      // Obtiene el ID de la URL
      const ingresoId = this.$route.params.id;
      
      // Construye la URL: http://localhost:5000/api/ingresos/1
      const url = `http://localhost:5000/api/ingresos/${ingresoId}`;

      axios.get(url)
        .then(response => {
          this.ingreso = response.data;
        })
        .catch(err => {
          console.error("Error al obtener detalle de ingreso:", err);
          this.error = `No se pudo encontrar el ingreso con ID ${ingresoId}.`;
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchIngreso();
  }
};
</script>

<style scoped>
.detalle-card {
    border: 1px solid #4caf50;
    padding: 20px;
    margin-top: 20px;
    border-radius: 6px;
}
.no-sede {
    color: orange;
    font-style: italic;
}
</style>