<script setup>
import axios from 'axios';
import { ref } from 'vue';
import QrcodeVue from 'qrcode.vue';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();

const totp_url = ref("");
const key = ref("");
const status = ref("");

async function onGenerateClick() {
    const r = await axios.post("/api/profile/refresh-totp/");
    totp_url.value = r.data.url;
}

async function checkKey() {
    const r = await axios.post("/api/profile/validate-totp/", {
        key: key.value,
    });
    status.value = r.data.status;
    await profileStore.fetchMe();
}
</script>

<template>
    <div style="display: grid; gap: 12px; max-width: 400px;" class="mt-4 mx-auto text-center">
        <h2>TOTP</h2>

        <button @click="onGenerateClick" class="btn btn-primary w-100">
            Сгенерировать код
        </button>

        <div v-if="totp_url" class="d-flex justify-content-center my-2">
            <QrcodeVue :size="300" :value="totp_url" />
        </div>

        <div class="d-flex gap-2">
            <input
                class="form-control"
                type="text"
                v-model="key"
                placeholder="Введите 6-значный код"
            />
            <button @click="checkKey" class="btn btn-success">Проверить</button>
        </div>

        <div v-if="status">Статус: <b>{{ status }}</b></div>
    </div>
</template>


<style scoped></style>