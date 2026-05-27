import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import CityView from '../views/CityView.vue'
import CaseDetailView from '../views/CaseDetailView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/city',
      name: 'city',
      component: CityView,
    },
    {
      path: '/case/:id',
      name: 'case-detail',
      component: CaseDetailView,
    },
  ],
})

export default router