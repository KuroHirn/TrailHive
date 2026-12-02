<template>
  <div>
    <h4>My Bookings</h4>
    <table class="table table-bordered">
      <thead><tr><th>Trek</th><th>Location</th><th>Trek Dates</th><th>Trek Status</th><th>Booking Status</th><th>Booked On</th><th>Action</th></tr></thead>
      <tbody>
        <tr v-for="b in bookings" :key="b.id">
          <td>{{ b.trek_name }}</td>
          <td>{{ b.trek_location }}</td>
          <td>{{ b.trek_start_date }} to {{ b.trek_end_date }}</td>
          <td>{{ b.trek_status }}</td>
          <td>{{ b.status }}</td>
          <td>{{ b.booking_date }}</td>
          <td>
            <button v-if="b.status === 'Booked'" class="btn btn-sm btn-danger" @click="cancelBooking(b.id)">Cancel</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'UserBookings',
  data() {
    return {
      bookings: []
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchBookings() {
      const res = await axios.get('http://localhost:5000/api/user/bookings', this.authHeader())
      this.bookings = res.data
    },
    async cancelBooking(bookingId) {
      await axios.post(`http://localhost:5000/api/user/bookings/${bookingId}/cancel`, {}, this.authHeader())
      this.fetchBookings()
    }
  },
  mounted() {
    this.fetchBookings()
  }
}
</script>
