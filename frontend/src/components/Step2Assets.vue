<template>
  <div class="step2-assets">
    <h2>步骤二：资产生产与清洗</h2>
    
    <el-button type="primary" @click="generateCharacterSheet" :loading="generatingSheet">
      生成角色表
    </el-button>
    
    <el-divider>训练资产生成</el-divider>
    
    <el-form :model="config" label-width="150px">
      <el-form-item label="生成数量">
        <el-input-number v-model="config.count" :min="1" :max="100"></el-input-number>
      </el-form-item>
      <el-form-item label="包含全身">
        <el-switch v-model="config.include_full_body"></el-switch>
      </el-form-item>
      <el-form-item label="包含特写">
        <el-switch v-model="config.include_close_up"></el-switch>
      </el-form-item>
      <el-form-item label="包含姿势">
        <el-switch v-model="config.include_poses"></el-switch>
      </el-form-item>
      <el-form-item label="包含换装">
        <el-switch v-model="config.include_outfits"></el-switch>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="generateTrainingAssets" :loading="generatingAssets">
          开始生成训练资产
        </el-button>
      </el-form-item>
    </el-form>

    <el-divider>资产审查</el-divider>
    
    <el-progress v-if="generatingAssets" :percentage="progress" :status="progressStatus"></el-progress>
    
    <el-row :gutter="20" v-if="assets.length > 0" style="margin-top: 20px">
      <el-col :span="6" v-for="asset in assets" :key="asset.filename">
        <el-card>
          <img :src="`/api/${asset.image_path}`" style="width: 100%" />
          <el-input
            v-model="asset.tags"
            type="textarea"
            :rows="3"
            style="margin-top: 10px"
            @blur="saveAssetTags(asset)"
          ></el-input>
          <el-button type="danger" size="small" @click="deleteAsset(asset)" style="margin-top: 10px">
            删除
          </el-button>
        </el-card>
      </el-col>
    </el-row>

    <el-button v-if="assets.length > 0" type="success" @click="handleNext" style="margin-top: 20px">
      完成，进入下一步
    </el-button>
  </div>
</template>

<script>
import { step2API } from '../api'
import WebSocketClient from '../utils/websocket'

export default {
  name: 'Step2Assets',
  props: {
    projectId: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      config: {
        count: 20,
        include_full_body: true,
        include_close_up: true,
        include_poses: true,
        include_outfits: true
      },
      generatingSheet: false,
      generatingAssets: false,
      assets: [],
      progress: 0,
      progressStatus: '',
      ws: null
    }
  },
  mounted() {
    this.loadAssets()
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
        if (data.step === 'training_assets') {
          this.progress = data.percentage
          this.progressStatus = data.percentage === 100 ? 'success' : ''
        }
      })
      this.ws.on('log', (data) => {
        console.log('Log:', data.message)
      })
      this.ws.connect()
    },
    async generateCharacterSheet() {
      this.generatingSheet = true
      try {
        await step2API.generateCharacterSheet(this.projectId)
        this.$message.success('角色表生成已开始')
      } catch (error) {
        this.$message.error('生成失败: ' + error.message)
      } finally {
        this.generatingSheet = false
      }
    },
    async generateTrainingAssets() {
      this.generatingAssets = true
      this.progress = 0
      try {
        await step2API.generateTrainingAssets(this.projectId, this.config)
        this.$message.success('训练资产生成已开始')
      } catch (error) {
        this.$message.error('生成失败: ' + error.message)
        this.generatingAssets = false
      }
    },
    async loadAssets() {
      try {
        const response = await step2API.listAssets(this.projectId)
        this.assets = response.data.assets
      } catch (error) {
        console.error('加载资产失败:', error)
      }
    },
    async saveAssetTags(asset) {
      // TODO: Implement tag saving API
      console.log('Saving tags for:', asset.filename)
    },
    async deleteAsset(asset) {
      // TODO: Implement asset deletion API
      this.assets = this.assets.filter(a => a.filename !== asset.filename)
      this.$message.success('资产已删除')
    },
    handleNext() {
      this.$emit('next')
    }
  }
}
</script>

<style scoped>
.step2-assets {
  padding: 20px;
}
</style>
