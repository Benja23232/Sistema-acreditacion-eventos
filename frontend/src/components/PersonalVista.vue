<template>
  <div class="personal-vista">
    <h2>Listado de Personal del Sistema</h2>

    <div v-if="cargando" class="loading">Cargando personal... 👥</div>
    
    <div v-else-if="error" class="error-message">
      ⚠️ Error al cargar el personal: {{ error }}
    </div>

    <ul v-else-if="personal.length" class="personal-list">
      <li v-for="p in personal" :key="p.id" class="personal-item">
        <div class="info-wrapper">
          <strong class="personal-name">{{ p.nombre }} {{ p.apellido }}</strong>
          <p class="personal-details">
            DNI: {{ p.dni }} | Caracter: {{ p.caracter }}
          </p>
        </div>
        
        <router-link :to="'/personal/' + p.id" class="detalle-link">Ver Detalles →</router-link>
      </li>
    </ul>

    <p v-else class="sin-datos">No hay personal registrado en el sistema.</p>

    <div class="crear">
      <router-link to="/personal/crear" class="btn-crear">
        + Agregar Personal
      </router-link>
    </div>

    
    <div class="btn-volver">
      <router-link to="/" class="back-link">← Volver a Eventos</router-link>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'PersonalVista',
  data() {
    return {
      personal: [],
      cargando: true,
      error: null
    };
  },
  methods: {
    fetchPersonal() {
      axios.get('http://localhost:5000/api/personal/') 
        .then(response => {
          this.personal = response.data;
        })
        .catch(err => {
          console.error("Error al obtener personal:", err);
          this.error = 'No se pudo conectar con la API de personal.';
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
.personal-vista {
  max-width: 800px;
  margin: 30px auto;
  padding: 20px;
  border: 1px solid #625e5eff;
  border-radius: 8px;
  background: #fcfaf9ff;
}

.crear {
  margin-bottom: 20px;
  text-align: center;
}

.btn-crear {
  display: inline-block;
  padding: 10px 15px;
  background-color: #3498db;
  color: white;
  text-decoration: none;
  border-radius: 5px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.btn-crear:hover {
  background-color: #2980b9;
}

.personal-list {
  list-style: none;
  padding: 0;
}

.personal-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  margin-bottom: 10px;
  border-bottom: 1px solid #5c5959ff;
  transition: all 0.3s ease;
  border-radius: 5px;
}

.personal-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  background: #ffffffff;
}

.info-wrapper {
  flex: 1;
}

.personal-name {
  font-size: 1.1em;
  color: #333;
  margin-bottom: 5px;
}

.personal-details {
  margin: 0;
  color: #555;
  font-size: 0.95em;
}

.detalle-link {
  text-decoration: none;
  color: #007bff;
  font-weight: bold;
  transition: color 0.3s;
}

.detalle-link:hover {
  text-decoration: underline;
  color: #0056b3;
}

.loading, .error-message, .sin-datos {
  text-align: center;
  padding: 20px;
  color: #555;
}

.error-message {
  color: #dc3545;
  font-weight: bold;
}

.sin-datos {
  font-style: italic;
  color: #666;
}

.btn-volver {
  margin-top: 20px;
  text-align: center;
}

.back-link {
  display: inline-block;
  padding: 10px 20px;
  background-color: #95a5a6;
  color: white;
  text-decoration: none;
  border-radius: 5px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.back-link:hover {
  background-color: #7f8c8d;
}

/* Responsive */
@media (max-width: 600px) {
  .personal-vista {
    margin: 15px;
    padding: 15px;
  }
  
  .personal-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .detalle-link {
    align-self: flex-end;
  }
}
</style>