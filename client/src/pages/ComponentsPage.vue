<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';

const components = ref([]);
const categories = ref([]);
const manufacturers = ref([]);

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
    const r = await axios.get('/api/components/');
    components.value = r.data;
}

async function fetchCategories() {
    const r = await axios.get('/api/categories/');
    categories.value = r.data;
}

async function fetchManufacturers() {
    const r = await axios.get('/api/manufacturers/');
    manufacturers.value = r.data;
}

async function onComponentAdd() {
    await axios.post('/api/components/', {
        name: componentToAdd.value.name,
        category: componentToAdd.value.category || null,
        manufacturer: componentToAdd.value.manufacturer || null,
        price: componentToAdd.value.price !== '' && componentToAdd.value.price !== null ? componentToAdd.value.price : null,
        stock: componentToAdd.value.stock !== '' && componentToAdd.value.stock !== null ? componentToAdd.value.stock : null,
        description: componentToAdd.value.description,
    });
    componentToAdd.value = {
        name: '',
        category: null,
        manufacturer: null,
        price: null,
        stock: null,
        description: '',
    };
    await fetchComponents();
}

async function onRemoveClick(component) {
    await axios.delete(`/api/components/${component.id}/`);
    await fetchComponents();
}

function onComponentEditClick(component) {
    componentToEdit.value = {
        ...component,
        category: component.category?.id ?? null,
        manufacturer: component.manufacturer?.id ?? null,
    };
}

async function onUpdateComponent() {
    await axios.put(`/api/components/${componentToEdit.value.id}/`, {
        name: componentToEdit.value.name,
        category: componentToEdit.value.category || null,
        manufacturer: componentToEdit.value.manufacturer || null,
        price: componentToEdit.value.price !== '' && componentToEdit.value.price !== null ? componentToEdit.value.price : null,
        stock: componentToEdit.value.stock !== '' && componentToEdit.value.stock !== null ? componentToEdit.value.stock : null,
        description: componentToEdit.value.description,
    });
    await fetchComponents();
}

onBeforeMount(async () => {
    await Promise.all([fetchComponents(), fetchCategories(), fetchManufacturers()]);
});
</script>

<template>
    <h2 class="mb-3">Комплектующие</h2>

    <form @submit.prevent.stop="onComponentAdd" class="mb-4">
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
                    <input type="number" class="form-control" v-model="componentToAdd.price" placeholder="Цена" />
                    <label>Цена</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="number" class="form-control" v-model="componentToAdd.stock" placeholder="Остаток" />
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
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div v-for="item in components" :key="item.id" class="item-row">
        <div>
            <b>{{ item.name }}</b>
            <div class="small text-muted">{{ item.description }}</div>
        </div>
        <div>{{ item.category?.name || '—' }}</div>
        <div>{{ item.manufacturer?.name || '—' }}</div>
        <div>{{ item.price != null ? `${item.price} ₽` : '—' }}</div>
        <div>{{ item.stock != null ? `${item.stock} шт.` : '—' }}</div>
        <button
            class="btn btn-success"
            @click="onComponentEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editComponentModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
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
                                <input type="number" class="form-control" v-model="componentToEdit.price" placeholder="Цена" />
                                <label>Цена</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <input type="number" class="form-control" v-model="componentToEdit.stock" placeholder="Остаток" />
                                <label>Остаток</label>
                            </div>
                        </div>
                    </div>
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="componentToEdit.description" placeholder="Описание" />
                        <label>Описание</label>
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
</template>

<style scoped>
.item-row {
    padding: 0.75rem;
    margin: 0.5rem 0;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    display: grid;
    grid-template-columns: 2fr 1fr 1fr auto auto auto auto;
    gap: 12px;
    align-items: center;
}
</style>