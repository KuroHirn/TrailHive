<template>
  <div>
    <h4>Manage Trek Staff</h4>
    <div class="input-group mb-3" style="max-width: 350px;">
      <input class="form-control" placeholder="Search by name, email or ID" v-model="searchQuery" />
      <button class="btn btn-primary" @click="fetchStaff">Search</button>
    </div>
    <div class="card p-4 mb-3">
      <h5>Add Staff</h5>
      <div class="row g-3">
        <div class="col-md-6"><input class="form-control" placeholder="Name" v-model="newStaff.name" /></div>
        <div class="col-md-6"><input class="form-control" placeholder="Email" v-model="newStaff.email" /></div>
        <div class="col-md-6"><input type="password" class="form-control" placeholder="Password" v-model="newStaff.password" /></div>
        <div class="col-md-5"><input class="form-control" placeholder="Contact" v-model="newStaff.contact" /></div>
        <div class="col-md-5"><button class="btn btn-success" @click="createStaff">Add</button></div>
      </div>
    </div>
    <table class="table table-bordered">
      <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Contact</th><th>Status</th></tr></thead>
      <tbody>
        <tr v-for="s in staffList" :key="s.id">
          <td>{{ s.id }}</td><td>{{ s.name }}</td><td>{{ s.email }}</td><td>{{ s.contact }}</td><td>{{ s.status }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AdminStaff',
  data() {
    return {
      staffList: [],
      searchQuery: '',
      newStaff: { name: '', email: '', password: '', contact: '' }
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchStaff() {
      const res = await axios.get(`http://localhost:5000/api/admin/staff?q=${this.searchQuery}`, this.authHeader())
      this.staffList = res.data
    },
    async createStaff() {
      await axios.post('http://localhost:5000/api/admin/staff', this.newStaff, this.authHeader())
      this.newStaff = { name: '', email: '', password: '', contact: '' }
      this.fetchStaff()
    }
  },
  mounted() {
    this.fetchStaff()
  }
}
</script>