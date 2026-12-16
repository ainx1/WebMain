import MainPage from '@/pages/MainPage.vue'
import LoginPage from '@/pages/LoginPage.vue'

import CategoriesPage from '@/pages/CategoriesPage.vue'
import ManufacturersPage from '@/pages/ManufacturersPage.vue'
import ComponentsPage from '@/pages/ComponentsPage.vue'
import OrdersPage from '@/pages/OrdersPage.vue'
import OrderItemsPage from '@/pages/OrderItemsPage.vue'
import PcBuildsPage from '@/pages/PcBuildsPage.vue'
import TOTPPage from '@/pages/TOTPPage.vue'

import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: "active",
  routes: [
    {
      path: '/',
      component: MainPage,
    },
    {
      path: '/login',
      component: LoginPage,
    },
    {
      path: '/categories',
      component: CategoriesPage,
    },
    {
      path: '/manufacturers',
      component: ManufacturersPage,
    },
    {
      path: '/components',
      component: ComponentsPage,
    },
    {
      path: '/orders',
      component: OrdersPage,
    },
    {
      path: '/order-items',
      component: OrderItemsPage,
    },
    {
      path: '/pc-builds',
      component: PcBuildsPage,
    },
    {
      path: '/totp',
      component: TOTPPage,
    },
  ],
})

export default router
