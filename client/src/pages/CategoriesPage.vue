<script setup>
import { ref, watch, onBeforeMount } from 'vue';
import axios from 'axios';

import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canEdit } = storeToRefs(profileStore);

const categories = ref([]);
const categoryToAdd = ref({ name: '' });
const categoryToEdit = ref({});

const categoryPictureRef = ref();
const categoryAddImageUrl = ref();

const categoryEditPictureRef = ref();
const categoryEditImageUrl = ref();

const selectedImageUrl = ref();
const loading = ref(false);
const stats = ref(null);

const filters = ref({ name: '' });

function getFilterParams() {
    const params = {};
    if (filters.value.name) params.name = filters.value.name;
    return params;
}

function resetFilters() {
    filters.value = { name: '' };
}

async function fetchCategories() {
    loading.value = true;
    const r = await axios.get('/api/categories/', { params: getFilterParams() });
    categories.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/categories/stats/', { params: getFilterParams() });
    stats.value = r.data;
}

function categoryAddPictureChange() {
    categoryAddImageUrl.value = URL.createObjectURL(categoryPictureRef.value.files[0]);
}

function categoryEditPictureChange() {
    categoryEditImageUrl.value = URL.createObjectURL(categoryEditPictureRef.value.files[0]);
}

async function onCategoryAdd() {
    const formData = new FormData();

    if (categoryPictureRef.value.files[0]) {
        formData.append('image', categoryPictureRef.value.files[0]);
    }
    formData.set('name', categoryToAdd.value.name);

    await axios.post('/api/categories/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    categoryToAdd.value = { name: '' };
    categoryPictureRef.value.value = '';
    categoryAddImageUrl.value = null;
    await fetchCategories();
    await fetchStats();
}

async function onRemoveClick(category) {
    await axios.delete(`/api/categories/${category.id}/`);
    await fetchCategories();
    await fetchStats();
}

function onCategoryEditClick(category) {
    categoryToEdit.value = { ...category };
    categoryEditImageUrl.value = category.image;
    categoryEditPictureRef.value.value = '';
}

async function onUpdateCategory() {
    const formData = new FormData();

    if (categoryEditPictureRef.value.files[0]) {
        formData.append('image', categoryEditPictureRef.value.files[0]);
    }
    formData.set('name', categoryToEdit.value.name);

    await axios.put(`/api/categories/${categoryToEdit.value.id}/`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    await fetchCategories();
    await fetchStats();
}

function onImageClick(imageUrl) {
    selectedImageUrl.value = imageUrl;
}

watch(filters, () => {
    fetchCategories();
    fetchStats();
}, { deep: true });

onBeforeMount(async () => {
    await fetchCategories();
    await fetchStats();
});
</script>

<template>
    <h2 class="mb-3">Категории</h2>

    <form v-if="canEdit" @submit.prevent.stop="onCategoryAdd" class="mb-4">
        <div class="row g-2 align-items-center">
            <div class="col">
                <div class="form-floating">
                    <input
                        type="text"
                        class="form-control"
                        v-model="categoryToAdd.name"
                        placeholder="Название категории"
                        required
                    />
                    <label>Название категории</label>
                </div>
            </div>
            <div class="col-auto">
                <input
                    class="form-control form-control-lg"
                    type="file"
                    ref="categoryPictureRef"
                    @change="categoryAddPictureChange"
                />
            </div>
            <div class="col-auto" v-if="categoryAddImageUrl">
                <img :src="categoryAddImageUrl" style="max-height: 60px;" alt="" />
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
    <div v-for="item in categories" :key="item.id" class="item-row">
        <div><b>{{ item.name }}</b></div>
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
            v-if="canEdit"
            class="btn btn-success"
            @click="onCategoryEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editCategoryModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="canEdit" class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
        </button>
    </div>

    <div class="modal fade" id="editCategoryModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Редактировать категорию</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body d-flex flex-column gap-3">
                    <div class="form-floating">
                        <input
                            type="text"
                            class="form-control"
                            v-model="categoryToEdit.name"
                            placeholder="Название категории"
                        />
                        <label>Название категории</label>
                    </div>
                    <div>
                        <label class="form-label small text-muted">Изображение</label>
                        <input
                            class="form-control"
                            type="file"
                            ref="categoryEditPictureRef"
                            @change="categoryEditPictureChange"
                        />
                    </div>
                    <div v-if="categoryEditImageUrl" class="text-center">
                        <img :src="categoryEditImageUrl" style="max-height: 120px;" alt="" />
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button
                        type="button"
                        class="btn btn-primary"
                        data-bs-dismiss="modal"
                        @click="onUpdateCategory"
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
</template>

<style scoped>
.item-row {
    padding: 0.75rem;
    margin: 0.5rem 0;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    display: grid;
    grid-template-columns: 1fr auto auto auto;
    gap: 12px;
    align-items: center;
}
</style>