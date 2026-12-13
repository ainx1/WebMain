<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';

const categories = ref([]);
const categoryToAdd = ref({ name: '' });
const categoryToEdit = ref({});

const loading = ref(false);

async function fetchCategories() {
    loading.value = true;
    const r = await axios.get('/api/categories/');
    categories.value = r.data;
    loading.value = false;
}

async function onCategoryAdd() {
    await axios.post('/api/categories/', {
        name: categoryToAdd.value.name,
    });
    categoryToAdd.value = { name: '' };
    await fetchCategories();
}

async function onRemoveClick(category) {
    await axios.delete(`/api/categories/${category.id}/`);
    await fetchCategories();
}

function onCategoryEditClick(category) {
    categoryToEdit.value = { ...category };
}

async function onUpdateCategory() {
    await axios.put(`/api/categories/${categoryToEdit.value.id}/`, {
        name: categoryToEdit.value.name,
    });
    await fetchCategories();
}

onBeforeMount(async () => {
    await fetchCategories();
});
</script>

<template>
    <h2 class="mb-3">Категории</h2>

    <form @submit.prevent.stop="onCategoryAdd" class="mb-4">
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
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div v-if="loading">Загрузка данных...</div>
    <div v-for="item in categories" :key="item.id" class="item-row">
        <div><b>{{ item.name }}</b></div>
        <button
            class="btn btn-success"
            @click="onCategoryEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editCategoryModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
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
                <div class="modal-body">
                    <div class="form-floating">
                        <input
                            type="text"
                            class="form-control"
                            v-model="categoryToEdit.name"
                            placeholder="Название категории"
                        />
                        <label>Название категории</label>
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
</template>

<style scoped>
.item-row {
    padding: 0.75rem;
    margin: 0.5rem 0;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    display: grid;
    grid-template-columns: 1fr auto auto;
    gap: 12px;
    align-items: center;
}
</style>