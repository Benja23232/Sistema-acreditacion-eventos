<template>
  <div class="invitado-vista">
    <div class="titulo">
      <h2>Lista General de Invitados 🧑‍🤝‍🧑</h2>
    </div>

    <div v-if="cargando" class="loading">Cargando lista de invitados... ⏳</div>

    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar los invitados: {{ error }}
    </div>

    <ul v-else-if="invitados.length" class="invitados-list">
      <li v-for="i in invitados" :key="i.id" class="invitado-item">
        <div class="info-wrapper">
          <strong class="invitado-name">{{ i.nombre }} {{ i.apellido }}</strong>
          <p class="invitado-details">
            Correo: {{ i.correo }} | Carácter: {{ i.caracter }}
          </p>
          <p class="invitado-details">
            Nombre: {{ i.nombre }} | apellido: {{ i.apellido }}
          </p>
        </div>
        
        <div class="actions">
          <router-link :to="'/invitados/' + i.id" class="detalle-link">Ver Detalle</router-link>
          
          <router-link :to="'/invitacion/crear/' + i.id" class="invite-link">Asignar a Evento</router-link>
        </div>
      </li>
    </ul>

    <p v-else>No hay invitados registrados en el sistema.</p>

    <div class="btn-invitar">
      <router-link to="/invitados/crear" class="create-link">
        + Invitar Persona
      </router-link>
    </div>
    
    <router-link to="/" class="back-link">← Volver al Inicio</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'InvitadoVista',
  data() {
    return {
      invitados: [],
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchInvitados() {
      this.cargando = true;
      // Tu controlador usa la ruta raíz para listar todos: /api/invitados/
      axios.get('http://localhost:5000/api/invitados/') 
        .then(response => {
          this.invitados = response.data;
        })
        .catch(err => {
          this.error = 'No se pudo conectar con la API de invitados.';
          console.error(err);
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchInvitados();
  }
};
</script>

<style scoped>
/* Estilos solo para esta vista */
.invitado-vista {
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
}

.create-link {
    display: inline-block;
    padding: 10px 15px;
    margin-bottom: 20px;
    background-color: #3498db; /* Azul */
    color: white;
    text-decoration: none;
    border-radius: 5px;
    font-weight: bold;
}
.invitados-list {
    list-style: none;
    padding: 0;
}
.invitado-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px;
    margin-bottom: 10px;
    background: #fcfaf9ff;
    border-radius: 5px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.titulo{
  padding:10px;
  margin-bottom:20px;
}
h2{
  color: #000;
  text-align:center;
}
.info-wrapper {
    flex-grow: 1;
}
.invitado-name {
    font-size: 1.1em;
    color: #2c3e50;
}
.invitado-details {
    font-size: 0.9em;
    color: #7f8c8d;
    margin-top: 5px;
}
.actions {
    display: flex;
    gap: 10px;
}
.detalle-link, .invite-link {
    padding: 6px 12px;
    border-radius: 4px;
    text-decoration: none;
    font-size: 0.85em;
    font-weight: 600;
}
.detalle-link {
    background-color: #2ecc71; /* Verde */
    color: white;
}
.invite-link {
    background-color: #f39c12; /* Naranja */
    color: white;
}
.back-link {
    display: inline-block;
    margin-top: 30px;
    color: #3498db;
    text-decoration: none;
}
.loading, .error-message {
    padding: 15px;
    border-radius: 5px;
    margin-top: 15px;
}
.error-message {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}
.btn-invitar{
  margin-top:15px;
}
</style>