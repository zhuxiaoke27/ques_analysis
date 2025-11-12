<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <h2>配置分析</h2>
      </template>

      <el-form :model="form" label-width="120px">
        <el-divider content-position="left">交叉分析配置</el-divider>

        <el-form-item label="交叉分析">
          <el-button type="primary" @click="addCrossPair">添加交叉分析</el-button>
        </el-form-item>

        <div v-for="(pair, index) in form.cross_analysis" :key="index" style="margin-bottom: 20px; padding: 15px; border: 1px solid #eee; border-radius: 4px;">
          <el-row :gutter="20">
            <el-col :span="10">
              <el-form-item label="维度问题">
                <el-select v-model="pair.question_1" placeholder="选择维度问题（单选题）" style="width: 100%;">
                  <el-option
                    v-for="q in singleQuestions"
                    :key="q.question"
                    :label="q.question"
                    :value="q.question"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="10">
              <el-form-item label="分析问题">
                <el-select v-model="pair.question_2" placeholder="选择分析问题" style="width: 100%;">
                  <el-option
                    v-for="q in allQuestions"
                    :key="q.question"
                    :label="q.question"
                    :value="q.question"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="4">
              <el-button type="danger" @click="removeCrossPair(index)">删除</el-button>
            </el-col>
          </el-row>
        </div>

        <el-divider content-position="left">排序配置</el-divider>

        <el-form-item label="自动排序">
          <el-switch v-model="form.auto_sort" />
          <span style="margin-left: 10px; color: #999;">自动识别"其他"等排除选项</span>
        </el-form-item>

        <el-divider content-position="left">AI配置</el-divider>

        <el-form-item label="API Key">
          <el-input v-model="form.ai_config.api_key" type="password" placeholder="请输入API Key" />
        </el-form-item>

        <el-form-item label="Base URL">
          <el-input v-model="form.ai_config.base_url" placeholder="API Base URL" />
        </el-form-item>

        <el-form-item label="AI模型">
          <el-select v-model="form.ai_config.model_id" placeholder="选择AI模型" style="width: 100%;">
            <el-option label="Claude Sonnet 4" value="claude-sonnet-4-20250514" />
            <el-option label="Claude Opus 4" value="claude-opus-4-20250514" />
            <el-option label="GPT-4" value="gpt-4" />
            <el-option label="GPT-3.5 Turbo" value="gpt-3.5-turbo" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="startAnalysis" :loading="analyzing">开始分析</el-button>
        </el-form-item>
      </el-form>

      <!-- 步骤导航 -->
      <StepNavigation
        :project-id="projectId"
        current-step="config"
        :can-next="false"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { analysisApi } from '@/api/analysis'
import { uploadApi } from '@/api/upload'
import StepNavigation from '@/components/StepNavigation.vue'

const router = useRouter()
const route = useRoute()
const projectId = route.params.id as string

const form = ref({
  cross_analysis: [] as any[],
  sorting_rules: {},
  auto_sort: true,
  ai_config: {
    api_key: '',
    base_url: 'https://api.openai.com/v1',
    model_id: 'gpt-4',
  },
})

const allQuestions = ref<any[]>([])
const singleQuestions = ref<any[]>([])
const analyzing = ref(false)

const loadQuestions = async () => {
  try {
    const response: any = await analysisApi.validateCrossConfig(projectId)
    allQuestions.value = response.data.questions
    singleQuestions.value = response.data.questions.filter((q: any) => q.can_be_dimension)
  } catch (error) {
    ElMessage.error('加载问题列表失败')
  }
}

const addCrossPair = () => {
  form.value.cross_analysis.push({
    question_1: '',
    question_2: '',
  })
}

const removeCrossPair = (index: number) => {
  form.value.cross_analysis.splice(index, 1)
}

const startAnalysis = async () => {
  analyzing.value = true
  try {
    await analysisApi.startAnalysis(projectId, form.value)
    ElMessage.success('分析完成')
    router.push({ name: 'Results', params: { id: projectId } })
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '分析失败')
  } finally {
    analyzing.value = false
  }
}

onMounted(() => {
  loadQuestions()
})
</script>
