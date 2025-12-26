<template>
  <div class="step1-setup">
    <h2>步骤一：立项与构思</h2>
    
    <el-form :model="form" label-width="120px">
      <el-form-item label="项目名称">
        <el-input v-model="form.name" placeholder="输入项目名称"></el-input>
      </el-form-item>
      
      <el-form-item label="项目描述">
        <el-input v-model="form.description" type="textarea" placeholder="输入项目描述"></el-input>
      </el-form-item>
      
      <el-form-item label="故事背景">
        <el-input v-model="form.background" type="textarea" placeholder="简短描述故事背景，例如：办公室恋情"></el-input>
      </el-form-item>
      
      <el-form-item label="参考图">
        <el-upload
          class="upload-demo"
          :auto-upload="false"
          :on-change="handleFileChange"
          :file-list="fileList"
          drag
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
        </el-upload>
      </el-form-item>
      
      <el-form-item>
        <el-button type="primary" @click="createProject">创建项目</el-button>
      </el-form-item>
    </el-form>

    <el-divider v-if="projectId">优化故事背景</el-divider>

    <div v-if="projectId">
      <el-button @click="optimizeBackground" :loading="optimizing">优化设定</el-button>
      
      <el-radio-group v-model="selectedOption" v-if="optimizedOptions.length > 0" style="margin-top: 20px">
        <el-radio v-for="(option, index) in optimizedOptions" :key="index" :label="index" border>
          <div style="white-space: pre-wrap;">{{ option }}</div>
        </el-radio>
      </el-radio-group>

      <div v-if="questions.length > 0" style="margin-top: 30px">
        <h3>追问</h3>
        <el-form-item v-for="q in questions" :key="q.id" :label="q.question">
          <el-input v-model="answers[q.id]" placeholder="输入回答"></el-input>
        </el-form-item>
        
        <el-form-item label="触发词">
          <el-input v-model="triggerWord" placeholder="角色触发词，如：char_cindy"></el-input>
        </el-form-item>
        
        <el-button type="primary" @click="generateStoryBible" :loading="generating">生成故事大纲</el-button>
      </div>
    </div>
  </div>
</template>

<script>
import { UploadFilled } from '@element-plus/icons-vue'
import { projectsAPI, step1API } from '../api'

export default {
  name: 'Step1Setup',
  components: {
    UploadFilled
  },
  data() {
    return {
      form: {
        name: '',
        description: '',
        background: ''
      },
      fileList: [],
      projectId: null,
      optimizing: false,
      optimizedOptions: [],
      selectedOption: 0,
      questions: [],
      answers: {},
      triggerWord: '',
      generating: false
    }
  },
  methods: {
    handleFileChange(file) {
      this.fileList = [file]
    },
    async createProject() {
      if (!this.form.name || !this.form.background || this.fileList.length === 0) {
        this.$message.warning('请填写所有必填项并上传参考图')
        return
      }

      const formData = new FormData()
      formData.append('name', this.form.name)
      formData.append('description', this.form.description)
      formData.append('background', this.form.background)
      formData.append('reference_image', this.fileList[0].raw)

      try {
        const response = await projectsAPI.create(formData)
        this.projectId = response.data.id
        this.$message.success('项目创建成功')
      } catch (error) {
        this.$message.error('创建项目失败: ' + error.message)
      }
    },
    async optimizeBackground() {
      if (!this.form.background) {
        this.$message.warning('请先输入故事背景')
        return
      }

      this.optimizing = true
      try {
        const response = await step1API.optimizeBackground({
          background: this.form.background
        })
        this.optimizedOptions = response.data.optimized_options
        this.questions = response.data.questions
        this.$message.success('背景优化完成')
      } catch (error) {
        this.$message.error('优化失败: ' + error.message)
      } finally {
        this.optimizing = false
      }
    },
    async generateStoryBible() {
      if (!this.triggerWord) {
        this.$message.warning('请输入触发词')
        return
      }

      this.generating = true
      try {
        const answerList = this.questions.map(q => ({
          question_id: q.id,
          answer: this.answers[q.id] || ''
        }))

        await step1API.generateStoryBible(this.projectId, {
          optimized_background: this.optimizedOptions[this.selectedOption],
          answers: answerList,
          trigger_word: this.triggerWord
        })

        this.$message.success('故事大纲生成成功')
        this.$emit('next', this.projectId)
      } catch (error) {
        this.$message.error('生成失败: ' + error.message)
      } finally {
        this.generating = false
      }
    }
  }
}
</script>

<style scoped>
.step1-setup {
  padding: 20px;
}
</style>
