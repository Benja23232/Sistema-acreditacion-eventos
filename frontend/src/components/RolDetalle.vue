<template>
  <div class="rol-detalle-vista">
    <router-link to="/roles" class="back-link">← Volver al Listado de Roles</router-link>

    <div v-if="cargando" class="loading">Cargando detalles del rol... 🔑</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar el rol: {{ error }}
    </div>

    <div v-else class="detalle-card">
      <h1>Rol: {{ rol.nombre }}</h1>
      <p>ID: {{ rol.id }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'RolDetalle',
  data() {
    return {
      rol: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchRol() {
      const rolId = this.$route.params.id;
      const url = `http://localhost:5000/api/roles/${rolId}`;

      axios.get(url)
        .then(response => {
          this.rol = response.data;
        })
        .catch(err => {
          console.error("Error al obtener detalle de rol:", err);
          this.error = `No se pudo encontrar el rol con ID ${rolId}.`;
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchRol();
  }
};
</script>

<style scoped>
.detalle-card {
    border: 1px solid #ff9800;
    padding: 20px;
    margin-top: 20px;
    border-radius: 6px;
}
</style>