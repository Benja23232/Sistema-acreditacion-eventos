<template>
  <footer class="app-footer" v-if="usuario">
    <div class="footer-content">
      <div class="user-info">
        <i class="bi bi-person-badge"></i>
        <span class="user-role">Sesión: {{ usuario.nombre }} ({{ usuario.rol }})</span>
        <button @click="cerrarSesion" class="btn-logout">
          🚪 Cerrar Sesión
        </button>
      </div>
      <div class="system-info">
        <span>Sistema de Acreditación © 2025</span>
      </div>
    </div>
  </footer>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'AppFooter',
  setup() {
    const usuario = ref(null)

    const cargarUsuario = () => {
      const usuarioData = localStorage.getItem('usuario')
      if (usuarioData) {
        usuario.value = JSON.parse(usuarioData)
      }
    }

    const cerrarSesion = async () => {
      try {
        // Si necesitas hacer logout en el backend, descomenta esto:
        // import axios from 'axios'
        // await axios.post('/api/auth/logout')
        
        // Limpiar localStorage
        localStorage.removeItem('usuario')
        localStorage.removeItem('token') // si usas token
        
        // Redirigir al login
        window.location.href = '/login'
        
      } catch (error) {
        console.error('Error al cerrar sesión:', error)
        // Si hay error, igual limpiar localmente
        localStorage.removeItem('usuario')
        localStorage.removeItem('token')
        window.location.href = '/login'
      }
    }

    onMounted(() => {
      cargarUsuario()
    })

    return {
      usuario,
      cerrarSesion
    }
  }
}
</script>

<style scoped>
.app-footer {
  background: #1F1E1E;
  border-top: 1px solid #495057;
  padding: 0.75rem 1rem;
  color: white;
  font-size: 0.85rem;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.footer-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-weight: 500;
}

.user-role {
  color: #F0F1F2;
}

.system-info {
  color: #adb5bd;
}

.bi-person-badge {
  color: #667eea;
}

.btn-logout {
  background: #e53e3e;
  color: white;
  border: none;
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.8rem;
  transition: all 0.2s ease;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
}

.btn-logout:hover {
  background: #c53030;
  transform: translateY(-1px);
}

.btn-logout:active {
  transform: translateY(0);
}

/* Responsive */
@media (max-width: 768px) {
  .footer-content {
    flex-direction: column;
    gap: 0.5rem;
    text-align: center;
  }
  
  .app-footer {
    padding: 0.5rem 1rem;
  }
  
  .user-info {
    flex-wrap: wrap;
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .user-info {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .btn-logout {
    width: 100%;
    justify-content: center;
  }
}
</style>