<template>
  <div class="usuarios-vista">
    <h2>Gestión de Usuarios</h2>

    <div v-if="cargando" class="loading">Cargando usuarios... 🧑‍💻</div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar los usuarios: {{ error }}
    </div>

    <ul v-else-if="usuarios.length" class="usuario-list">
      <li v-for="u in usuarios" :key="u.id" class="usuario-item">
        <div class="info-wrapper">
          <strong class="usuario-name">{{ u.nombre }}</strong>
          <p class="usuario-details">
            Rol: 
            <span v-if="u.rol">{{ u.rol.nombre }}</span>
            <span v-else class="no-rol">Sin Rol</span>
            | Estado: 
            <span :class="u.activo ? 'activo' : 'inactivo'">
              {{ u.activo ? 'Activo' : 'Inactivo' }}
            </span>
          </p>
        </div>
        
        <router-link :to="'/usuarios/' + u.id" class="detalle-link">Ver Detalle →</router-link>
      </li>
    </ul>

    <p v-else>No hay usuarios registrados en el sistema.</p>
    <router-link to="/" class="back-link">← Volver a Eventos</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'UsuariosVista',
  data() {
    return {
      usuarios: [],
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchUsuarios() {
      // URL de la API: http://localhost:5000/api/usuarios/
      axios.get('http://localhost:5000/api/usuarios/') 
        .then(response => {
          this.usuarios = response.data;
        })
        .catch(err => {
          console.error("Error al obtener usuarios:", err);
          this.error = 'No se pudo conectar con la API de usuarios.';
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchUsuarios();
  }
};
</script>

<style scoped>
.usuario-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-left: 4px solid #9c27b0; /* Púrpura distintivo */
    padding: 10px;
    margin-bottom: 8px;
    background-color: #f3e5f5;
    border-radius: 4px;
}
.usuario-name {
    font-size: 1.1em;
    color: #9c27b0;
}
.activo {
    color: green;
    font-weight: bold;
}
.inactivo {
    color: red;
    font-weight: bold;
}
.no-rol {
    color: orange;
    font-style: italic;
}
.detalle-link {
    color: #9c27b0;
    text-decoration: none;
    font-weight: 600;
}
</style>