<template>
  <div>
    <h4>Manage Users</h4>
    <div class="input-group mb-3" style="max-width: 350px;">
      <input class="form-control" placeholder="Search by name, email or ID" v-model="searchQuery" />
      <button class="btn btn-primary" @click="fetchUsers">Search</button>
    </div>
    <table class="table table-bordered">
      <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th>Action</th></tr></thead>
      <tbody>
        <tr v-for="u in users" :key="u.id">
          <td>{{ u.id }}</td><td>{{ u.name }}</td><td>{{ u.email }}</td><td>{{ u.role }}</td><td>{{ u.status }}</td>
          <td>
            <button class="btn btn-sm btn-warning" @click="toggleBlacklist(u.id)">
              {{ u.status === 'active' ? 'Blacklist' : 'Reactivate' }}
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AdminUsers',
  data() {
    return {
      users: [],
      searchQuery: ''
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchUsers() {
      const res = await axios.get(
        `http://localhost:5000/api/admin/users?q=${this.searchQuery}`,
        this.authHeader()
      )
      this.users = res.data
    },
    async toggleBlacklist(userId) {
      await axios.post(`http://localhost:5000/api/admin/users/${userId}/blacklist`, {}, this.authHeader())
      this.fetchUsers()
    }
  },
  mounted() {
    this.fetchUsers()
  }
}
</script>
