<template>
  <div class="step3-training">
    <h2>步骤三：LoRA训练</h2>
    
    <el-form :model="config" label-width="150px">
      <el-form-item label="训练轮数">
        <el-input-number v-model="config.epochs" :min="1" :max="50"></el-input-number>
      </el-form-item>
      <el-form-item label="批次大小">
        <el-input-number v-model="config.batch_size" :min="1" :max="8"></el-input-number>
      </el-form-item>
      <el-form-item label="学习率">
        <el-input-number v-model="config.learning_rate" :min="0.00001" :max="0.01" :step="0.0001" :precision="5"></el-input-number>
      </el-form-item>
      <el-form-item label="底模路径">
        <el-input v-model="config.base_model_path" placeholder="输入底模路径"></el-input>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="startTraining" :loading="training" :disabled="!canStart">
          开始训练
        </el-button>
      </el-form-item>
    </el-form>

    <el-divider>训练日志</el-divider>
    
    <el-card>
      <div class="log-container">
        <div v-for="(log, index) in logs" :key="index" :class="`log-${log.level}`">
          {{ log.message }}
        </div>
      </div>
    </el-card>

    <el-button v-if="hasModel" type="success" @click="handleNext" style="margin-top: 20px">
      训练完成，进入下一步
    </el-button>
  </div>
</template>

<script>
import { step3API } from '../api'
import WebSocketClient from '../utils/websocket'

export default {
  name: 'Step3Training',
  props: {
    projectId: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      config: {
        epochs: 10,
        batch_size: 1,
        learning_rate: 0.0001,
        base_model_path: ''
      },
      training: false,
      logs: [],
      hasModel: false,
      ws: null
    }
  },
  computed: {
    canStart() {
      return this.config.base_model_path.trim() !== ''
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
      this.ws.on('log', (data) => {
        this.logs.push({
          level: data.level,
          message: data.message,
          timestamp: new Date().toLocaleTimeString()
        })
        // Auto-scroll to bottom
        this.$nextTick(() => {
          const container = this.$el.querySelector('.log-container')
          if (container) {
            container.scrollTop = container.scrollHeight
          }
        })
      })
      this.ws.connect()
    },
    async startTraining() {
      this.training = true
      this.logs = []
      try {
        await step3API.startTraining(this.projectId, this.config)
        this.$message.success('训练已开始')
      } catch (error) {
        this.$message.error('启动训练失败: ' + error.message)
        this.training = false
      }
    },
    async checkStatus() {
      try {
        const response = await step3API.getTrainingStatus(this.projectId)
        this.hasModel = response.data.has_model
        if (this.hasModel) {
          this.$message.success('模型训练完成')
        }
      } catch (error) {
        console.error('检查状态失败:', error)
      }
    },
    handleNext() {
      this.$emit('next')
    }
  }
}
</script>

<style scoped>
.step3-training {
  padding: 20px;
}

.log-container {
  max-height: 400px;
  overflow-y: auto;
  font-family: monospace;
  font-size: 12px;
}

.log-info {
  color: #333;
}

.log-warning {
  color: #E6A23C;
}

.log-error {
  color: #F56C6C;
}
</style>
