<template>
  <div style="max-width: 450px;">
    <h4>Export My Booking History</h4>
    <p>This runs as a background job. You'll receive an email with your booking history attached as a CSV file once it's ready.</p>
    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <button class="btn btn-primary" @click="triggerExport" :disabled="loading">
      {{ loading ? 'Requesting...' : 'Export History' }}
    </button>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'UserExport',
  data() {
    return {
      message: '',
      loading: false
    }
  },
  methods: {
    async triggerExport() {
      this.loading = true
      const token = localStorage.getItem('token')
      try {
        const res = await axios.post('http://localhost:5000/api/user/export', {}, {
          headers: { Authorization: `Bearer ${token}` }
        })
        this.message = res.data.message
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
