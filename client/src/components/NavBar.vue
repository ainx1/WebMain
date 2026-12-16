<script setup>
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
    isAuthenticated,
    userName,
    isSuperuser,
    canEdit
} = storeToRefs(profileStore)

async function onLogoutButtonClick() {
   profileStore.logout();
}

</script>

<template>
    
<nav class="navbar navbar-expand-sm bg-body-tertiary">
  <div class="container">
      <router-link class="navbar-brand" to="/">SND</router-link>
    <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse w-100 justify-content-between" id="navbarNav">
      <ul class="navbar-nav align-items-xl-center text-nowrap">        
        <li class="nav-item">
          <router-link class="nav-link" to="/categories">Категории</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/manufacturers">Производители</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/components">Комплектующие</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/orders">Заказы</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/order-items">Товары в заказах</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/pc-builds">Сборки ПК</router-link>
        </li>
        <li class="nav-item" v-if="canEdit">
          <router-link class="nav-link" to="/totp">TOTP</router-link>
        </li>
        <li class="nav-item">
            <router-link class="nav-link" to="/login">Login</router-link>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="/admin" v-if="isSuperuser">Admin</a>
        </li>
      </ul>
        
      <div>
        Профиль: {{ userName }}
        <button v-if="isAuthenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">
            Выйти
        </button>
      </div>
    </div>
  </div>
</nav>
    
</template>