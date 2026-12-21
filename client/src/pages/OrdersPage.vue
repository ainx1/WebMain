<script setup>
import { ref, watch, onBeforeMount } from 'vue';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { isSuperuser, canEdit, isAuthenticated } = storeToRefs(profileStore);

const orders = ref([]);
const users = ref([]);

const statuses = ['Новый', 'В обработке', 'Оплачен', 'Доставлен', 'Отменён'];

const orderToAdd = ref({
    customer_name: '',
    customer_phone: '',
    status: 'Новый',
    date: '',
    time: '',
});

const orderToEdit = ref({});

const loading = ref(false);
const stats = ref(null);

const filters = ref({
    id: '',
    customer: '',
    customer_name: '',
    customer_phone: '',
    status: '',
    date: '',
    time: '',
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
        id: '',
        customer: '',
        customer_name: '',
        customer_phone: '',
        status: '',
        date: '',
        time: '',
    };
}

async function fetchOrders() {
    loading.value = true;
    const r = await axios.get('/api/orders/', { params: getFilterParams() });
    orders.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/orders/stats/', { params: getFilterParams() });
    stats.value = r.data;
}

async function fetchUsers() {
    const r = await axios.get('/api/profile/users/');
    users.value = r.data;
}

async function onOrderAdd() {
    await axios.post('/api/orders/', {
        customer_name: orderToAdd.value.customer_name,
        customer_phone: orderToAdd.value.customer_phone,
        status: orderToAdd.value.status,
        date: orderToAdd.value.date || null,
        time: orderToAdd.value.time || null,
    });
    orderToAdd.value = {
        customer_name: '',
        customer_phone: '',
        status: 'Новый',
        date: '',
        time: '',
    };
    await fetchOrders();
    await fetchStats();
}

async function onRemoveClick(order) {
    await axios.delete(`/api/orders/${order.id}/`);
    await fetchOrders();
    await fetchStats();
}

function onOrderEditClick(order) {
    orderToEdit.value = { ...order };
}

async function onUpdateOrder() {
    await axios.put(`/api/orders/${orderToEdit.value.id}/`, {
        customer_name: orderToEdit.value.customer_name,
        customer_phone: orderToEdit.value.customer_phone,
        status: orderToEdit.value.status,
        date: orderToEdit.value.date || null,
        time: orderToEdit.value.time || null,
    });
    await fetchOrders();
    await fetchStats();
}

watch(isSuperuser, (val) => {
    if (val) {
        fetchUsers();
    }
});

watch(filters, () => {
    fetchOrders();
    fetchStats();
}, { deep: true });

onBeforeMount(() => {
    fetchOrders();
    fetchStats();
    if (isSuperuser.value) {
        fetchUsers();
    }
});
</script>

<template>
    <h2 class="mb-3">Заказы</h2>

    <form v-if="isAuthenticated" @submit.prevent.stop="onOrderAdd" class="mb-4">
        <div class="row g-2 align-items-center">
            <div class="col-md-3">
                <div class="form-floating">
                    <input
                        type="text"
                        class="form-control"
                        v-model="orderToAdd.customer_name"
                        placeholder="ФИО"
                        required
                    />
                    <label>ФИО покупателя</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="orderToAdd.customer_phone" placeholder="Телефон" />
                    <label>Телефон</label>
                </div>
            </div>
            <div v-if="canEdit" class="col-md-2">
                <div class="form-floating">
                    <select class="form-select" v-model="orderToAdd.status">
                        <option v-for="s in statuses" :key="s" :value="s">{{ s }}</option>
                    </select>
                    <label>Статус</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="date" class="form-control" v-model="orderToAdd.date" />
                    <label>Дата</label>
                </div>
            </div>
            <div class="col-md-2">
                <div class="form-floating">
                    <input type="time" class="form-control" v-model="orderToAdd.time" />
                    <label>Время</label>
                </div>
            </div>
            <div class="col-auto">
                <button class="btn btn-primary btn-lg">Добавить</button>
            </div>
        </div>
    </form>

    <div class="card card-body bg-light mb-3">
        <div class="row g-2 align-items-center">
            <div v-if="isSuperuser" class="col-md-2">
                <select class="form-select" v-model="filters.customer">
                    <option value="">Все юзеры</option>
                    <option v-for="u in users" :key="u.id" :value="u.id">{{ u.username }}</option>
                </select>
            </div>
            <div class="col-md-1">
            <input type="number" class="form-control" min="1" v-model="filters.id" placeholder="№" />
            </div>
            <div class="col-md-2">
                <input type="text" class="form-control" v-model="filters.customer_name" placeholder="ФИО..." />
            </div>
            <div class="col-md-2">
                <input type="text" class="form-control" v-model="filters.customer_phone" placeholder="Телефон..." />
            </div>
            <div class="col-md-2">
                <select class="form-select" v-model="filters.status">
                    <option value="">Все статусы</option>
                    <option v-for="s in statuses" :key="s" :value="s">{{ s }}</option>
                </select>
            </div>
            <div class="col-md-2">
                <input type="date" class="form-control" v-model="filters.date" />
            </div>
            <div class="col-md-1">
                <input type="time" class="form-control" v-model="filters.time" title="Время от" />
            </div>
            <div class="col-auto">
                <button class="btn btn-outline-secondary" @click="resetFilters">Сбросить</button>
            </div>
        </div>
    </div>

    <div v-if="stats" class="alert alert-light border d-flex flex-wrap gap-4 mb-3">
        <span><b>Всего записей:</b> {{ stats.count }}</span>
        <span v-if="stats.avg != null"><b>Средний ID:</b> {{ stats.avg.toFixed(1) }}</span>
        <span v-if="stats.min != null"><b>Мин. ID:</b> {{ stats.min }}</span>
        <span v-if="stats.max != null"><b>Макс. ID:</b> {{ stats.max }}</span>
    </div>

    <div v-if="loading">Загрузка данных...</div>
    <div v-for="item in orders" :key="item.id" class="item-row">
        <div>
            <b>№{{ item.id }} — {{ item.customer_name }}</b>
            <div v-if="isSuperuser" class="small text-muted">
                Пользователь: {{ item.customer_username || 'не указан' }}
            </div>
        </div>
        <div>{{ item.customer_phone || '—' }}</div>
        <div>{{ item.status || '—' }}</div>
        <div>{{ item.date || '—' }} {{ item.time }}</div>
        <div><b>{{ item.total_price }} ₽</b></div>
        <button
            v-if="canEdit"
            class="btn btn-success"
            @click="onOrderEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editOrderModal"
        >
            <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="canEdit" class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
        </button>
    </div>

    <div class="modal fade" id="editOrderModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">Редактировать заказ</h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body d-flex flex-column gap-3">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="orderToEdit.customer_name" placeholder="ФИО" />
                        <label>ФИО покупателя</label>
                    </div>
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="orderToEdit.customer_phone" placeholder="Телефон" />
                        <label>Телефон</label>
                    </div>
                    <div class="form-floating">
                        <select class="form-select" v-model="orderToEdit.status">
                            <option v-for="s in statuses" :key="s" :value="s">{{ s }}</option>
                        </select>
                        <label>Статус</label>
                    </div>
                    <div class="row g-2">
                        <div class="col">
                            <div class="form-floating">
                                <input type="date" class="form-control" v-model="orderToEdit.date" />
                                <label>Дата</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <input type="time" class="form-control" v-model="orderToEdit.time" />
                                <label>Время</label>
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
                        @click="onUpdateOrder"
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
    grid-template-columns: 2fr 1fr 1fr 1fr 110px auto auto;
    gap: 12px;
    align-items: center;
}
</style>