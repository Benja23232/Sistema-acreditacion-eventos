<template>
  <div class="personal-detalle-vista">
   
    <div v-if="cargando" class="loading">Cargando detalles del personal... 👥</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar el personal: {{ error }}
    </div>

    <div v-else class="detalle-card">
      <h1>{{ personal.nombre }} {{ personal.apellido }}</h1>
      
      <div class="info-group">
        <strong>DNI:</strong> {{ personal.dni }}
      </div>
      <div class="info-group">
        <strong>Característica:</strong> {{ personal.caracter }}
      </div>
      <div class="info-group">
        <strong>Contacto:</strong> {{ personal.correo }}
      </div>
      <div class="info-group">
        <strong>Telefono:</strong> {{ personal.telefono }}
    </div>
  </div>
  <div class="btn-volver">
    <router-link to="/personal" class="back-link">← Volver al Listado</router-link>
  </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'PersonalDetalle',
  data() {
    return {
      personal: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchPersonal() {
      // Obtiene el ID de la URL (ruta dinámica)
      const personalId = this.$route.params.id;
      
      // Construye la URL: http://localhost:5000/api/personal/1
      const url = `http://localhost:5000/api/personal/${personalId}`;

      axios.get(url)
        .then(response => {
          this.personal = response.data;
        })
        .catch(err => {
          console.error("Error al obtener detalle de personal:", err);
          this.error = `No se pudo encontrar el personal con ID ${personalId}.`;
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchPersonal();
  }
};
</script>

<style scoped>
.personal-detalle-vista {
    max-width: 800px;
    margin: 30px auto;
}
.detalle-card {
    border: 1px solid #ccc;
    padding: 20px;
    margin:auto;
    margin-top: 20px;
    border-radius: 6px;
    width:80%;
    background: #fcfaf9ff;
}
.info-group {
    padding: 8px 0;
    border-bottom: 1px dashed #000000ff;
}
.btn-volver{
  color:white;
  text-align:center;
  margin-top:10px;
}
.btn-volver a{
  color:white;
  margin-left:10px;
}
</style>