<template>
  <div>
    <h4>Manage Treks</h4>

    <div class="input-group mb-3" style="max-width: 350px;">
      <input class="form-control" placeholder="Search by name, location or ID" v-model="searchQuery" />
      <button class="btn btn-primary" @click="fetchTreks">Search</button>
    </div>

    <div class="card p-4 mb-3">
      <h5>Create Trek</h5>
      <div class="row g-3">
        <div class="col-md-6"><input class="form-control" placeholder="Name" v-model="newTrek.name" /></div>
        <div class="col-md-6"><input class="form-control" placeholder="Location" v-model="newTrek.location" /></div>
        <div class="col-md-5">
          <select class="form-control" v-model="newTrek.difficulty">
            <option>Easy</option>
            <option>Moderate</option>
            <option>Hard</option>
          </select>
        </div>
        <div class="col-md-5"><input type="number" class="form-control" placeholder="Days" v-model="newTrek.duration_days" /></div>
        <div class="col-md-5"><input type="number" class="form-control" placeholder="Slots" v-model="newTrek.available_slots" /></div>
        <div class="col-md-6"><input type="date" class="form-control" v-model="newTrek.start_date" /></div>
        <div class="col-md-6"><input type="date" class="form-control" v-model="newTrek.end_date" /></div>
        <div class="col-md-6"><button class="btn btn-success" @click="createTrek">Create</button></div>
      </div>
    </div>

    <table class="table table-bordered">
      <thead>
        <tr><th>ID</th><th>Name</th><th>Location</th><th>Status</th><th>Slots</th><th>Staff</th><th>Actions</th></tr>
      </thead>
      <tbody>
        <tr v-for="trek in treks" :key="trek.id">
          <td>{{ trek.id }}</td>
          <td>{{ trek.name }}</td>
          <td>{{ trek.location }}</td>
          <td>{{ trek.status }}</td>
          <td>{{ trek.available_slots }}</td>
          <td>{{ trek.assigned_staff_name || '-' }}</td>
          <td>
            <select class="form-control form-control-sm mb-2" v-model="assignChoice[trek.id]">
              <option disabled value="">Assign staff...</option>
              <option v-for="s in staffList" :key="s.id" :value="s.id">{{ s.name }}</option>
            </select>
            <button class="btn btn-sm btn-primary me-1" @click="assignStaff(trek.id)">Assign</button>
            <button class="btn btn-sm btn-success me-1" @click="setStatus(trek.id, 'Open')">Open</button>
            <button class="btn btn-sm btn-danger" @click="deleteTrek(trek.id)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AdminTreks',
  data() {
    return {
      treks: [],
      staffList: [],
      searchQuery: '',
      assignChoice: {},
      newTrek: {
        name: '', location: '', difficulty: 'Easy', duration_days: 1,
        available_slots: 10, start_date: '', end_date: ''
      }
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchTreks() {
      const res = await axios.get(
        `http://localhost:5000/api/admin/treks?q=${this.searchQuery}`,
        this.authHeader()
      )
      this.treks = res.data
      for (const trek of this.treks) {
        if (!this.assignChoice[trek.id]) this.assignChoice[trek.id] = ''
      }
    },
    async fetchStaff() {
      const res = await axios.get('http://localhost:5000/api/admin/staff', this.authHeader())
      this.staffList = res.data
    },
    async createTrek() {
      await axios.post('http://localhost:5000/api/admin/treks', this.newTrek, this.authHeader())
      this.newTrek = { name: '', location: '', difficulty: 'Easy', duration_days: 1, available_slots: 10, start_date: '', end_date: '' }
      this.fetchTreks()
    },
    async setStatus(trekId, status) {
      await axios.put(`http://localhost:5000/api/admin/treks/${trekId}`, { status }, this.authHeader())
      this.fetchTreks()
    },
    async deleteTrek(trekId) {
      await axios.delete(`http://localhost:5000/api/admin/treks/${trekId}`, this.authHeader())
      this.fetchTreks()
    },
    async assignStaff(trekId) {
      const staffId = this.assignChoice[trekId]
      if (!staffId) return
      await axios.post(`http://localhost:5000/api/admin/treks/${trekId}/assign`, { staff_id: staffId }, this.authHeader())
      this.fetchTreks()
    }
  },
  mounted() {
    this.fetchTreks()
    this.fetchStaff()
  }
}
</script>