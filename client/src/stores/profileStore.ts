import { defineStore } from 'pinia'
import { ref, onBeforeMount } from 'vue'
import axios from 'axios'
import Cookies from 'js-cookie'

const useProfileStore = defineStore('profileStore', () => {
    const isAuthenticated = ref(false)
    const userName = ref<string | null>(null)
    const isSuperuser = ref(false)
    const isTeacher = ref(false)
    const avatar_url = ref<string | null>(null)

    async function fetchMe() {
        const r = await axios.get('/api/profile/me/')
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken')
        isAuthenticated.value = r.data.is_authenticated
        userName.value = r.data.is_authenticated ? r.data.username : null
        isSuperuser.value = r.data.is_authenticated ? r.data.is_superuser : false
        isTeacher.value = r.data.is_authenticated && r.data.role === 1
        avatar_url.value = r.data.is_authenticated ? r.data.avatar_url : null
    }

    async function login(username: string, password: string) {
        await axios.post('/api/profile/login/', { username, password })
        await fetchMe()
    }

    async function logout() {
        await axios.post('/api/profile/logout/')
        await fetchMe()
    }

    onBeforeMount(() => {
        fetchMe()
    })

    return {
        isAuthenticated,
        userName,
        isSuperuser,
        isTeacher,
        fetchMe,
        login,
        logout,
        avatar_url
    }
})

export default useProfileStore