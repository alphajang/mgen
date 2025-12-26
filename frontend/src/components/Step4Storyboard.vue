<template>
  <div class="step4-storyboard">
    <h2>步骤四：分镜与草图</h2>
    
    <el-button type="primary" @click="generateStoryboard" :loading="generating">
      生成分镜表
    </el-button>

    <el-divider v-if="storyboard.items.length > 0">分镜编辑器</el-divider>

    <el-table :data="storyboard.items" border style="margin-top: 20px" v-if="storyboard.items.length > 0">
      <el-table-column prop="page" label="页码" width="80"></el-table-column>
      <el-table-column prop="shot_type" label="景别" width="120">
        <template #default="scope">
          <el-input v-model="scope.row.shot_type" size="small"></el-input>
        </template>
      </el-table-column>
      <el-table-column prop="prompt" label="提示词">
        <template #default="scope">
          <el-input v-model="scope.row.prompt" type="textarea" :rows="2" size="small"></el-input>
        </template>
      </el-table-column>
      <el-table-column prop="dialogue" label="台词">
        <template #default="scope">
          <el-input v-model="scope.row.dialogue" size="small"></el-input>
        </template>
      </el-table-column>
      <el-table-column label="控制草图" width="150">
        <template #default="scope">
          <el-upload
            :action="`/api/step4/upload-control-image/${projectId}/${scope.row.page}`"
            :show-file-list="false"
            :on-success="() => loadStoryboard()"
          >
            <el-button size="small">上传</el-button>
          </el-upload>
          <div v-if="scope.row.control_image_path" style="margin-top: 5px">
            <img :src="`/api/${scope.row.control_image_path}`" style="width: 100px; height: auto" />
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-button v-if="storyboard.items.length > 0" type="success" @click="saveStoryboard" style="margin-top: 20px">
      保存分镜
    </el-button>

    <el-button v-if="storyboard.items.length > 0" type="primary" @click="handleNext" style="margin-top: 20px; margin-left: 10px">
      完成，进入下一步
    </el-button>
  </div>
</template>

<script>
import { step4API } from '../api'

export default {
  name: 'Step4Storyboard',
  props: {
    projectId: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      generating: false,
      storyboard: {
        items: []
      }
    }
  },
  mounted() {
    this.loadStoryboard()
  },
  methods: {
    async generateStoryboard() {
      this.generating = true
      try {
        const response = await step4API.generateStoryboard(this.projectId, 30)
        this.storyboard = response.data
        this.$message.success('分镜表生成成功')
      } catch (error) {
        this.$message.error('生成失败: ' + error.message)
      } finally {
        this.generating = false
      }
    },
    async loadStoryboard() {
      try {
        const response = await step4API.getStoryboard(this.projectId)
        this.storyboard = response.data
      } catch (error) {
        // Storyboard not found, that's okay
        console.log('Storyboard not found yet')
      }
    },
    async saveStoryboard() {
      try {
        await step4API.updateStoryboard(this.projectId, this.storyboard)
        this.$message.success('分镜表已保存')
      } catch (error) {
        this.$message.error('保存失败: ' + error.message)
      }
    },
    handleNext() {
      this.$emit('next')
    }
  }
}
</script>

<style scoped>
.step4-storyboard {
  padding: 20px;
}
</style>
