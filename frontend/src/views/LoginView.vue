<template>
  <div class="container" style="max-width: 420px; margin-top: 80px;">
    <h2 class="mb-3">Welcome to TrailHive</h2>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <form @submit.prevent="handleLogin">
      <div class="mb-3">
        <label for="email" class="form-label">Email:</label>
        <input type="email" id="email" class="form-control" v-model="form.email" required />
      </div>
      <div class="mb-3">
        <label for="password" class="form-label">Password:</label>
        <input type="password" id="password" class="form-control" v-model="form.password" required />
      </div>
      <button type="submit" class="btn btn-primary">Login</button>
    </form>
    <p class="mt-3">
      New trekker? <router-link to="/register">Register here</router-link>
    </p>
    <p class="text-muted small">Seeded admin: admin@trekking.com / Admin@123</p>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'LoginView',
  data() {
    return {
      form: {
        email: '',
        password: ''
      },
      error: ''
    }
  },
  methods: {
    async handleLogin() {
      this.error = ''
      try {
        const response = await axios.post('http://localhost:5000/api/auth/login', this.form)
        localStorage.setItem('token', response.data.access_token)
        localStorage.setItem('role', response.data.user.role)
        localStorage.setItem('name', response.data.user.name)

        const role = response.data.user.role
        this.$router.push(`/${role}`)
      } 
      catch(error) {
        console.error('Login error:', error)
        this.error = error.response?.data?.error || 'Login failed'
      }
    }
  }
}
</script>
