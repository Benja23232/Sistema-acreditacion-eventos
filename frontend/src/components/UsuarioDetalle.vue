<template>
  <div class="usuario-detalle-vista">
    <router-link to="/usuarios" class="back-link">← Volver a la Lista de Usuarios</router-link>

    <div v-if="cargando" class="loading">Cargando detalles del usuario... 🧑‍💻</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar el usuario: {{ error }}
    </div>

    <div v-else class="detalle-card">
      <h1>Usuario: {{ usuario.nombre }}</h1>
      
      <div class="info-group">
        <strong>ID:</strong> {{ usuario.id }}
      </div>
      
      <div class="info-group">
        <strong>Rol Asignado:</strong> 
        <span v-if="usuario.rol">{{ usuario.rol.nombre }} (ID: {{ usuario.rol.id }})</span>
        <span v-else class="no-rol">Sin Rol</span>
      </div>
      
      <div class="info-group">
        <strong>Estado:</strong> 
        <span :class="usuario.activo ? 'activo' : 'inactivo'">
          {{ usuario.activo ? 'Activo' : 'Inactivo' }}
        </span>
      </div>
      
      <div class="info-group security-warning">
        <strong>Clave Hash:</strong> 
        <span class="hash-value">{{ usuario.clave }}</span>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'UsuarioDetalle',
  data() {
    return {
      usuario: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchUsuario() {
      const usuarioId = this.$route.params.id;
      const url = `http://localhost:5000/api/usuarios/${usuarioId}`;

      axios.get(url)
        .then(response => {
          this.usuario = response.data;
        })
        .catch(err => {
          console.error("Error al obtener detalle de usuario:", err);
          this.error = `No se pudo encontrar el usuario con ID ${usuarioId}.`;
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchUsuario();
  }
};
</script>

<style scoped>
.detalle-card {
    border: 1px solid #9c27b0;
    padding: 20px;
    margin-top: 20px;
    border-radius: 6px;
}
.security-warning {
    margin-top: 15px;
    padding: 10px;
    background-color: #fce4ec; /* Rosa claro para advertencia */
    border: 1px dashed #e91e63;
    border-radius: 4px;
}
.hash-value {
    word-break: break-all;
    font-size: 0.8em;
    color: #444;
}
.activo { color: green; }
.inactivo { color: red; }
.no-rol { color: orange; font-style: italic; }
</style>