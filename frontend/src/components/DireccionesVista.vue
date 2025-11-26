<template>
  <div class="direcciones-vista">
    <h2>Listado de Direcciones</h2>

    <div v-if="cargando" class="loading">Cargando direcciones... 🗺️</div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar las direcciones: {{ error }}
    </div>

    <ul v-else-if="direcciones.length" class="direccion-list">
      <li v-for="d in direcciones" :key="d.id" class="direccion-item">
        <div class="info-wrapper">
            <strong class="direccion-calle">{{ d.calle }} {{ d.altura }}</strong>
            <p class="direccion-ubicacion">
              {{ d.ciudad }}, {{ d.provincia }} 
              <span v-if="d.observaciones" class="observacion">({{ d.observaciones }})</span>
            </p>
        </div>
        
        <router-link :to="'/direcciones/' + d.id" class="detalle-link">Ver Detalles →</router-link>
      </li>
    </ul>

    <p v-else>No hay direcciones registradas en el sistema.</p>
    
    <router-link to="/" class="back-link">← Volver a Eventos</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'DireccionesVista',
  data() {
    return {
      direcciones: [],
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchDirecciones() {
      // Endpoint de la API de Flask: /api/direcciones/
      axios.get('http://localhost:5000/api/direcciones/') 
        .then(response => {
          this.direcciones = response.data;
        })
        .catch(err => {
          console.error("Error al obtener direcciones:", err);
          this.error = 'No se pudo conectar con la API de direcciones.';
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchDirecciones();
  }
};
</script>

<style scoped>
.direcciones-vista {
    max-width: 800px;
    margin: 30px auto;
    padding: 20px;
}
.direccion-list {
    list-style: none;
    padding: 0;
}
/* 🎯 ESTILO CORREGIDO: Usamos flexbox para alinear la información y el enlace */
.direccion-item {
    display: flex; 
    justify-content: space-between; /* Espacio entre info y link */
    align-items: center; /* Centrado vertical */
    
    border-left: 4px solid #f90;
    padding: 10px;
    margin-bottom: 8px;
    background-color: #fff9e6;
    border-radius: 4px;
}
.direccion-calle {
    font-size: 1.1em;
    color: #333;
    margin: 0;
}
.direccion-ubicacion {
    margin: 3px 0 0 0;
    font-size: 0.9em;
    color: #555;
}
.observacion {
    font-style: italic;
    color: #777;
}
.detalle-link {
    color: #007bff;
    text-decoration: none;
    font-weight: 600;
    white-space: nowrap; /* Evita que el enlace se rompa */
}
.back-link {
    display: inline-block;
    margin-top: 20px;
}
</style>