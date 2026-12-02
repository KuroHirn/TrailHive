<template>
  <div v-if="allowed">
    <header class="d-flex justify-content-between align-items-center bg-light px-4 py-3 border-bottom">
      <h2 class="mb-0">Admin Dashboard</h2>
      <button class="btn btn-danger btn-sm" @click="logout">Logout</button>
    </header>
    <nav class="nav nav-tabs">
      <button class="nav-link" :class="{ active: activeTab === 'overview' }" @click="activeTab = 'overview'">Overview</button>
      <button class="nav-link" :class="{ active: activeTab === 'treks' }" @click="activeTab = 'treks'">Treks</button>
      <button class="nav-link" :class="{ active: activeTab === 'staff' }" @click="activeTab = 'staff'">Staff</button>
      <button class="nav-link" :class="{ active: activeTab === 'users' }" @click="activeTab = 'users'">Users</button>
      <button class="nav-link" :class="{ active: activeTab === 'bookings' }" @click="activeTab = 'bookings'">Bookings</button>
    </nav>
    <main class="p-4">
      <AdminOverview v-if="activeTab === 'overview'" />
      <AdminTreks v-if="activeTab === 'treks'" />
      <AdminStaff v-if="activeTab === 'staff'" />
      <AdminUsers v-if="activeTab === 'users'" />
      <AdminBookings v-if="activeTab === 'bookings'" />
    </main>
  </div>
</template>

<script>
import AdminOverview from '../components/AdminOverview.vue'
import AdminTreks from '../components/AdminTreks.vue'
import AdminStaff from '../components/AdminStaff.vue'
import AdminUsers from '../components/AdminUsers.vue'
import AdminBookings from '../components/AdminBookings.vue'

export default {
  name: 'AdminView',
  components: { AdminOverview, AdminTreks, AdminStaff, AdminUsers, AdminBookings },
  data() {
    return {
      activeTab: 'overview',
      allowed: !!localStorage.getItem('token') && localStorage.getItem('role') === 'admin'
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
