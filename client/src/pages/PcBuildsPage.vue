<script setup>
import { ref, watch, onBeforeMount } from 'vue';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canEdit } = storeToRefs(profileStore);

const pcBuilds = ref([]);
const components = ref([]);

const buildPictureRef = ref();
const buildAddImageUrl = ref();

const buildEditPictureRef = ref();
const buildEditImageUrl = ref();

const selectedImageUrl = ref();
const loading = ref(false);
const stats = ref(null);

const albumBuild = ref(null);
const albumFilesRef = ref();

const buildToAdd = ref({
    name: '',
    product: [],
});

const buildToEdit = ref({
    name: '',
    product: [],
});

const filters = ref({ name: '', product: '' });

function getFilterParams() {
    const params = {};
    for (const [k, v] of Object.entries(filters.value)) {
        if (v !== '' && v !== null) params[k] = v;
    }
    return params;
}

function resetFilters() {
    filters.value = { name: '', product: '' };
}

async function fetchPcBuilds() {
    loading.value = true;
    const r = await axios.get('/api/pc-builds/', { params: getFilterParams() });
    pcBuilds.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/pc-builds/stats/', { params: getFilterParams() });
    stats.value = r.data;
}

async function fetchComponents() {
    const r = await axios.get('/api/components/');
    components.value = r.data;
}

function buildAddPictureChange() {
    buildAddImageUrl.value = URL.createObjectURL(buildPictureRef.value.files[0]);
}

function buildEditPictureChange() {
    buildEditImageUrl.value = URL.createObjectURL(buildEditPictureRef.value.files[0]);
}

async function onBuildAdd() {
    const formData = new FormData();

    if (buildPictureRef.value.files[0]) {
        formData.append('image', buildPictureRef.value.files[0]);
    }
    formData.set('name', buildToAdd.value.name);
    for (const id of buildToAdd.value.product) {
        formData.append('product', id);
    }

    await axios.post('/api/pc-builds/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    buildToAdd.value = { name: '', product: [] };
    buildPictureRef.value.value = '';
    buildAddImageUrl.value = null;
    await fetchPcBuilds();
    await fetchStats();
}

async function onRemoveClick(build) {
    await axios.delete(`/api/pc-builds/${build.id}/`);
    await fetchPcBuilds();
    await fetchStats();
}

function onBuildEditClick(build) {
    buildToEdit.value = {
        ...build,
        product: build.product.map((p) => p.id),
    };
    buildEditImageUrl.value = build.image;
    buildEditPictureRef.value.value = '';
}

async function onUpdateBuild() {
    const formData = new FormData();

    if (buildEditPictureRef.value.files[0]) {
        formData.append('image', buildEditPictureRef.value.files[0]);
    }
    formData.set('name', buildToEdit.value.name);
    for (const id of buildToEdit.value.product) {
        formData.append('product', id);
    }

    await axios.put(`/api/pc-builds/${buildToEdit.value.id}/`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    await fetchPcBuilds();
    await fetchStats();
}

function onImageClick(imageUrl) {
    selectedImageUrl.value = imageUrl;
}

function onAlbumOpen(build) {
    albumBuild.value = build;
}

async function onAlbumPhotosAdd() {
    for (const file of albumFilesRef.value.files) {
        const formData = new FormData();
        formData.append('image', file);
        formData.set('pc_build', albumBuild.value.id);

        await axios.post('/api/pc-build-images/', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
    }
    albumFilesRef.value.value = '';
    await fetchPcBuilds();
    albumBuild.value = pcBuilds.value.find((b) => b.id === albumBuild.value.id);
}

async function onAlbumPhotoDelete(photo) {
    await axios.delete(`/api/pc-build-images/${photo.id}/`);
    await fetchPcBuilds();
    albumBuild.value = pcBuilds.value.find((b) => b.id === albumBuild.value.id);
}

watch(filters, () => {
    fetchPcBuilds();
    fetchStats();
}, { deep: true });

onBeforeMount(() => {
    fetchPcBuilds();
    fetchStats();
    fetchComponents();
});
</script>

<template>
    <h2 class="mb-3">Шаблоны сборок ПК</h2>

    <form v-if="canEdit" @submit.prevent.stop="onBuildAdd" class="mb-4">
        <div class="row g-2 align-items-start">
            <div class="col-md-5">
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

            <div class="col-12 order-last">
                <label class="form-label small text-muted mb-1">Комплектующие</label>
                <select class="form-select" multiple size="4" v-model="buildToAdd.product">
                    <option v-for="c in components" :key="c.id" :value="c.id">
                        {{ c.name }}
                    </option>
                </select>
            </div>
            <div class="col">
                <input
                    class="form-control form-control-lg"
                    type="file"
                    ref="buildPictureRef"
                    @change="buildAddPictureChange"
                />
            </div>
            <div class="col-auto" v-if="buildAddImageUrl">
                <img :src="buildAddImageUrl" style="max-height: 60px;" alt="" />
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
            <select class="form-select" v-model="filters.product">
                <option value="">Все комплектующие</option>
                <option v-for="c in components" :key="c.id" :value="c.id">{{ c.name }}</option>
            </select>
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
    <div v-for="item in pcBuilds" :key="item.id" class="item-row">
        <div><b>{{ item.name }}</b></div>
        <div>
            <span v-if="item.product.length">
                {{ item.product.map((p) => p.name).join(', ') }}
            </span>
            <span v-else class="text-muted">Комплектующие не выбраны</span>
        </div>
        <div v-show="item.image">
            <img
                :src="item.image"
                style="max-height: 60px; cursor: pointer;"
                alt=""
                @click="onImageClick(item.image)"
                data-bs-toggle="modal"
                data-bs-target="#imagePreviewModal"
            />
        </div>
        <button
            class="btn btn-info text-white"
            @click="onAlbumOpen(item)"
            data-bs-toggle="modal"
            data-bs-target="#albumModal"
        >
            <i class="bi bi-images"></i> {{ item.images.length }}
        </button>
        <button
            v-if="canEdit"
            class="btn btn-success"
            @click="onBuildEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editPcBuildModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="canEdit" class="btn btn-danger" @click="onRemoveClick(item)">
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
                    <div>
                        <label class="form-label small text-muted">Изображение</label>
                        <input
                            class="form-control"
                            type="file"
                            ref="buildEditPictureRef"
                            @change="buildEditPictureChange"
                        />
                    </div>
                    <div v-if="buildEditImageUrl" class="text-center">
                        <img :src="buildEditImageUrl" style="max-height: 120px;" alt="" />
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

    <div class="modal fade" id="imagePreviewModal" tabindex="-1">
        <div class="modal-dialog modal-lg modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Просмотр изображения</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body text-center">
                    <img v-if="selectedImageUrl" :src="selectedImageUrl" class="img-fluid" alt="" />
                </div>
            </div>
        </div>
    </div>

    <div class="modal fade" id="albumModal" tabindex="-1">
        <div class="modal-dialog modal-lg">
            <div class="modal-content" v-if="albumBuild">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Альбом: {{ albumBuild.name }}</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <div v-if="albumBuild.images.length" class="d-flex flex-wrap gap-3 mb-3">
                        <div v-for="photo in albumBuild.images" :key="photo.id" class="position-relative">
                            <img :src="photo.image" style="height: 150px;" class="rounded" alt="" />
                            <button
                                v-if="canEdit"
                                class="btn btn-danger btn-sm position-absolute top-0 end-0 m-1"
                                @click="onAlbumPhotoDelete(photo)"
                            >
                                <i class="bi bi-x"></i>
                            </button>
                        </div>
                    </div>
                    <div v-else class="text-muted mb-3">Фотографий пока нет</div>

                    <form v-if="canEdit" @submit.prevent.stop="onAlbumPhotosAdd" class="d-flex gap-2">
                        <input
                            class="form-control"
                            type="file"
                            multiple
                            required
                            ref="albumFilesRef"
                        />
                        <button class="btn btn-primary">Загрузить</button>
                    </form>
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
    grid-template-columns: 1fr 2fr auto auto auto auto;
    gap: 12px;
    align-items: center;
}
</style>