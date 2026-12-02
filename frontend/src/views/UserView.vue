<template>
  <div v-if="allowed">
    <header class="d-flex justify-content-between align-items-center bg-light px-4 py-3 border-bottom">
      <h2 class="mb-0">Trekker Dashboard</h2>
      <button class="btn btn-danger btn-sm" @click="logout">Logout</button>
    </header>
    <nav class="nav nav-tabs">
      <button class="nav-link" :class="{ active: activeTab === 'browse' }" @click="activeTab = 'browse'">Browse Treks</button>
      <button class="nav-link" :class="{ active: activeTab === 'bookings' }" @click="activeTab = 'bookings'">My Bookings</button>
      <button class="nav-link" :class="{ active: activeTab === 'profile' }" @click="activeTab = 'profile'">Profile</button>
      <button class="nav-link" :class="{ active: activeTab === 'export' }" @click="activeTab = 'export'">Export History</button>
    </nav>
    <main class="p-4">
      <UserBrowseTreks v-if="activeTab === 'browse'" />
      <UserBookings v-if="activeTab === 'bookings'" />
      <UserProfile v-if="activeTab === 'profile'" />
      <UserExport v-if="activeTab === 'export'" />
    </main>
  </div>
</template>

<script>
import UserBrowseTreks from '../components/UserBrowseTreks.vue'
import UserBookings from '../components/UserBookings.vue'
import UserProfile from '../components/UserProfile.vue'
import UserExport from '../components/UserExport.vue'

export default {
  name: 'UserView',
  components: { UserBrowseTreks, UserBookings, UserProfile, UserExport },
  data() {
    return {
      activeTab: 'browse',
      allowed: !!localStorage.getItem('token') && localStorage.getItem('role') === 'user'
    }
  },
  mounted() {
    if (!this.allowed) {
      this.$router.push('/login')
    }
  },
  methods: {
    logout() {
      localStorage.removeItem('token')
      localStorage.removeItem('role')
      localStorage.removeItem('name')
      this.$router.push('/login')
    }
  }
}
</script>
