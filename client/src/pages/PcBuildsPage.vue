<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';

const pcBuilds = ref([]);
const components = ref([]);

const loading = ref(false);

const buildToAdd = ref({
    name: '',
    product: [],
});

const buildToEdit = ref({
    name: '',
    product: [],
});

async function fetchPcBuilds() {
    loading.value = true;
    const r = await axios.get('/api/pc-builds/');
    pcBuilds.value = r.data;
    loading.value = false;
}

async function fetchComponents() {
    const r = await axios.get('/api/components/');
    components.value = r.data;
}

async function onBuildAdd() {
    await axios.post('/api/pc-builds/', {
        name: buildToAdd.value.name,
        product: buildToAdd.value.product,
    });
    buildToAdd.value = { name: '', product: [] };
    await fetchPcBuilds();
}

async function onRemoveClick(build) {
    await axios.delete(`/api/pc-builds/${build.id}/`);
    await fetchPcBuilds();
}

function onBuildEditClick(build) {
    buildToEdit.value = {
        ...build,
        product: build.product ? build.product.map((p) => p.id) : [],
    };
}

async function onUpdateBuild() {
    await axios.put(`/api/pc-builds/${buildToEdit.value.id}/`, {
        name: buildToEdit.value.name,
        product: buildToEdit.value.product,
    });
    await fetchPcBuilds();
}

onBeforeMount(() => {
    fetchPcBuilds();
    fetchComponents();
});
</script>

<template>
    <h2 class="mb-3">Шаблоны сборок ПК</h2>

    <form @submit.prevent.stop="onBuildAdd" class="mb-4">
        <div class="row g-2 align-items-start">
            <div class="col-md-4">
                <div class="form-floating">
                    <input
                        type="text"
                        class="form-control"
                        v-model="buildToAdd.name"
                        placeholder="Название сборки"
                        required
                    />
                    <label>Название сборки</label>
                </div>
            </div>
            
            <div class="col">
                <label class="form-label small text-muted mb-1">Комплектующие (зажми Ctrl для выбора нескольких)</label>
                <select class="form-select" multiple v-model="buildToAdd.product">
                    <option v-for="c in components" :key="c.id" :value="c.id">
                        {{ c.name }}
                    </option>
                </select>
            </div>
            <div class="col-auto">
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div v-if="loading">Загрузка данных...</div>
    <div v-for="item in pcBuilds" :key="item.id" class="item-row">
        <div><b>{{ item.name }}</b></div>
        <div>
            <span v-if="item.product && item.product.length">
                {{ item.product.map((p) => p.name).join(', ') }}
            </span>
            <span v-else class="text-muted">Комплектующие не выбраны</span>
        </div>
        <button
            class="btn btn-success"
            @click="onBuildEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editPcBuildModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
        </button>
    </div>

    <div class="modal fade" id="editPcBuildModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Редактировать сборку</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body d-flex flex-column gap-3">
                    <div class="form-floating">
                        <input
                            type="text"
                            class="form-control"
                            v-model="buildToEdit.name"
                            placeholder="Название сборки"
                        />
                        <label>Название сборки</label>
                    </div>
                    <div>
                        <label class="form-label small text-muted">Комплектующие (зажми Ctrl для выбора нескольких)</label>
                        <select class="form-select" multiple size="5" v-model="buildToEdit.product">
                            <option v-for="c in components" :key="c.id" :value="c.id">
                                {{ c.name }}
                            </option>
                        </select>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button
                        type="button"
                        class="btn btn-primary"
                        data-bs-dismiss="modal"
                        @click="onUpdateBuild"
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
    grid-template-columns: 1fr 2fr auto auto;
    gap: 12px;
    align-items: center;
}
</style>