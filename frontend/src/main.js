// Archivo: src/main.js

import { createApp } from 'vue'
import App from './App.vue'
// Esta ruta apunta a src/router/index.js (automático)
import router from './router' 

console.log('✅ Vue se está montando...')

createApp(App).use(router).mount('#app')