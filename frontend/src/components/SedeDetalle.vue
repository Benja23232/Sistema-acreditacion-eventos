<template>
  <div class="sede-detalle-vista">
    
    <div v-if="cargando" class="loading">Cargando detalles de la sede... 🏢</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar la sede: {{ error }}
    </div>

    <div v-else class="detalle-card">
      <h1>{{ sede.nombre }}</h1>
      
      <h3 class="section-title">Información General</h3>
      <div class="info-group">
        <strong>Capacidad Total:</strong> {{ sede.capacidad }} personas
      </div>
      <div class="info-group">
        <strong>Asientos Fijos:</strong> {{ sede.asientos }}
      </div>
      
      <h3 class="section-title">Contacto</h3>
      <div class="info-group">
        <strong>Teléfono:</strong> {{ sede.telefono }}
      </div>
      <div class="info-group">
        <strong>Correo:</strong> {{ sede.correo }}
      </div>
      
      <h3 v-if="sede.direccion" class="section-title">Ubicación</h3>
      <div v-if="sede.direccion" class="info-group">
        <strong>Dirección:</strong> {{ sede.direccion.calle }} {{ sede.direccion.altura }}
      </div>
      <div v-if="sede.direccion" class="info-group">
        <strong>Ciudad/Provincia:</strong> {{ sede.direccion.ciudad }} ({{ sede.direccion.provincia }})
      </div>
      <p v-else class="info-group no-direccion">⚠️ Dirección no asignada.</p>
    </div>
    <div class="btn-volver">
      <router-link to="/sedes" class="back-link">← Volver al Listado de Sedes</router-link>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'SedeDetalle',
  data() {
    return {
      sede: null,
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchSede() {
      // Obtiene el ID de la URL
      const sedeId = this.$route.params.id;
      
      // Construye la URL: http://localhost:5000/api/sedes/1
      const url = `http://localhost:5000/api/sedes/${sedeId}`;

      axios.get(url)
        .then(response => {
          this.sede = response.data;
        })
        .catch(err => {
          console.error("Error al obtener detalle de sede:", err);
          this.error = `No se pudo encontrar la sede con ID ${sedeId}.`;
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchSede();
  }
};
</script>

<style scoped>
.detalle-card {
    border: 1px solid #ccc;
    padding: 20px;
    margin:auto;
    margin-top: 20px;
    border-radius: 6px;
    width:80%;
    background: #fcfaf9ff;
}
.section-title {
    margin-top: 20px;
    border-bottom: 2px solid #2f2f2cff;
    padding-bottom: 5px;
    color: #2f2f2cff;
}
.no-direccion {
    color: orange;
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
h1{
  color:white;
}
.info-group{
  margin:5px;
}
h1{
  color: #343636;
}
</style>