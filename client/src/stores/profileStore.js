import { defineStore } from "pinia";
import { ref, computed, onBeforeMount } from 'vue';
import axios from 'axios';
import Cookies from "js-cookie";

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const userName = ref(null);

    const isSuperuser = ref(false);
    const role = ref(0);
    const totpActivated = ref(false);

    const canEdit = computed(() => isSuperuser.value || role.value === 2);

    async function fetchMe() {
    const r = await axios.get('/api/profile/me/');
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");

        isAuthenticated.value = r.data.is_authenticated;
        isSuperuser.value = r.data.is_authenticated ? r.data.is_superuser : false;
        userName.value = r.data.is_authenticated ? r.data.username : null;
        role.value = r.data.is_authenticated ? r.data.role : 0;
        totpActivated.value = r.data.is_authenticated ? r.data.totp_activated : false;
    }

    async function login(username, password) {
        await axios.post('/api/profile/login/', {
            username: username,
            password: password,
        });
        await fetchMe();
    }

    async function logout() {
        await axios.post("/api/profile/logout/");
        await fetchMe();
    }

    onBeforeMount(() => {
        fetchMe();
    });

    return {
        isAuthenticated,
        isSuperuser,
        userName,
        role,
        totpActivated,
        canEdit,

        fetchMe,
        login,
        logout,
    };
});

export default useProfileStore;