import { createRouter, createWebHistory } from 'vue-router'
// <-- AHORA SÍ SE USARÁN
import EventosVista from '../components/EventosVista.vue'
import EventoDetalle from '../components/EventoDetalle.vue'
import EventoEditar from '../components/EventoEditar.vue'
import DireccionesVista from '@/components/DireccionesVista.vue'
import DireccionDetalle from '@/components/DireccionDetalle.vue'
import PersonalVista from '../components/PersonalVista.vue' 
import PersonalDetalle from '../components/PersonalDetalle.vue' 
import SedesVista from '../components/SedesVista.vue' 
import SedeDetalle from '../components/SedeDetalle.vue' 
import SedeForm from '../components/SedeForm.vue' 
import IngresosVista from '../components/IngresosVista.vue' 
import IngresoDetalle from '../components/IngresoDetalle.vue' 
import RolesVista from '../components/RolesVista.vue' 
import RolDetalle from '../components/RolDetalle.vue' 
import UsuariosVista from '../components/UsuariosVista.vue'
import UsuarioDetalle from '../components/UsuarioDetalle.vue'
import InvitadosVista from '../components/InvitadosVista.vue' 
import InvitadoDetalle from '../components/InvitadoDetalle.vue'
import EventoCrear from '../components/EventoCrear.vue' 
import InvitadoCrear from '../components/InvitadoCrear.vue' 
import Dashboard from '../components/Dashboard.vue'
import InvitacionesList from '../components/InvitacionesList.vue'
import NuevaInvitacion from '../components/NuevaInvitacion.vue'
import PersonalCrear from '../components/PersonalCrear.vue'
import AcreditarAsistencia from '../components/AcreditarAsistencia.vue'
import ReporteEvento from '../components/ReporteEvento.vue'
import Login from '../views/Login.vue'
import RegistrarStaffEvento from '../components/RegistrarStaffEvento.vue'

console.log('✅ Router cargado con Eventos y EventoDetalle')

const routes = [
  // 🆕 RUTA DE LOGIN (sin protección)
  { 
    path: '/login', 
    name: 'Login', 
    component: Login 
  },
  
  // 🛡️ PROTEGER TODAS ESTAS RUTAS
  { 
    path: '/', 
    name: 'Dashboard', 
    component: Dashboard,
    meta: { requiresAuth: true }
  },
  { 
    path: '/eventos', 
    component: EventosVista,
    meta: { requiresAuth: true }
  },
  { 
    path: '/eventos/:id', 
    component: EventoDetalle,
    meta: { requiresAuth: true }
  },
  { 
    path: '/eventos/editar/:id', 
    component: EventoEditar,
    meta: { requiresAuth: true }
  },
  { 
    path: '/direcciones', 
    name: 'ListadoDirecciones', 
    component: DireccionesVista,
    meta: { requiresAuth: true }
  },
  { 
    path: '/direcciones/:id', 
    name: 'DetalleDireccion', 
    component: DireccionDetalle,
    meta: { requiresAuth: true }
  },
  { 
    path: '/personal', 
    name: 'ListadoPersonal', 
    component: PersonalVista,
    meta: { requiresAuth: true }
  },
  { 
    path: '/personal/:id', 
    name: 'DetallePersonal', 
    component: PersonalDetalle,
    meta: { requiresAuth: true }
  },
  { 
    path: '/sedes', 
    name: 'ListadoSedes', 
    component: SedesVista,
    meta: { requiresAuth: true }
  },
  { 
    path: '/sedes/:id', 
    name: 'DetalleSede', 
    component: SedeDetalle,
    meta: { requiresAuth: true }
  },
  { 
    path: '/sedes/crear', 
    name: 'CrearSede', 
    component: SedeForm,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/sedes/editar/:id',
    name: 'EditarSede',
    component: SedeForm,
    props: true,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/ingresos', 
    name: 'ListadoIngresos', 
    component: IngresosVista,
    meta: { requiresAuth: true }
  },
  { 
    path: '/ingresos/:id', 
    name: 'DetalleIngreso', 
    component: IngresoDetalle,
    meta: { requiresAuth: true }
  },
  
  // 🚫 RUTAS SOLO PARA ADMINISTRADORES
  { 
    path: '/roles', 
    name: 'ListadoRoles', 
    component: RolesVista,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/roles/:id', 
    name: 'DetalleRol', 
    component: RolDetalle,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/usuarios', 
    name: 'ListadoUsuarios', 
    component: UsuariosVista,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/usuarios/:id', 
    name: 'DetalleUsuario', 
    component: UsuarioDetalle,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  
  { 
    path: '/invitados', 
    name: 'ListadoInvitados', 
    component: InvitadosVista,
    meta: { requiresAuth: true }
  },
  { 
    path: '/invitados/:id', 
    name: 'DetalleInvitado', 
    component: InvitadoDetalle,
    meta: { requiresAuth: true }
  },
  { 
    path: '/eventos/crear', 
    name: 'CrearEvento', 
    component: EventoCrear,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/invitados/crear', 
    name: 'CrearInvitado', 
    component: InvitadoCrear,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/invitaciones', 
    name: 'ListadoInvitaciones', 
    component: InvitacionesList,
    meta: { requiresAuth: true }
  },
  { 
    path: '/invitaciones/crear', 
    name: 'CrearInvitacion', 
    component: NuevaInvitacion,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  { 
    path: '/personal/crear',
    name: 'PersonalCrear',
    component: PersonalCrear,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },
  
  // 🎫 ACREDITACIÓN - Para ambos roles
  { 
    path: '/acreditacion', 
    name: 'AcreditarAsistencia',  
    component: AcreditarAsistencia,
    meta: { requiresAuth: true }  // Ambos pueden acceder
  },
  
  // 📊 REPORTES - Solo Admin
  { 
    path: '/reportes',
    name: 'ReporteEvento',
    component: ReporteEvento,
    meta: { requiresAuth: true, requiresAdmin: true }  // 🆕 SOLO ADMIN
  },

  {
  path: '/registrar-staff',
  name: 'RegistrarStaff',
  component: RegistrarStaffEvento,
  meta: { requiresAuth: true, requiresAdmin: true }  // Solo para administradores
}
]

// Crear el objeto router
const router = createRouter({
  history: createWebHistory(),
  routes
})

// 🛡️ GUARD DE NAVEGACIÓN MEJORADO - Protege las rutas
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const usuario = JSON.parse(localStorage.getItem('usuario') || '{}')
  
  // Si la ruta requiere autenticación y no hay token, redirigir a login
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } 
  // Si la ruta requiere Admin y el usuario NO es Administrador
  else if (to.meta.requiresAdmin && usuario.rol !== 'Administrador') {
    alert('❌ Acceso denegado: Solo los administradores pueden acceder a esta página')
    next('/')  // Redirigir al dashboard
  }
  // Si ya está autenticado y trata de ir a login, redirigir al dashboard
  else if (to.path === '/login' && token) {
    next('/')
  }
  // En cualquier otro caso, permitir la navegación
  else {
    next()
  }
})

export default router