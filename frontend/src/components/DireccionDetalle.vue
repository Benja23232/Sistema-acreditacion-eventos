<template>
  <div class="direccion-detalle-vista">
    <router-link to="/direcciones" class="back-link">← Volver al Listado de Direcciones</router-link>

    <div v-if="cargando" class="loading">Cargando detalles de la dirección... 🗺️</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar la dirección: {{ error }}
    </div>

    <div v-else class="detalle-card">
      <h1>Dirección ID: {{ direccion.id }}</h1>
      <p><strong>Calle y Altura:</strong> {{ direccion.calle }} {{ direccion.altura }}</p>
      <p><strong>Ubicación:</strong> {{ direccion.ciudad }}, {{ direccion.provincia }}</p>
      <p v-if="direccion.observaciones"><strong>Observaciones:</strong> {{ direccion.observaciones }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'DireccionDetalle',
  data() {
    return {
      direccion: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchDireccion() {
      // 1. Obtiene el ID de la URL (gracias a la configuración del router)
      const direccionId = this.$route.params.id;
      
      // 2. Construye la URL dinámica para Flask
      // Ejemplo: http://localhost:5000/api/direcciones/5
      const url = `http://localhost:5000/api/direcciones/${direccionId}`;

      axios.get(url)
        .then(response => {
          this.direccion = response.data;
        })
        .catch(err => {
          console.error("Error al obtener detalle de dirección:", err);
          this.error = `No se pudo encontrar la dirección con ID ${direccionId}. Verifica que el ID exista en la base de datos.`;
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  // La petición se realiza cuando el componente se carga
  mounted() {
    this.fetchDireccion();
  }
};
</script>

<style scoped>
.direccion-detalle-vista {
    max-width: 800px;
    margin: 30px auto;
    padding: 20px;
}
.detalle-card {
    border: 1px solid #ccc;
    padding: 20px;
    margin-top: 20px;
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.back-link {
    display: inline-block;
    margin-bottom: 20px;
    color: #007bff;
    text-decoration: none;
    font-weight: bold;
}
.error-message {
    color: #dc3545;
    text-align: center;
}
</style>