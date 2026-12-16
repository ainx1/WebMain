<script setup>
import { ref, watch, onBeforeMount } from 'vue';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canEdit } = storeToRefs(profileStore);

const manufacturers = ref([]);
const manufacturerToAdd = ref({ name: '', country: '' });
const manufacturerToEdit = ref({});

const loading = ref(false);
const stats = ref(null);

const filters = ref({ name: '', country: '' });

function getFilterParams() {
    const params = {};
    for (const [k, v] of Object.entries(filters.value)) {
        if (v !== '' && v !== null) params[k] = v;
    }
    return params;
}

function resetFilters() {
    filters.value = { name: '', country: '' };
}

async function fetchManufacturers() {
    loading.value = true;
    const r = await axios.get('/api/manufacturers/', { params: getFilterParams() });
    manufacturers.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/manufacturers/stats/', { params: getFilterParams() });
    stats.value = r.data;
}

async function onManufacturerAdd() {
    await axios.post('/api/manufacturers/', {
        name: manufacturerToAdd.value.name,
        country: manufacturerToAdd.value.country,
    });
    manufacturerToAdd.value = { name: '', country: '' };
    await fetchManufacturers();
    await fetchStats();
}

async function onRemoveClick(manufacturer) {
    await axios.delete(`/api/manufacturers/${manufacturer.id}/`);
    await fetchManufacturers();
    await fetchStats();
}

function onManufacturerEditClick(manufacturer) {
    manufacturerToEdit.value = { ...manufacturer };
}

async function onUpdateManufacturer() {
    await axios.put(`/api/manufacturers/${manufacturerToEdit.value.id}/`, {
        name: manufacturerToEdit.value.name,
        country: manufacturerToEdit.value.country,
    });
    await fetchManufacturers();
    await fetchStats();
}

watch(filters, () => {
    fetchManufacturers();
    fetchStats();
}, { deep: true });

onBeforeMount(async () => {
    await fetchManufacturers();
    await fetchStats();
});
</script>

<template>
    <h2 class="mb-3">Производители</h2>

    <form v-if="canEdit" @submit.prevent.stop="onManufacturerAdd" class="mb-4">
        <div class="row g-2 align-items-center">
            <div class="col">
                <div class="form-floating">
                    <input
                        type="text"
                        class="form-control"
                        v-model="manufacturerToAdd.name"
                        placeholder="Название"
                        required
                    />
                    <label>Название производителя</label>
                </div>
            </div>
            <div class="col">
                <div class="form-floating">
                    <input
                        type="text"
                        class="form-control"
                        v-model="manufacturerToAdd.country"
                        placeholder="Страна"
                    />
                    <label>Страна</label>
                </div>
            </div>
            <div class="col-auto">
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div class="row g-2 mb-3 align-items-center">
        <div class="col-md-4">
            <input type="text" class="form-control" v-model="filters.name" placeholder="Фильтр по названию..." />
        </div>
        <div class="col-md-4">
            <input type="text" class="form-control" v-model="filters.country" placeholder="Фильтр по стране..." />
        </div>
        <div class="col-auto">
            <button class="btn btn-outline-secondary" @click="resetFilters">Сбросить</button>
        </div>
    </div>

    <div v-if="stats" class="alert alert-light border d-flex flex-wrap gap-4 mb-3">
        <span><b>Всего записей:</b> {{ stats.count }}</span>
        <span v-if="stats.avg != null"><b>Средний ID:</b> {{ stats.avg.toFixed(1) }}</span>
        <span v-if="stats.min != null"><b>Мин. ID:</b> {{ stats.min }}</span>
        <span v-if="stats.max != null"><b>Макс. ID:</b> {{ stats.max }}</span>
    </div>

    <div v-if="loading">Загрузка данных...</div>
    <div v-for="item in manufacturers" :key="item.id" class="item-row">
        <div><b>{{ item.name }}</b></div>
        <div class="text-muted">{{ item.country || '—' }}</div>
        <button
            v-if="canEdit"
            class="btn btn-success"
            @click="onManufacturerEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editManufacturerModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="canEdit" class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
        </button>
    </div>

    <div class="modal fade" id="editManufacturerModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Редактировать производителя</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body d-flex flex-column gap-3">
                    <div class="form-floating">
                        <input
                            type="text"
                            class="form-control"
                            v-model="manufacturerToEdit.name"
                            placeholder="Название"
                        />
                        <label>Название производителя</label>
                    </div>
                    <div class="form-floating">
                        <input
                            type="text"
                            class="form-control"
                            v-model="manufacturerToEdit.country"
                            placeholder="Страна"
                        />
                        <label>Страна</label>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button
                        type="button"
                        class="btn btn-primary"
                        data-bs-dismiss="modal"
                        @click="onUpdateManufacturer"
                    >
                        Сохранить
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.item-row {
    padding: 0.75rem;
    margin: 0.5rem 0;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    display: grid;
    grid-template-columns: 1fr 1fr auto auto;
    gap: 12px;
    align-items: center;
}
</style>