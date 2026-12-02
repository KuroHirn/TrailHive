<template>
  <div>
    <h4>All Bookings</h4>
    <table class="table table-bordered">
      <thead><tr><th>#</th><th>User</th><th>Trek</th><th>Status</th><th>Payment</th><th>Date</th></tr></thead>
      <tbody>
        <tr v-for="b in bookings" :key="b.id">
          <td>{{ b.id }}</td><td>{{ b.user_name }}</td><td>{{ b.trek_name }}</td>
          <td>{{ b.status }}</td><td>{{ b.payment_status }}</td><td>{{ b.booking_date }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AdminBookings',
  data() {
    return {
      bookings: []
    }
  },
  methods: {
    async fetchBookings() {
      const token = localStorage.getItem('token')
      const res = await axios.get('http://localhost:5000/api/admin/bookings', {
        headers: { Authorization: `Bearer ${token}` }
      })
      this.bookings = res.data
    }
  },
  mounted() {
    this.fetchBookings()
  }
}
</script>
