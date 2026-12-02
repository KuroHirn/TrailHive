<template>
  <div>
    <h4>Overview</h4>
    <div class="row" v-if="stats">
      <div class="col-md-6">
        <div class="card p-4 mb-2"><b>{{ stats.total_treks }}</b><div>Total Treks</div></div>
      </div>
      <div class="col-md-6">
        <div class="card p-4 mb-2"><b>{{ stats.total_users }}</b><div>Total Users</div></div>
      </div>
      <div class="col-md-6">
        <div class="card p-4 mb-2"><b>{{ stats.total_staff }}</b><div>Total Staff</div></div>
      </div>
      <div class="col-md-6">
        <div class="card p-4 mb-2"><b>{{ stats.total_bookings }}</b><div>Total Bookings</div></div>
      </div>
    </div>

    <div class="row mt-3" v-if="report">
      <div class="col-md-6">
        <h5>Treks by status</h5>
        <table class="table table-bordered">
          <tbody>
            <tr v-for="(count, status) in report.treks_by_status" :key="status"><td>{{ status }}</td><td>{{ count }}</td></tr>
          </tbody>
        </table>
        <h5>Bookings by status</h5>
        <table class="table table-bordered">
          <tbody>
            <tr v-for="(count, status) in report.bookings_by_status" :key="status"><td>{{ status }}</td><td>{{ count }}</td></tr>
          </tbody>
        </table>
      </div>
      <div class="col-md-6">
        <h5>Participation</h5>
        <p>Different users who have booked a trek: <b>{{ report.participants }}</b></p>
        <h5>Most popular treks</h5>
        <table class="table table-bordered">
          <thead><tr><th>Trek</th><th>Bookings</th></tr></thead>
          <tbody>
            <tr v-for="t in report.popular_treks" :key="t.name"><td>{{ t.name }}</td><td>{{ t.bookings }}</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AdminOverview',
  data() {
    return {
      stats: null,
      report: null
    }
  },
  methods: {
    async fetchStats() {
      const token = localStorage.getItem('token')
      const res = await axios.get('http://localhost:5000/api/admin/dashboard', {
        headers: { Authorization: `Bearer ${token}` }
      })
      this.stats = res.data
    },
    async fetchReport() {
      const token = localStorage.getItem('token')
      const res = await axios.get('http://localhost:5000/api/admin/statistics', {
        headers: { Authorization: `Bearer ${token}` }
      })
      this.report = res.data
    }
  },
  mounted() {
    this.fetchStats()
    this.fetchReport()
  }
}
</script>
