<template>
  <div class="ingresos-vista">
    <h2>Puntos de Ingreso Registrados</h2>

    <div v-if="cargando" class="loading">Cargando puntos de ingreso... 🚪</div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar los ingresos: {{ error }}
    </div>

    <ul v-else-if="ingresos.length" class="ingreso-list">
      <li v-for="i in ingresos" :key="i.id" class="ingreso-item">
        <div class="info-wrapper">
          <strong class="ingreso-address">{{ i.calle }} {{ i.altura }}</strong>
          <p class="ingreso-details">
            <span v-if="i.sede">Sede: {{ i.sede.nombre }}</span>
            <span v-else class="no-sede">Sede: Sin asignar</span>
          </p>
          <p v-if="i.observaciones" class="ingreso-obs">Obs: {{ i.observaciones }}</p>
        </div>
        
        <router-link :to="'/ingresos/' + i.id" class="detalle-link">Ver Detalle →</router-link>
      </li>
    </ul>

    <p v-else>No hay puntos de ingreso registrados en el sistema.</p>
    <router-link to="/" class="back-link">← Volver a Eventos</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'IngresosVista',
  data() {
    return {
      ingresos: [],
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchIngresos() {
      // URL de la API: http://localhost:5000/api/ingresos/
      axios.get('http://localhost:5000/api/ingresos/') 
        .then(response => {
          this.ingresos = response.data;
        })
        .catch(err => {
          console.error("Error al obtener ingresos:", err);
          this.error = 'No se pudo conectar con la API de ingresos.';
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchIngresos();
  }
};
</script>

<style scoped>
.ingreso-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-left: 4px solid #4caf50; /* Verde distintivo */
    padding: 10px;
    margin-bottom: 8px;
    background-color: #e8f5e9;
    border-radius: 4px;
}
.ingreso-address {
    font-size: 1.1em;
    color: #333;
}
.no-sede {
    color: orange;
    font-style: italic;
}
.detalle-link {
    color: #4caf50;
    text-decoration: none;
    font-weight: 600;
}
</style>