<template>
  <div class="home-container">
    <el-steps :active="activeStep" finish-status="success" simple style="margin-bottom: 20px">
      <el-step title="Setup" />
      <el-step title="Assets" />
      <el-step title="Training" />
      <el-step title="Storyboard" />
      <el-step title="Production" />
    </el-steps>

    <div class="step-content">
      <Step1ProjectSetup v-if="activeStep === 0" @project-created="handleProjectCreated" />
      <div v-else-if="activeStep === 1">Step 2: Asset Factory (Coming Soon)</div>
      <div v-else-if="activeStep === 2">Step 3: Training Hub (Coming Soon)</div>
      <div v-else-if="activeStep === 3">Step 4: Storyboard (Coming Soon)</div>
      <div v-else-if="activeStep === 4">Step 5: Production (Coming Soon)</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import Step1ProjectSetup from '../components/Step1ProjectSetup.vue'

const activeStep = ref(0)
const currentProject = ref(null)

const handleProjectCreated = (project: any) => {
  currentProject.value = project
  activeStep.value = 1
}
</script>

<style scoped>
.home-container {
  padding: 20px;
}
.step-content {
  margin-top: 20px;
}
</style>
