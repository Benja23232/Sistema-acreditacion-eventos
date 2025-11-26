<template>
  <div class="login-minimal">
    <div class="login-container">
      <!-- Header del Login -->
      <div class="login-header">
        <h1 class="login-title">Sistema de Acreditación</h1>
        <p class="login-subtitle">Ingresa a tu cuenta</p>
      </div>

      <!-- Formulario -->
      <form @submit.prevent="login" class="login-form">
        <div class="form-group">
          <label>Usuario</label>
          <input 
            type="text" 
            v-model="credenciales.clave" 
            required
            placeholder="Ingresa tu usuario"
          >
        </div>
        
        <div class="form-group">
          <label>Contraseña</label>
          <input 
            type="password" 
            v-model="credenciales.password" 
            required
            placeholder="Ingresa tu contraseña"
          >
        </div>

        <button 
          type="submit" 
          :disabled="cargando"
          class="login-btn"
        >
          <span v-if="cargando">Iniciando sesión...</span>
          <span v-else>Iniciar Sesión →</span>
        </button>

        <div v-if="error" class="error-message">
          {{ error }}
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: 'LoginPage',
  setup() {
    const credenciales = ref({
      clave: '',
      password: ''
    })
    const cargando = ref(false)
    const error = ref('')
    const router = useRouter()

    const login = async () => {
      cargando.value = true
      error.value = ''

      try {
        const response = await fetch('http://localhost:5000/api/auth/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(credenciales.value)
        })

        const data = await response.json()

        if (data.success) {
          localStorage.setItem('token', data.token)
          localStorage.setItem('usuario', JSON.stringify(data.usuario))
          router.push('/')
        } else {
          error.value = data.message || 'Error al iniciar sesión'
        }
      } catch (err) {
        error.value = 'Error de conexión con el servidor'
      } finally {
        cargando.value = false
      }
    }

    return {
      credenciales,
      cargando,
      error,
      login
    }
  }
}
</script>

<style scoped>
.login-minimal {
  min-height: 100vh;
  background-color: #f4f9f9ff;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 2rem;
}

.login-container {
  max-width: 400px;
  width: 100%;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 2.5rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  position: relative;
  overflow: hidden;
}

.login-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: #3182ce;
  transition: width 0.2s ease;
}

.login-container:hover::before {
  width: 6px;
}

/* Header del Login */
.login-header {
  text-align: center;
  margin-bottom: 2rem;
}

.login-title {
  font-size: 1.75rem;
  font-weight: 600;
  color: #1a202c;
  margin-bottom: 0.5rem;
}

.login-subtitle {
  font-size: 1rem;
  color: #718096;
  margin: 0;
}

/* Formulario */
.login-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-size: 0.9rem;
  font-weight: 500;
  color: #2d3748;
}

.form-group input {
  width: 100%;
  padding: 0.875rem 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.2s ease;
  background: #fafbfc;
}

.form-group input:focus {
  outline: none;
  border-color: #3182ce;
  background: white;
  box-shadow: 0 0 0 3px rgba(49, 130, 206, 0.1);
}

.form-group input::placeholder {
  color: #a0aec0;
}

/* Botón de Login */
.login-btn {
  width: 100%;
  padding: 0.875rem 1.5rem;
  background: #3182ce;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
}

.login-btn:hover:not(:disabled) {
  background: #2c5aa0;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(49, 130, 206, 0.3);
}

.login-btn:disabled {
  background: #a0aec0;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

/* Mensaje de Error */
.error-message {
  padding: 1rem;
  background: #fff5f5;
  color: #c53030;
  border: 1px solid #fed7d7;
  border-radius: 6px;
  text-align: center;
  font-weight: 500;
  font-size: 0.9rem;
}

/* Responsive */
@media (max-width: 768px) {
  .login-minimal {
    padding: 1rem;
  }
  
  .login-container {
    padding: 2rem 1.5rem;
  }
  
  .login-title {
    font-size: 1.5rem;
  }
}

@media (max-width: 480px) {
  .login-container {
    padding: 1.5rem 1rem;
  }
  
  .login-title {
    font-size: 1.25rem;
  }
}
</style>