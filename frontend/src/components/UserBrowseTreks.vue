<template>
  <div>
    <h4>Browse Open Treks</h4>
    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <select class="form-control" v-model="filters.difficulty">
          <option value="">All difficulties</option>
          <option>Easy</option>
          <option>Moderate</option>
          <option>Hard</option>
        </select>
      </div>
      <div class="col-md-6"><input class="form-control" placeholder="Location" v-model="filters.location" /></div>
      <div class="col-md-6"><input type="number" class="form-control" placeholder="Max days" v-model="filters.max_duration" /></div>
      <div class="col-md-6"><button class="btn btn-primary" @click="fetchTreks">Apply Filters</button></div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div class="row">
      <div class="col-md-6" v-for="trek in treks" :key="trek.id">
        <div class="card p-4 mb-3">
          <h5>{{ trek.name }}</h5>
          <p>{{ trek.location }} - {{ trek.difficulty }} - {{ trek.duration_days }} days</p>
          <p>Slots left: {{ trek.available_slots }}</p>
          <button class="btn btn-primary" :disabled="trek.available_slots <= 0" @click="bookTrek(trek)">
            {{ trek.available_slots <= 0 ? 'Full' : 'Book' }}
          </button>
        </div>
      </div>
      <p v-if="treks.length === 0" class="text-muted">No open treks match your filters.</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'UserBrowseTreks',
  data() {
    return {
      treks: [],
      filters: { difficulty: '', location: '', max_duration: '' },
      message: '',
      error: ''
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchTreks() {
      const res = await axios.get(
        `http://localhost:5000/api/user/treks?difficulty=${this.filters.difficulty}&location=${this.filters.location}&max_duration=${this.filters.max_duration}`,
        this.authHeader()
      )
      this.treks = res.data
    },
    async bookTrek(trek) {
      this.message = ''
      this.error = ''
      try {
        await axios.post(`http://localhost:5000/api/user/treks/${trek.id}/book`, {}, this.authHeader())
        this.message = `Booked "${trek.name}" successfully!`
        this.fetchTreks()
      } catch (error) {
        this.error = error.response?.data?.error || 'Booking failed'
      }
    }
  },
  mounted() {
    this.fetchTreks()
  }
}
</script>
