<template>
  <NavigationBar />
  
  <router-view /> 

  <AppFooter />
</template>


<script>
// 🟢 PASO 1: IMPORTAR el componente (Asegúrate que la ruta sea correcta)
import NavigationBar from './components/NavigationBar.vue'; 
import AppFooter from './components/AppFooter.vue'; 

export default {
  name: 'App',
  components: {
    // 🟢 PASO 2: REGISTRAR el componente para que Vue sepa qué es
    NavigationBar, 
    AppFooter
  }
}
</script>

<style>
/* Estilos globales (si los tienes) */
</style>