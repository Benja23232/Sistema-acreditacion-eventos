<template>
  <div class="evento-crear-vista">
    <h2>Crear Nuevo Evento 🎉</h2>

    <form @submit.prevent="crearEvento" class="evento-form">
      <div class="form-group">
        <label for="nombre">Nombre del Evento *</label>
        <input type="text" id="nombre" v-model="form.nombre" required />
      </div>

      <div class="form-group">
        <label for="fecha">Fecha *</label>
        <input type="date" id="fecha" v-model="form.fecha" required />
      </div>

      <div class="form-group">
        <label for="hora">Hora (Opcional)</label>
        <input type="time" id="hora" v-model="form.hora" />
      </div>
      
      <div class="form-group">
        <label for="sede_id">Sede *</label>
        <select id="sede_id" v-model="form.sede_id" required>
          <option :value="null" disabled>-- Seleccionar Sede --</option>
          <option v-for="s in sedes" :key="s.id" :value="s.id">
            {{ s.nombre }} ({{ s.ciudad }})
          </option>
        </select>
        <p v-if="cargandoSedes" class="loading-sedes">Cargando sedes...</p>
        <p v-if="errorSedes" class="error-message">⚠️ Error al cargar las sedes.</p>
      </div>
      
      <button type="submit" :disabled="cargando || !formCompleto">
        {{ cargando ? 'Guardando...' : 'Guardar Evento' }}
      </button>
      
      <p v-if="mensajeExito" class="success-message">{{ mensajeExito }}</p>
      <p v-if="errorForm" class="error-message">{{ errorForm }}</p>
    </form>
    
    <router-link to="/eventos" class="back-link">← Volver a la Lista</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'EventoCrear',
  data() {
    return {
      form: {
        nombre: '',
        fecha: '',
        hora: '',
        sede_id: null // Campo Foreign Key que se envía a Flask
      },
      sedes: [],
      cargando: false,
      cargandoSedes: true,
      errorForm: null,
      errorSedes: false,
      mensajeExito: null
    };
  },
  computed: {
    formCompleto() {
      // Verifica que los campos obligatorios estén llenos
      return this.form.nombre && this.form.fecha && this.form.sede_id;
    }
  },
  methods: {
    // 1. Cargar la lista de sedes para el select
    fetchSedes() {
      // **Ajusta esta URL a tu controlador de Sedes si es diferente**
      axios.get('http://localhost:5000/api/sedes/') 
        .then(response => {
          this.sedes = response.data;
        })
        .catch(err => {
          this.errorSedes = true;
          console.error("Error al cargar sedes:", err);
        })
        .finally(() => {
          this.cargandoSedes = false;
        });
    },

    // 2. Enviar el formulario a Flask
    crearEvento() {
      this.cargando = true;
      this.errorForm = null;
      this.mensajeExito = null;

      axios.post('http://localhost:5000/api/eventos/', this.form)
        .then(response => {
          this.mensajeExito = `Evento "${response.data.id}" creado. Redireccionando...`;
          // Limpiar el formulario y redirigir
          this.form = { nombre: '', fecha: '', hora: null, sede_id: null };
          setTimeout(() => {
            this.$router.push('/eventos'); 
          }, 1500); 
        })
        .catch(err => {
          const msg = err.response && err.response.data && err.response.data.error 
                      ? err.response.data.error 
                      : 'Error de conexión o servidor.';
          this.errorForm = 'Fallo en la creación: ' + msg;
          console.error(err);
        })
        .finally(() => {
          this.cargando = false;
        });
    }
  },
  mounted() {
    this.fetchSedes();
  }
};
</script>

<style scoped>
/* Estilos solo para esta vista */
.evento-crear-vista {
    max-width: 600px;
    margin: 40px auto; /* Aumento el margen superior e inferior */
    padding: 30px; /* Aumento el padding interno */
    background: #fcfcfc; /* Fondo casi blanco para destacar */
    border-radius: 12px; /* Esquinas más suaves */
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1); /* Sombra más pronunciada */
}

h2 {
    color: #34495e;
    text-align: center;
    margin-bottom: 30px;
    font-size: 2em;
    border-bottom: 2px solid #ecf0f1; /* Línea de separación sutil */
    padding-bottom: 10px;
}

.evento-form {
    display: grid;
    /* Divide el formulario en dos columnas si hay espacio, para fecha y hora */
    grid-template-columns: 1fr; 
    gap: 20px; /* Espaciado entre grupos */
    padding: 0;
}

/* Ajuste para que fecha y hora estén lado a lado */
.evento-form > div:nth-child(2), 
.evento-form > div:nth-child(3) {
    grid-column: span 1;
}
@media (min-width: 500px) {
    .evento-form {
        grid-template-columns: repeat(2, 1fr);
    }
    /* Asegura que nombre y sede usen el ancho completo */
    .evento-form > div:nth-child(1),
    .evento-form > div:nth-child(4) {
        grid-column: span 2;
    }
}


.form-group label {
    display: block;
    margin-bottom: 8px;
    font-weight: 600; /* Fuente más fuerte */
    color: #34495e;
    font-size: 0.95em;
}

.form-group input, 
.form-group select {
    width: 100%;
    padding: 12px; /* Mayor padding para altura cómoda */
    border: 1px solid #dcdfe6; /* Borde más claro */
    border-radius: 8px; /* Esquinas suaves */
    box-sizing: border-box;
    transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus {
    border-color: #3498db; /* Borde azul al enfocar */
    outline: none;
    box-shadow: 0 0 5px rgba(52, 152, 219, 0.5);
}

button[type="submit"] {
    grid-column: 1 / -1; /* Ocupa todo el ancho en la cuadrícula */
    padding: 15px 20px; /* Mayor padding para un botón prominente */
    background-color: #2e65ccff; /* Color verde (Éxito) para el botón principal */
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-size: 1.1em;
    font-weight: bold;
    letter-spacing: 0.5px;
    transition: background-color 0.3s, transform 0.1s;
}
button[type="submit"]:hover:not(:disabled) {
    background-color: #2e65ccff ;
    transform: translateY(-2px); /* Pequeño efecto 3D */
}
button[type="submit"]:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
    box-shadow: none;
}

/* Mensajes de feedback */
.success-message {
    grid-column: 1 / -1;
    color: #27ae60;
    background: #e6f7ec;
    border: 1px solid #27ae60;
    padding: 10px;
    border-radius: 5px;
    text-align: center;
    font-weight: 600;
}
.error-message {
    grid-column: 1 / -1;
    color: #e74c3c;
    background: #fbecec;
    border: 1px solid #e74c3c;
    padding: 10px;
    border-radius: 5px;
    text-align: center;
    font-weight: 600;
}

.loading-sedes {
    font-size: 0.9em;
    color: #7f8c8d;
    margin-top: 5px;
}

.back-link {
    display: block;
    margin-top: 30px;
    padding-top: 15px;
    border-top: 1px solid #ecf0f1;
    text-align: center;
    color: #3498db;
    text-decoration: none;
    font-weight: 500;
    transition: color 0.3s;
}
.back-link:hover {
    color: #2980b9;
    text-decoration: underline;
}
</style>