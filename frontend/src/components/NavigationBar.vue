<template>
  <nav class="head"> 
    <ul class="menu">
      <li class="item">
        <router-link to="/">
          <i class="bi bi-calendar-plus"></i> Inicio
        </router-link>
      </li>
      <li class="item">
        <router-link to="/eventos">
          <i class="bi bi-calendar-plus"></i> Eventos
        </router-link>
      </li>
      <li class="item">
        <router-link to="/invitados">
          <i class="bi bi-person-plus"></i> Invitados
        </router-link>
      </li>
      <li class="item">
        <router-link to="/sedes">
          <i class="bi bi-building"></i> Sedes
        </router-link>
      </li>
      
      <!-- 🆕 MOSTRAR SOLO EL BOTÓN INGRESAR CUANDO NO HAY USUARIO -->
      <li class="item" v-if="!usuario">
        <router-link to="/login" class="login-btn">
          <i class="bi bi-box-arrow-in-right"></i> Ingresar
        </router-link>
      </li>
    </ul>
  </nav>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: 'NavigationBar',
  setup() {
    const usuario = ref(null)
    const router = useRouter()

    onMounted(() => {
      // Cargar usuario desde localStorage al iniciar
      const usuarioData = localStorage.getItem('usuario')
      if (usuarioData) {
        usuario.value = JSON.parse(usuarioData)
      }
    })

    const logout = () => {
      localStorage.removeItem('token')
      localStorage.removeItem('usuario')
      usuario.value = null
      router.push('/login')
    }

    return {
      usuario,
      logout
    }
  }
}
</script>

<style scoped>
/* TUS ESTILOS ORIGINALES MANTENIDOS */
.head {
    width: 100%;
    height: 50px;
    background: #1F1E1E;
    display: flex;
    align-items: center; 
    border-bottom: 1px solid #495057; 
}

.menu{
    display:flex;
    justify-content:center;
    padding-left: 0; 
    width: 100%;
    list-style:none;
}

.item {
    margin-right: 20px;
    transition: background-color 0.3s;
    border-radius: 5px;
    font-size: 1.2em;
}

.item:last-child {
    margin-right: 0;
}

.item a {
    color: white; 
    text-decoration: none;
    padding: 10px 15px;
    display: block; 
}

.item:hover {
    background: rgba(255, 255, 255, 0.1); 
    transform: none;
}

.item i {
    margin-right: 8px; 
    color: #F0F1F2;
}

.item a.router-link-exact-active {
    background-color: rgba(255, 255, 255, 0.2);
    box-shadow: 0 0 5px rgba(255, 255, 255, 0.3);
}

/* 🆕 ESTILOS PARA EL BOTÓN DE INGRESAR */
.login-btn {
    background: rgba(40, 167, 69, 0.8);
    color: white;
    border-radius: 4px;
    transition: background-color 0.3s;
}

.login-btn:hover {
    background: rgba(40, 167, 69, 1);
}
</style>