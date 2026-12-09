<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';

const orderItems = ref([]);
const orders = ref([]);
const components = ref([]);

const itemToAdd = ref({
    order: null,
    product: null,
    quantity: 1,
    price: null,
});
const itemToEdit = ref({});

async function fetchOrderItems() {
    const r = await axios.get('/api/order-items/');
    orderItems.value = r.data;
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
        order: itemToAdd.value.order || null,
        product: itemToAdd.value.product || null,
        quantity: itemToAdd.value.quantity !== '' && itemToAdd.value.quantity !== null ? itemToAdd.value.quantity : null,
        price: itemToAdd.value.price !== '' && itemToAdd.value.price !== null ? itemToAdd.value.price : null,
    });
    itemToAdd.value = { order: null, product: null, quantity: 1, price: null };
    await fetchOrderItems();
}

async function onRemoveClick(item) {
    await axios.delete(`/api/order-items/${item.id}/`);
    await fetchOrderItems();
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
        order: itemToEdit.value.order || null,
        product: itemToEdit.value.product || null,
        quantity: itemToEdit.value.quantity !== '' && itemToEdit.value.quantity !== null ? itemToEdit.value.quantity : null,
        price: itemToEdit.value.price !== '' && itemToEdit.value.price !== null ? itemToEdit.value.price : null,
    });
    await fetchOrderItems();
}

onBeforeMount(async () => {
    await Promise.all([fetchOrderItems(), fetchOrders(), fetchComponents()]);
});
</script>

<template>
    <h2 class="mb-3">Товары в заказах</h2>

    <form @submit.prevent.stop="onItemAdd" class="mb-4">
        <div class="row g-2 align-items-center">
            <div class="col-md-3">
                <div class="form-floating">
                    <select class="form-select" v-model="itemToAdd.order">
                        <option :value="null">— Не выбрано —</option>
                        <option v-for="o in orders" :key="o.id" :value="o.id">
                            Заказ №{{ o.id }} — {{ o.customer_name }}
                        </option>
                    </select>
                    <label>Заказ</label>
                </div>
            </div>
            <div class="col-md-4">
                <div class="form-floating">
                    <select class="form-select" v-model="itemToAdd.product">
                        <option :value="null">— Не выбрано —</option>
                        <option v-for="c in components" :key="c.id" :value="c.id">
                            {{ c.name }}
                        </option>
                    </select>
                    <label>Комплектующее</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="number" class="form-control" v-model="itemToAdd.quantity" placeholder="Кол-во" required />
                    <label>Кол-во</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="number" class="form-control" v-model="itemToAdd.price" placeholder="Цена" />
                    <label>Цена</label>
                </div>
            </div>
            <div class="col-auto">
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div v-for="item in orderItems" :key="item.id" class="item-row">
        <div>
            <b>{{ item.order ? `Заказ №${item.order.id} (${item.order.customer_name})` : '—' }}</b>
        </div>
        <div>{{ item.product?.name || '—' }}</div>
        <div>{{ item.quantity != null ? `${item.quantity} шт.` : '—' }}</div>
        <div>{{ item.price != null ? `${item.price} ₽` : '—' }}</div>
        <button
            class="btn btn-success"
            @click="onItemEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editOrderItemModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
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
                                {{ c.name }}
                            </option>
                        </select>
                        <label>Комплектующее</label>
                    </div>
                    <div class="row g-2">
                        <div class="col">
                            <div class="form-floating">
                                <input type="number" class="form-control" v-model="itemToEdit.quantity" placeholder="Кол-во" />
                                <label>Кол-во</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <input type="number" class="form-control" v-model="itemToEdit.price" placeholder="Цена" />
                                <label>Цена</label>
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