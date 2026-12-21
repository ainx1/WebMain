<script setup>
import { ref, watch, onBeforeMount, computed } from 'vue';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canEdit, isAuthenticated } = storeToRefs(profileStore);

const orderItems = ref([]);
const orders = ref([]);
const components = ref([]);

const loading = ref(false);
const stats = ref(null);

const itemToAdd = ref({
    order: null,
    product: null,
    quantity: 1,
});
const itemToEdit = ref({});

const selectedProduct = computed(() => {
    return components.value.find((c) => c.id === itemToAdd.value.product);
});

const newOrders = computed(() => {
    return orders.value.filter((o) => o.status === 'Новый');
});

const filters = ref({
    order: '',
    product: '',
    quantity_min: '',
    quantity_max: '',
    price_min: '',
    price_max: '',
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
        order: '',
        product: '',
        quantity_min: '',
        quantity_max: '',
        price_min: '',
        price_max: '',
    };
}

async function fetchOrderItems() {
    loading.value = true;
    const r = await axios.get('/api/order-items/', { params: getFilterParams() });
    orderItems.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/order-items/stats/', { params: getFilterParams() });
    stats.value = r.data;
}

async function fetchOrders() {
    const r = await axios.get('/api/orders/');
    orders.value = r.data;
}

async function fetchComponents() {
    const r = await axios.get('/api/components/');
    components.value = r.data;
}

async function onItemAdd() {
    await axios.post('/api/order-items/', {
        order: itemToAdd.value.order,
        product: itemToAdd.value.product,
        quantity: itemToAdd.value.quantity,
    });
    itemToAdd.value = { order: null, product: null, quantity: 1 };
    await fetchOrderItems();
    await fetchStats();
    await fetchComponents();
}

async function onRemoveClick(item) {
    await axios.delete(`/api/order-items/${item.id}/`);
    await fetchOrderItems();
    await fetchStats();
    await fetchComponents();
}

function onItemEditClick(item) {
    itemToEdit.value = {
        ...item,
        order: item.order?.id ?? null,
        product: item.product?.id ?? null,
    };
}

async function onUpdateItem() {
    await axios.put(`/api/order-items/${itemToEdit.value.id}/`, {
        order: itemToEdit.value.order,
        product: itemToEdit.value.product,
        quantity: itemToEdit.value.quantity === '' ? null : itemToEdit.value.quantity,
    });
    await fetchOrderItems();
    await fetchStats();
    await fetchComponents();
}

watch(filters, () => {
    fetchOrderItems();
    fetchStats();
}, { deep: true });

onBeforeMount(() => {
    fetchOrderItems();
    fetchStats();
    fetchOrders();
    fetchComponents();
});
</script>

<template>
    <h2 class="mb-3">Товары в заказах</h2>

    <form v-if="isAuthenticated" @submit.prevent.stop="onItemAdd" class="mb-4">
        <div class="row g-2 align-items-center">
            <div class="col-md-3">
                <div class="form-floating">
                    <select class="form-select" v-model="itemToAdd.order">
                        <option :value="null">— Не выбрано —</option>
                        <option v-for="o in newOrders" :key="o.id" :value="o.id">
                            Заказ №{{ o.id }} — {{ o.customer_name }}
                        </option>
                    </select>
                    <label>Заказ</label>
                </div>
            </div>
            <div class="col-md-4">
                <div class="form-floating">
                    <select class="form-select" v-model="itemToAdd.product" required>
                        <option :value="null">— Не выбрано —</option>
                        <option v-for="c in components" :key="c.id" :value="c.id">
                            {{ c.name }} — {{ c.price }} ₽ (ост: {{ c.stock }} шт.)
                        </option>
                    </select>
                    <label>Комплектующее</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="input-group input-group-lg">
                    <button
                        type="button"
                        class="btn btn-outline-secondary"
                        @click="itemToAdd.quantity--"
                        :disabled="itemToAdd.quantity <= 1"
                    >-</button>
                    <input
                        type="number"
                        class="form-control text-center"
                        min="1"
                        :max="selectedProduct?.stock"
                        v-model="itemToAdd.quantity"
                        required
                    />
                    <button
                        type="button"
                        class="btn btn-outline-secondary"
                        @click="itemToAdd.quantity++"
                        :disabled="!selectedProduct || itemToAdd.quantity >= selectedProduct.stock"
                    >+</button>
                </div>
            </div>
            <div class="col-auto">
                <button
                    class="btn btn-primary btn-lg"
                    :disabled="!itemToAdd.order || !selectedProduct || selectedProduct.stock <= 0 || itemToAdd.quantity > selectedProduct.stock"
                >
                    Добавить
                </button>
            </div>
        </div>
    </form>

    <div class="card card-body bg-light mb-3">
        <div class="row g-2 mb-2">
            <div class="col-md-6">
                <select class="form-select" v-model="filters.order">
                    <option value="">Все заказы</option>
                    <option v-for="o in orders" :key="o.id" :value="o.id">
                        Заказ №{{ o.id }} — {{ o.customer_name }}
                    </option>
                </select>
            </div>
            <div class="col-md-6">
                <select class="form-select" v-model="filters.product">
                    <option value="">Все комплектующие</option>
                    <option v-for="c in components" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
            </div>
        </div>
        <div class="row g-2 align-items-center">
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.quantity_min" placeholder="Кол-во от" />
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.quantity_max" placeholder="Кол-во до" />
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.price_min" placeholder="Цена от" />
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control" min="0" v-model="filters.price_max" placeholder="Цена до" />
            </div>
            <div class="col-auto">
                <button class="btn btn-outline-secondary" @click="resetFilters">Сбросить</button>
            </div>
        </div>
    </div>

    <div v-if="stats" class="alert alert-light border d-flex flex-wrap gap-4 mb-3">
        <span><b>Всего позиций:</b> {{ stats.count }}</span>
        <span v-if="stats.avg_quantity != null"><b>Среднее кол-во:</b> {{ stats.avg_quantity.toFixed(1) }} шт.</span>
        <span v-if="stats.max_quantity != null"><b>Макс. кол-во:</b> {{ stats.max_quantity }} шт.</span>
        <span v-if="stats.avg_price != null"><b>Средняя цена:</b> {{ Math.round(stats.avg_price) }} ₽</span>
        <span v-if="stats.min_price != null"><b>Мин. цена:</b> {{ stats.min_price }} ₽</span>
        <span v-if="stats.max_price != null"><b>Макс. цена:</b> {{ stats.max_price }} ₽</span>
    </div>
    
    <div v-if="loading">Загрузка данных...</div>
    <div v-for="item in orderItems" :key="item.id" class="item-row">
        <div>
            <b>{{ item.order ? `Заказ №${item.order.id} (${item.order.customer_name})` : '—' }}</b>
        </div>
        <div>{{ item.product?.name || '—' }}</div>
        <div>{{ item.quantity != null ? `${item.quantity} шт.` : '—' }}</div>
        <div>{{ item.price != null ? `${item.price} ₽` : '—' }}</div>
        <button
            v-if="canEdit"
            class="btn btn-success"
            @click="onItemEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editOrderItemModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="canEdit" class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
        </button>
    </div>

    <div class="modal fade" id="editOrderItemModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Редактировать позицию заказа</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body d-flex flex-column gap-3">
                    <div class="form-floating">
                        <select class="form-select" v-model="itemToEdit.order">
                            <option :value="null">— Не выбрано —</option>
                            <option v-for="o in orders" :key="o.id" :value="o.id">
                                Заказ №{{ o.id }} — {{ o.customer_name }}
                            </option>
                        </select>
                        <label>Заказ</label>
                    </div>
                    <div class="form-floating">
                        <select class="form-select" v-model="itemToEdit.product">
                            <option :value="null">— Не выбрано —</option>
                                <option v-for="c in components" :key="c.id" :value="c.id">
                                    {{ c.name }} — {{ c.price }} ₽ (ост: {{ c.stock }} шт.)
                                </option>
                        </select>
                        <label>Комплектующее</label>
                    </div>
                    <div class="row g-2">
                        <div class="col">
                            <div class="form-floating">
                                <input type="number" class="form-control" min="1" v-model="itemToEdit.quantity" placeholder="Кол-во" />
                                <label>Кол-во</label>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button
                        type="button"
                        class="btn btn-primary"
                        data-bs-dismiss="modal"
                        @click="onUpdateItem"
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
    grid-template-columns: 2fr 2fr auto auto auto auto;
    gap: 12px;
    align-items: center;
}
</style>