<template>
  <div class="roles-vista">
    <h2>Listado de Roles del Sistema</h2>

    <div v-if="cargando" class="loading">Cargando roles... 🔑</div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar los roles: {{ error }}
    </div>

    <ul v-else-if="roles.length" class="role-list">
      <li v-for="r in roles" :key="r.id" class="role-item">
        <strong class="role-name">{{ r.nombre }}</strong>
        
        <router-link :to="'/roles/' + r.id" class="detalle-link">Ver Detalle →</router-link>
      </li>
    </ul>

    <p v-else>No hay roles registrados en el sistema.</p>
    <router-link to="/" class="back-link">← Volver a Eventos</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'RolesVista',
  data() {
    return {
      roles: [],
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchRoles() {
      // URL de la API: http://localhost:5000/api/roles/
      axios.get('http://localhost:5000/api/roles/') 
        .then(response => {
          this.roles = response.data;
        })
        .catch(err => {
          console.error("Error al obtener roles:", err);
          this.error = 'No se pudo conectar con la API de roles.';
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchRoles();
  }
};
</script>

<style scoped>
.role-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border: 1px solid #ff9800; /* Naranja distintivo */
    padding: 10px;
    margin-bottom: 8px;
    background-color: #fff3e0;
    border-radius: 4px;
}
.role-name {
    font-size: 1.1em;
    color: #e65100;
}
.detalle-link {
    color: #ff9800;
    text-decoration: none;
    font-weight: 600;
}
</style>