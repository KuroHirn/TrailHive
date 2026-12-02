<template>
  <div style="max-width: 400px;">
    <h4>My Profile</h4>
    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div class="mb-3">
      <label class="form-label">Name</label>
      <input class="form-control" v-model="profile.name" />
    </div>
    <div class="mb-3">
      <label class="form-label">Contact</label>
      <input class="form-control" v-model="profile.contact" />
    </div>
    <div class="mb-3">
      <label class="form-label">New Password (optional)</label>
      <input type="password" class="form-control" v-model="profile.password" />
    </div>
    <button class="btn btn-primary" @click="saveProfile">Save Changes</button>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'UserProfile',
  data() {
    return {
      profile: { name: '', contact: '', password: '' },
      message: ''
    }
  },
  methods: {
    authHeader() {
      const token = localStorage.getItem('token')
      return { headers: { Authorization: `Bearer ${token}` } }
    },
    async fetchProfile() {
      const res = await axios.get('http://localhost:5000/api/auth/profile', this.authHeader())
      this.profile = { name: res.data.name, contact: res.data.contact, password: '' }
    },
    async saveProfile() {
      await axios.put('http://localhost:5000/api/auth/profile', this.profile, this.authHeader())
      this.message = 'Profile updated successfully.'
    }
  },
  mounted() {
    this.fetchProfile()
  }
}
</script>
