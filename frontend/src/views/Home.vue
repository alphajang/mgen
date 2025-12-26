<template>
  <div class="home">
    <el-steps :active="currentStep" finish-status="success" align-center>
      <el-step title="立项与构思" description="上传参考图，优化故事背景"></el-step>
      <el-step title="资产生产" description="生成训练图片和标签"></el-step>
      <el-step title="LoRA训练" description="训练角色模型"></el-step>
      <el-step title="分镜与草图" description="生成分镜表"></el-step>
      <el-step title="批量生产" description="生成最终漫画"></el-step>
    </el-steps>

    <el-card class="step-card" v-if="currentStep === 0">
      <Step1Setup @next="handleStep1Complete" />
    </el-card>

    <el-card class="step-card" v-if="currentStep === 1">
      <Step2Assets :project-id="projectId" @next="handleStep2Complete" />
    </el-card>

    <el-card class="step-card" v-if="currentStep === 2">
      <Step3Training :project-id="projectId" @next="handleStep3Complete" />
    </el-card>

    <el-card class="step-card" v-if="currentStep === 3">
      <Step4Storyboard :project-id="projectId" @next="handleStep4Complete" />
    </el-card>

    <el-card class="step-card" v-if="currentStep === 4">
      <Step5Production :project-id="projectId" />
    </el-card>
  </div>
</template>

<script>
import Step1Setup from '../components/Step1Setup.vue'
import Step2Assets from '../components/Step2Assets.vue'
import Step3Training from '../components/Step3Training.vue'
import Step4Storyboard from '../components/Step4Storyboard.vue'
import Step5Production from '../components/Step5Production.vue'

export default {
  name: 'Home',
  components: {
    Step1Setup,
    Step2Assets,
    Step3Training,
    Step4Storyboard,
    Step5Production
  },
  data() {
    return {
      currentStep: 0,
      projectId: null
    }
  },
  methods: {
    handleStep1Complete(projectId) {
      this.projectId = projectId
      this.currentStep = 1
    },
    handleStep2Complete() {
      this.currentStep = 2
    },
    handleStep3Complete() {
      this.currentStep = 3
    },
    handleStep4Complete() {
      this.currentStep = 4
    }
  }
}
</script>

<style scoped>
.home {
  padding: 20px;
}

.step-card {
  margin-top: 30px;
  min-height: 400px;
}
</style>
