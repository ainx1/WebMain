<script setup>
import { ref, watch, onBeforeMount } from 'vue';
import axios from 'axios';

import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canEdit } = storeToRefs(profileStore);

const components = ref([]);
const categories = ref([]);
const manufacturers = ref([]);

const componentPictureRef = ref();
const componentAddImageUrl = ref();

const componentEditPictureRef = ref();
const componentEditImageUrl = ref();

const selectedImageUrl = ref();
const loading = ref(false);
const stats = ref(null);

const filters = ref({
    name: '',
    description: '',
    category: '',
    manufacturer: '',
    price_min: '',
    price_max: '',
    stock_min: '',
    stock_max: '',
});

function getFilterParams() {
    const params = {};
    for (const [k, v] of Object.entries(filters.value)) {
        if (v !== '' && v !== null) params[k] = v;
    }
    return params;
}

function resetFilters() {
    filters.value = {
        name: '',
        description: '',
        category: '',
        manufacturer: '',
        price_min: '',
        price_max: '',
        stock_min: '',
        stock_max: '',
    };
}

const componentToAdd = ref({
    name: '',
    category: null,
    manufacturer: null,
    price: null,
    stock: null,
    description: '',
});
const componentToEdit = ref({});

async function fetchComponents() {
    loading.value = true;
    const r = await axios.get('/api/components/', { params: getFilterParams() });
    components.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/components/stats/', { params: getFilterParams() });
    stats.value = r.data;
}

async function fetchCategories() {
    const r = await axios.get('/api/categories/');
    categories.value = r.data;
}

async function fetchManufacturers() {
    const r = await axios.get('/api/manufacturers/');
    manufacturers.value = r.data;
}

function componentAddPictureChange() {
    componentAddImageUrl.value = URL.createObjectURL(componentPictureRef.value.files[0]);
}

function componentEditPictureChange() {
    componentEditImageUrl.value = URL.createObjectURL(componentEditPictureRef.value.files[0]);
}

async function onComponentAdd() {
    const formData = new FormData();

    if (componentPictureRef.value.files[0]) {
        formData.append('image', componentPictureRef.value.files[0]);
    }
    formData.set('name', componentToAdd.value.name);
    formData.set('category', componentToAdd.value.category ?? '');
    formData.set('manufacturer', componentToAdd.value.manufacturer ?? '');
    formData.set('price', componentToAdd.value.price ?? '');
    formData.set('stock', componentToAdd.value.stock ?? '');
    formData.set('description', componentToAdd.value.description ?? '');

    await axios.post('/api/components/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    componentToAdd.value = {
        name: '',
        category: null,
        manufacturer: null,
        price: null,
        stock: null,
        description: '',
    };
    componentPictureRef.value.value = '';
    componentAddImageUrl.value = null;
    await fetchComponents();
    await fetchStats();
}

async function onRemoveClick(component) {
    await axios.delete(`/api/components/${component.id}/`);
    await fetchComponents();
    await fetchStats();
}

function onComponentEditClick(component) {
    componentToEdit.value = {
        ...component,
        category: component.category?.id ?? null,
        manufacturer: component.manufacturer?.id ?? null,
    };
    componentEditImageUrl.value = component.image;
    componentEditPictureRef.value.value = '';
}

async function onUpdateComponent() {
    const formData = new FormData();

    if (componentEditPictureRef.value.files[0]) {
        formData.append('image', componentEditPictureRef.value.files[0]);
    }
    formData.set('name', componentToEdit.value.name);
    formData.set('category', componentToEdit.value.category ?? '');
    formData.set('manufacturer', componentToEdit.value.manufacturer ?? '');
    formData.set('price', componentToEdit.value.price ?? '');
    formData.set('stock', componentToEdit.value.stock ?? '');
    formData.set('description', componentToEdit.value.description ?? '');

    await axios.put(`/api/components/${componentToEdit.value.id}/`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    await fetchComponents();
    await fetchStats();
}

function onImageClick(imageUrl) {
    selectedImageUrl.value = imageUrl;
}

watch(filters, () => {
    fetchComponents();
    fetchStats();
}, { deep: true });

onBeforeMount(() => {
    fetchComponents();
    fetchCategories();
    fetchManufacturers();
    fetchStats();
});
</script>

<template>
    <h2 class="mb-3">Комплектующие</h2>

    <form v-if="canEdit" @submit.prevent.stop="onComponentAdd" class="mb-4">
        <div class="row g-2 mb-2">
            <div class="col-md-4">
                <div class="form-floating">
                    <input
                        type="text"
                        class="form-control"
                        v-model="componentToAdd.name"
                        placeholder="Наименование"
                        required
                    />
                    <label>Наименование</label>
                </div>
            </div>
            <div class="col-md-4">
                <div class="form-floating">
                    <select class="form-select" v-model="componentToAdd.category">
                        <option :value="null">— Не выбрано —</option>
                        <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                    </select>
                    <label>Категория</label>
                </div>
            </div>
            <div class="col-md-4">
                <div class="form-floating">
                    <select class="form-select" v-model="componentToAdd.manufacturer">
                        <option :value="null">— Не выбрано —</option>
                        <option v-for="m in manufacturers" :key="m.id" :value="m.id">{{ m.name }}</option>
                    </select>
                    <label>Производитель</label>
                </div>
            </div>
        </div>
        <div class="row g-2 align-items-center">
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="number" class="form-control" min="0" v-model="componentToAdd.price" placeholder="Цена" />
                    <label>Цена</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="number" class="form-control" min="0" v-model="componentToAdd.stock" placeholder="Остаток" />
                    <label>Остаток</label>
                </div>
            </div>
            <div class="col">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="componentToAdd.description" placeholder="Описание" />
                    <label>Описание</label>
                </div>
            </div>
            <div class="col-auto">
                <input
                    class="form-control form-control-lg"
                    type="file"
                    ref="componentPictureRef"
                    @change="componentAddPictureChange"
                />
            </div>
            <div class="col-auto" v-if="componentAddImageUrl">
                <img :src="componentAddImageUrl" style="max-height: 60px;" alt="" />
            </div>
            <div class="col-auto">
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div class="card card-body bg-light mb-3">
        <div class="row g-2 mb-2">
            <div class="col-md-3">
                <input type="text" class="form-control" v-model="filters.name" placeholder="Наименование..." />
            </div>
            <div class="col-md-3">
                <input type="text" class="form-control" v-model="filters.description" placeholder="Описание..." />
            </div>
            <div class="col-md-3">
                <select class="form-select" v-model="filters.category">
                    <option value="">Все категории</option>
                    <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
            </div>
            <div class="col-md-3">
                <select class="form-select" v-model="filters.manufacturer">
                    <option value="">Все производители</option>
                    <option v-for="m in manufacturers" :key="m.id" :value="m.id">{{ m.name }}</option>
                </select>
            </div>
        </div>
        <div class="row g-2 align-items-center">
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.price_min" placeholder="Цена от" />
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.price_max" placeholder="Цена до" />
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.stock_min" placeholder="Остаток от" />
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.stock_max" placeholder="Остаток до" />
            </div>
            <div class="col-auto">
                <button class="btn btn-outline-secondary" @click="resetFilters">Сбросить</button>
            </div>
            <div class="col-auto">
                <a href="/api/components/generate-excel/" class="btn btn-outline-success">
                    <i class="bi bi-file-earmark-excel"></i> Скачать Excel
                </a>
            </div>
        </div>
    </div>

    <div v-if="stats" class="alert alert-light border d-flex flex-wrap gap-4 mb-3">
        <span><b>Всего:</b> {{ stats.count }}</span>
        <span v-if="stats.avg_price != null"><b>Средняя цена:</b> {{ Math.round(stats.avg_price) }} ₽</span>
        <span v-if="stats.min_price != null"><b>Мин. цена:</b> {{ stats.min_price }} ₽</span>
        <span v-if="stats.max_price != null"><b>Макс. цена:</b> {{ stats.max_price }} ₽</span>
        <span v-if="stats.avg_stock != null"><b>Средний остаток:</b> {{ stats.avg_stock.toFixed(1) }} шт.</span>
    </div>

    <div v-if="loading">Загрузка данных...</div>
    <div v-for="item in components" :key="item.id" class="item-row">
        <div>
            <b>{{ item.name }}</b>
            <div class="small text-muted">{{ item.description }}</div>
        </div>
        <div>{{ item.category?.name || '—' }}</div>
        <div>{{ item.manufacturer?.name || '—' }}</div>
        <div>{{ item.price != null ? `${item.price} ₽` : '—' }}</div>
        <div>{{ item.stock != null ? `${item.stock} шт.` : '—' }}</div>
        <div class="image-cell">
            <img
                v-if="item.image"
                :src="item.image"
                style="max-height: 60px; max-width: 80px; object-fit: contain; cursor: pointer;"
                alt=""
                @click="onImageClick(item.image)"
                data-bs-toggle="modal"
                data-bs-target="#imagePreviewModal"
            />
        </div>
        <button
            v-if="canEdit"
            class="btn btn-success"
            @click="onComponentEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editComponentModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="canEdit" class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
        </button>
    </div>

    <div class="modal fade" id="editComponentModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Редактировать комплектующее</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body d-flex flex-column gap-3">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="componentToEdit.name" placeholder="Наименование" />
                        <label>Наименование</label>
                    </div>
                    <div class="form-floating">
                        <select class="form-select" v-model="componentToEdit.category">
                            <option :value="null">— Не выбрано —</option>
                            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                        </select>
                        <label>Категория</label>
                    </div>
                    <div class="form-floating">
                        <select class="form-select" v-model="componentToEdit.manufacturer">
                            <option :value="null">— Не выбрано —</option>
                            <option v-for="m in manufacturers" :key="m.id" :value="m.id">{{ m.name }}</option>
                        </select>
                        <label>Производитель</label>
                    </div>
                    <div class="row g-2">
                        <div class="col">
                            <div class="form-floating">
                                <input type="number" class="form-control" min="0" v-model="componentToEdit.price" placeholder="Цена" />
                                <label>Цена</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <input type="number" class="form-control" min="0" v-model="componentToEdit.stock" placeholder="Остаток" />
                                <label>Остаток</label>
                            </div>
                        </div>
                    </div>
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="componentToEdit.description" placeholder="Описание" />
                        <label>Описание</label>
                    </div>
                    <div>
                        <label class="form-label small text-muted">Изображение</label>
                        <input
                            class="form-control"
                            type="file"
                            ref="componentEditPictureRef"
                            @change="componentEditPictureChange"
                        />
                    </div>
                    <div v-if="componentEditImageUrl" class="text-center">
                        <img :src="componentEditImageUrl" style="max-height: 120px;" alt="" />
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button
                        type="button"
                        class="btn btn-primary"
                        data-bs-dismiss="modal"
                        @click="onUpdateComponent"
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
    grid-template-columns: 2fr 1fr 1fr 100px 70px 80px auto auto;
    gap: 12px;
    align-items: center;
}

.image-cell {
    display: flex;
    justify-content: center;
}
</style>