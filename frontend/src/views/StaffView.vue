<template>
  <div>
    <header class="d-flex justify-content-between align-items-center bg-light px-4 py-3 border-bottom">
      <h2 class="mb-0">Staff Dashboard</h2>
      <button class="btn btn-danger btn-sm" @click="logout">Logout</button>
    </header>
    <main class="p-4">
      <h4>My Assigned Treks</h4>
      <div class="row">
        <div class="col-md-6" v-for="trek in treks" :key="trek.id">
          <div class="card p-4 mb-3">
            <h5>{{ trek.name }} <span class="badge bg-light text-primary">{{ trek.status }}</span></h5>
            <p>{{ trek.location }} - {{ trek.difficulty }} - {{ trek.duration_days }} days</p>
            <p>Registered: {{ trek.registered_count }} / Slots left: {{ trek.available_slots }}</p>

            <div v-if="trek.status !== 'Started' && trek.status !== 'Completed'">
              <div class="input-group mb-2" style="max-width: 200px;">
                <input type="number" class="form-control" v-model="trek.available_slots" />
                <button class="btn btn-primary" @click="updateSlots(trek)">Update Slots</button>
              </div>

              <button class="btn btn-sm btn-success me-2" @click="setStatus(trek, 'Open')">Set Open</button>
              <button class="btn btn-sm btn-warning me-2" @click="setStatus(trek, 'Closed')">Set Closed</button>
              <button class="btn btn-sm btn-primary me-2" @click="markStarted(trek)">Mark Started</button>
            </div>
            <button class="btn btn-sm btn-danger me-2" v-if="trek.status !== 'Completed'" @click="markComplete(trek)">Mark Completed</button>
            <button class="btn btn-sm btn-primary" @click="viewParticipants(trek)">View Participants</button>

            <ul class="mt-2" v-if="selectedTrekId === trek.id">
              <li v-for="p in participants" :key="p.booking_id">
                {{ p.user_name }} - {{ p.user_email }}
              </li>
              <li class="text-muted" v-if="participants.length === 0">No bookings yet.</li>
            </ul>
          </div>
        </div>
        <p v-if="treks.length === 0" class="text-muted">No treks assigned to you yet.</p>
      </div>
    </main>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'StaffView',
  data() {
    return {
      treks: [],
      participants: [],
      selectedTrekId: null
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchTreks() {
      const res = await axios.get('http://localhost:5000/api/staff/treks', this.authHeader())
      this.treks = res.data
    },
    async updateSlots(trek) {
      await axios.put(`http://localhost:5000/api/staff/treks/${trek.id}`,
        { available_slots: trek.available_slots }, this.authHeader())
      this.fetchTreks()
    },
    async setStatus(trek, status) {
      await axios.put(`http://localhost:5000/api/staff/treks/${trek.id}`, { status }, this.authHeader())
      this.fetchTreks()
    },
    async markStarted(trek) {
      await axios.post(`http://localhost:5000/api/staff/treks/${trek.id}/start`, {}, this.authHeader())
      this.fetchTreks()
    },
    async markComplete(trek) {
      await axios.post(`http://localhost:5000/api/staff/treks/${trek.id}/complete`, {}, this.authHeader())
      this.fetchTreks()
    },
    async viewParticipants(trek) {
      this.selectedTrekId = trek.id
      const res = await axios.get(`http://localhost:5000/api/staff/treks/${trek.id}/participants`, this.authHeader())
      this.participants = res.data
    },
    logout() {
      localStorage.removeItem('token')
      localStorage.removeItem('role')
      localStorage.removeItem('name')
      this.$router.push('/login')
    }
  },
  mounted() {
    if (!localStorage.getItem('token') || localStorage.getItem('role') !== 'staff') {
      this.$router.push('/login')
      return
    }
    this.fetchTreks()
  }
}
</script>
