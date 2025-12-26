<template>
  <div class="step5-production">
    <h2>步骤五：批量生产车间</h2>
    
    <el-button type="primary" @click="startProduction" :loading="producing" :disabled="!canStart">
      开始批量生产
    </el-button>

    <el-divider v-if="job">生产进度</el-divider>

    <el-card v-if="job">
      <el-progress :percentage="job.progress" :status="job.status === 'completed' ? 'success' : ''"></el-progress>
      <div style="margin-top: 10px">
        已完成: {{ job.completed_frames }} / {{ job.total_frames }}
      </div>
    </el-card>

    <el-divider>生成结果</el-divider>

    <el-row :gutter="20" v-if="generatedImages.length > 0" style="margin-top: 20px">
      <el-col :span="6" v-for="(image, index) in generatedImages" :key="index">
        <el-card>
          <img :src="image.url" style="width: 100%" />
          <el-button type="warning" size="small" @click="showRefineDialog(image, index)" style="margin-top: 10px">
            精修
          </el-button>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="refineDialogVisible" title="精修该帧">
      <el-form>
        <el-form-item label="提示词">
          <el-input v-model="refineData.prompt" type="textarea" :rows="3"></el-input>
        </el-form-item>
        <el-form-item label="Seed">
          <el-input-number v-model="refineData.seed"></el-input-number>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="refineDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="refineFrame">确认重绘</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { step5API } from '../api'
import WebSocketClient from '../utils/websocket'

export default {
  name: 'Step5Production',
  props: {
    projectId: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      producing: false,
      job: null,
      generatedImages: [],
      refineDialogVisible: false,
      refineData: {
        prompt: '',
        seed: null
      },
      currentRefineIndex: null,
      ws: null
    }
  },
  computed: {
    canStart() {
      return !this.producing && (!this.job || this.job.status === 'completed' || this.job.status === 'failed')
    }
  },
  mounted() {
    this.checkStatus()
    this.connectWebSocket()
  },
  beforeUnmount() {
    if (this.ws) {
      this.ws.disconnect()
    }
  },
  methods: {
    connectWebSocket() {
      this.ws = new WebSocketClient(this.projectId)
      this.ws.on('progress', (data) => {
        if (data.step === 'production' && this.job) {
          this.job.progress = data.percentage
          this.job.completed_frames = data.progress
        }
      })
      this.ws.on('log', (data) => {
        console.log('Production log:', data.message)
      })
      this.ws.connect()
    },
    async startProduction() {
      this.producing = true
      try {
        const response = await step5API.startProduction(this.projectId)
        this.job = response.data
        this.$message.success('批量生产已开始')
        this.checkStatusInterval()
      } catch (error) {
        this.$message.error('启动失败: ' + error.message)
        this.producing = false
      }
    },
    async checkStatus() {
      try {
        const response = await step5API.getProductionStatus(this.projectId)
        this.job = response.data
        if (this.job.status === 'completed') {
          this.loadGeneratedImages()
        }
      } catch (error) {
        // Job not found, that's okay
        console.log('Production job not found yet')
      }
    },
    checkStatusInterval() {
      const interval = setInterval(() => {
        this.checkStatus()
        if (this.job && (this.job.status === 'completed' || this.job.status === 'failed')) {
          clearInterval(interval)
          this.producing = false
        }
      }, 2000)
    },
    async loadGeneratedImages() {
      // TODO: Implement image loading API
      this.generatedImages = []
    },
    showRefineDialog(image, index) {
      this.currentRefineIndex = index
      this.refineData.prompt = image.prompt || ''
      this.refineData.seed = image.seed || null
      this.refineDialogVisible = true
    },
    async refineFrame() {
      if (this.currentRefineIndex === null) return

      try {
        await step5API.refineFrame(this.projectId, this.currentRefineIndex + 1, this.refineData)
        this.$message.success('精修任务已提交')
        this.refineDialogVisible = false
      } catch (error) {
        this.$message.error('精修失败: ' + error.message)
      }
    }
  }
}
</script>

<style scoped>
.step5-production {
  padding: 20px;
}
</style>
