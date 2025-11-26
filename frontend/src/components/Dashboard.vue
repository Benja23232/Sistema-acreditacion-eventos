<template>
  <div class="dashboard-minimal">
    <!-- Header Minimalista -->
    <div class="dashboard-header">
      <div class="header-content">
        <h1 class="page-title">Gestión de Eventos</h1>
        <p class="page-subtitle">Panel de control principal</p>
      </div>
    </div>

    <!-- Grid de Acciones -->
    <div class="actions-grid">
      
      <!-- Acreditación en Vivo -->
      <div class="action-card live">
        <div class="card-header">
          <span class="card-icon">🎫</span>
          <h3 class="card-title">Acreditación en Vivo</h3>
        </div>
        <p class="card-description">Control de acceso y registro de asistencia</p>
        <router-link to="/acreditacion" class="card-action">
          Iniciar Acreditación →
        </router-link>
      </div>

      <!-- Crear Evento -->
      <div class="action-card primary">
        <div class="card-header">
          <span class="card-icon">✨</span>
          <h3 class="card-title">Crear Evento</h3>
        </div>
        <p class="card-description">Configurar nuevo evento con sede y fecha</p>
        <router-link to="/eventos/crear" class="card-action">
          Nuevo Evento +
        </router-link>
      </div>

      <!-- Gestionar Invitados -->
      <div class="action-card success">
        <div class="card-header">
          <span class="card-icon">👥</span>
          <h3 class="card-title">Gestionar Invitados</h3>
        </div>
        <p class="card-description">Administrar base de datos de invitados</p>
        <router-link to="/invitados" class="card-action">
          Ver Invitados →
        </router-link>
      </div>

      <!-- Invitaciones -->
      <div class="action-card info">
        <div class="card-header">
          <span class="card-icon">📨</span>
          <h3 class="card-title">Invitaciones</h3>
        </div>
        <p class="card-description">Asignar invitados a eventos</p>
        <router-link to="/invitaciones" class="card-action">
          Gestionar →
        </router-link>
      </div>

      <!-- Gestionar Sedes -->
      <div class="action-card warning">
        <div class="card-header">
          <span class="card-icon">🏢</span>
          <h3 class="card-title">Gestionar Sedes</h3>
        </div>
        <p class="card-description">Administrar ubicaciones para eventos</p>
        <router-link to="/sedes" class="card-action">
          Ver Sedes →
        </router-link>
      </div>

      <!-- Gestionar Personal -->
      <div class="action-card secondary">
        <div class="card-header">
          <span class="card-icon">👨‍💼</span>
          <h3 class="card-title">Gestionar Personal</h3>
        </div>
        <p class="card-description">Administrar staff de ceremonial</p>
        <router-link to="/personal" class="card-action">
          Ver Personal →
        </router-link>
      </div>

    </div>
  </div>
</template>

<script>
export default {
  name: 'MainDashboard',
}
</script>
<style> 
*{
    margin:0;
    padding:0;
    box-sizing:border-box;
}
body {
    background-color: #f4f9f9ff;
    margin: 0;
    padding: 0;
}
</style>

<style scoped>
.dashboard-minimal {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  min-height: calc(100vh - 80px); /* Ajusta según la altura de tu navbar */
}

/* Header Minimalista */
.dashboard-header {
  margin-bottom: 3rem;
  text-align: center;
}

.page-title {
  font-size: 2.25rem;
  font-weight: 600;
  color: #1a202c;
  margin-bottom: 0.5rem;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #718096;
  margin: 0;
}

/* Grid de Acciones */
.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

/* Cards Minimalistas */
.action-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  transition: all 0.2s ease;
  position: relative;
  overflow: hidden;
}

.action-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: var(--card-color);
  transition: width 0.2s ease;
}

.action-card:hover::before {
  width: 6px;
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: var(--card-color);
}

/* Variantes de color */
.action-card.live { --card-color: #e53e3e; }
.action-card.primary { --card-color: #3182ce; }
.action-card.success { --card-color: #38a169; }
.action-card.info { --card-color: #00b5d8; }
.action-card.warning { --card-color: #d69e2e; }
.action-card.secondary { --card-color: #718096; }

/* Contenido de las cards */
.card-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.card-icon {
  font-size: 1.5rem;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--card-color);
  border-radius: 8px;
  color: white;
}

.card-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.card-description {
  color: #718096;
  line-height: 1.5;
  margin-bottom: 1.5rem;
  font-size: 0.95rem;
}

.card-action {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--card-color);
  text-decoration: none;
  font-weight: 500;
  font-size: 0.95rem;
  transition: gap 0.2s ease;
}

.card-action:hover {
  gap: 0.75rem;
}

/* Responsive */
@media (max-width: 768px) {
  .dashboard-minimal {
    padding: 1rem;
  }
  
  .page-title {
    font-size: 1.75rem;
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }
  
  .action-card {
    padding: 1.25rem;
  }
}

@media (max-width: 480px) {
  .card-header {
    flex-direction: column;
    text-align: center;
    gap: 0.5rem;
  }
  
  .card-icon {
    align-self: center;
  }
}
</style>