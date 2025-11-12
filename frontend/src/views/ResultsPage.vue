<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <h2>分析结果</h2>
          <div>
            <el-button type="primary" @click="generateReport">生成AI报告</el-button>
            <el-dropdown @command="handleDownload">
              <el-button>
                下载结果<el-icon class="el-icon--right"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="descriptive">描述统计</el-dropdown-item>
                  <el-dropdown-item command="cross">交叉分析</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </template>

      <div v-loading="loading">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="描述统计" name="descriptive">
            <div v-if="descriptiveStats">
              <h3>{{ descriptiveStats.project_name }}</h3>
              <div v-for="(question, index) in descriptiveStats.questions" :key="index" style="margin-bottom: 30px;">
                <el-divider content-position="left">{{ question.question_text }}</el-divider>
                <el-table :data="formatDistribution(question.base_data[0].distribution)" border>
                  <el-table-column prop="option" label="选项" />
                  <el-table-column prop="percentage" label="百分比" width="150" />
                </el-table>
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="交叉分析" name="cross">
            <div v-if="crossResults && crossResults.length > 0">
              <div v-for="(cross, index) in crossResults" :key="index" style="margin-bottom: 40px;">
                <h4>{{ cross.question_2 }}</h4>
                <p style="color: #999;">按 {{ cross.question_1 }} 分组</p>
                <div v-for="(result, rIndex) in cross.results" :key="rIndex" style="margin-bottom: 20px;">
                  <h5>{{ result.group }}</h5>
                  <el-table :data="formatDistribution(result.distribution)" border>
                    <el-table-column prop="option" label="选项" />
                    <el-table-column prop="percentage" label="百分比" width="150" />
                  </el-table>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无交叉分析结果" />
          </el-tab-pane>
        </el-tabs>
      </div>

      <!-- 操作按钮 -->
      <div class="action-footer">
        <el-button @click="goHome" icon="HomeFilled">返回主页</el-button>
        <div class="right-buttons">
          <el-button @click="goToConfig" icon="Setting">数据配置</el-button>
          <el-button type="primary" @click="generateReport" icon="Document">生成AI报告</el-button>
        </div>
      </div>
    </el-card>

    <!-- AI配置对话框 -->
    <el-dialog v-model="aiDialogVisible" title="配置AI" width="500px">
      <el-form :model="aiConfig" label-width="100px">
        <el-form-item label="API Key">
          <el-input v-model="aiConfig.api_key" type="password" />
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input v-model="aiConfig.base_url" />
        </el-form-item>
        <el-form-item label="模型">
          <el-select v-model="aiConfig.model_id" style="width: 100%;">
            <el-option label="Claude Sonnet 4" value="claude-sonnet-4-20250514" />
            <el-option label="GPT-4" value="gpt-4" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="aiDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleGenerateReport" :loading="generating">生成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowDown, HomeFilled, Setting, Document } from '@element-plus/icons-vue'
import { analysisApi, reportApi } from '@/api/analysis'

const router = useRouter()
const route = useRoute()
const projectId = route.params.id as string

const loading = ref(false)
const activeTab = ref('descriptive')
const descriptiveStats = ref<any>(null)
const crossResults = ref<any[]>([])

const aiDialogVisible = ref(false)
const generating = ref(false)
const aiConfig = ref({
  api_key: '',
  base_url: 'https://api.openai.com/v1',
  model_id: 'gpt-4',
})

const loadResults = async () => {
  loading.value = true
  try {
    const response: any = await analysisApi.getResults(projectId)
    descriptiveStats.value = response.data.descriptive_stats
    crossResults.value = response.data.cross_results || []
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '加载结果失败')
  } finally {
    loading.value = false
  }
}

const formatDistribution = (distribution: any) => {
  return Object.entries(distribution).map(([option, percentage]) => ({
    option,
    percentage: `${percentage}%`,
  }))
}

const handleDownload = (command: string) => {
  const url = command === 'descriptive'
    ? analysisApi.downloadDescriptive(projectId)
    : analysisApi.downloadCross(projectId)

  window.open(url, '_blank')
}

const generateReport = () => {
  aiDialogVisible.value = true
}

const handleGenerateReport = async () => {
  if (!aiConfig.value.api_key) {
    ElMessage.warning('请输入API Key')
    return
  }

  generating.value = true
  try {
    await reportApi.generateReport(projectId, aiConfig.value)
    ElMessage.success('报告生成成功')
    aiDialogVisible.value = false
    router.push({ name: 'Report', params: { id: projectId } })
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '生成失败')
  } finally {
    generating.value = false
  }
}

const goHome = () => {
  router.push({ name: 'Home' })
}

const goToConfig = () => {
  router.push({ name: 'Config', params: { id: projectId } })
}

onMounted(() => {
  loadResults()
})
</script>

<style scoped>
.action-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  margin-top: 24px;
  border-top: 1px solid #eee;
}

.right-buttons {
  display: flex;
  gap: 12px;
}
</style>
