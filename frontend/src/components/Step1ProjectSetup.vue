<template>
  <div class="step-setup">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Project Setup</span>
        </div>
      </template>
      
      <el-form :model="form" label-width="120px">
        <el-form-item label="Project Name">
          <el-input v-model="form.name" placeholder="Enter project name" />
        </el-form-item>
        
        <el-form-item label="Description">
          <el-input v-model="form.description" type="textarea" placeholder="Project background (e.g. Office Romance)" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="onSubmit">Create Project</el-button>
          <el-button @click="onOptimize">Optimize with LLM</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import axios from 'axios'

const emit = defineEmits(['project-created'])

const form = reactive({
  name: '',
  description: ''
})

const onSubmit = async () => {
  try {
    const res = await axios.post('http://localhost:11000/api/projects/', form)
    console.log('Project created:', res.data)
    emit('project-created', res.data)
  } catch (error) {
    console.error('Error creating project:', error)
  }
}

const onOptimize = () => {
  console.log('Optimize with LLM triggered')
  // TODO: Implement LLM call
}
</script>

<style scoped>
.step-setup {
  max-width: 800px;
  margin: 0 auto;
}
</style>
