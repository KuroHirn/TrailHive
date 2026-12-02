<template>
  <div class="container" style="max-width: 420px; margin-top: 80px;">
    <h2 class="mb-3">Trekker Registration</h2>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="success" class="alert alert-success">{{ success }}</div>
    <form @submit.prevent="handleRegister">
      <div class="mb-3">
        <label class="form-label">Name:</label>
        <input class="form-control" v-model="form.name" required />
      </div>
      <div class="mb-3">
        <label class="form-label">Email:</label>
        <input type="email" class="form-control" v-model="form.email" required />
      </div>
      <div class="mb-3">
        <label class="form-label">Contact:</label>
        <input class="form-control" v-model="form.contact" />
      </div>
      <div class="mb-3">
        <label class="form-label">Password:</label>
        <input type="password" class="form-control" v-model="form.password" required />
      </div>
      <button type="submit" class="btn btn-primary">Register</button>
    </form>
    <p class="mt-3">
      Already have an account? <router-link to="/login">Login here</router-link>
    </p>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'RegisterView',
  data() {
    return {
      form: { name: '', email: '', contact: '', password: '' },
      error: '',
      success: ''
    }
  },
  methods: {
    async handleRegister() {
      this.error = ''
      this.success = ''
      try {
        await axios.post('http://localhost:5000/api/auth/register', this.form)
        this.success = 'Registered successfully! Redirecting to login...'
        setTimeout(() => this.$router.push('/login'), 1500)
      } 
      catch (error) {
        console.error('Register error:', error)
        this.error = error.response?.data?.error || 'Registration failed'
      }
    }
  }
}
</script>
