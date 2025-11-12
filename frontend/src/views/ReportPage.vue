<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <h2>分析报告</h2>
          <div>
            <el-button type="primary" @click="saveReport" :loading="saving">保存</el-button>
            <el-button @click="downloadReport">下载HTML</el-button>
          </div>
        </div>
      </template>

      <div v-loading="loading">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="预览" name="preview">
            <div v-html="reportHtml" style="padding: 20px; border: 1px solid #eee; border-radius: 4px; min-height: 400px;"></div>
          </el-tab-pane>

          <el-tab-pane label="编辑" name="edit">
            <el-input
              v-model="reportHtml"
              type="textarea"
              :rows="20"
              placeholder="HTML内容"
            />
          </el-tab-pane>
        </el-tabs>
      </div>

      <!-- 步骤导航 -->
      <StepNavigation
        :project-id="projectId"
        current-step="report"
        :can-next="false"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { reportApi } from '@/api/analysis'
import StepNavigation from '@/components/StepNavigation.vue'

const router = useRouter()
const route = useRoute()
const projectId = route.params.id as string

const loading = ref(false)
const saving = ref(false)
const activeTab = ref('preview')
const reportHtml = ref('')

const loadReport = async () => {
  loading.value = true
  try {
    const response = await reportApi.getReport(projectId)
    reportHtml.value = response.data.report_html
    ElMessage.success('报告加载成功')
  } catch (error: any) {
    console.error('加载报告失败:', error)
    if (error.response?.status === 404) {
      ElMessage.warning('报告不存在，请先在配置页面生成报告')
      router.push({ name: 'Config', params: { id: projectId } })
    } else {
      ElMessage.error(error.response?.data?.detail || '加载报告失败')
    }
  } finally {
    loading.value = false
  }
}

const saveReport = async () => {
  saving.value = true
  try {
    await reportApi.updateReport(projectId, reportHtml.value)
    ElMessage.success('保存成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

const downloadReport = () => {
  const url = reportApi.downloadReport(projectId, 'html')
  window.open(url, '_blank')
}

onMounted(() => {
  loadReport()
})
</script>

<style scoped>
:deep(h1) {
  font-size: 24px;
  margin-bottom: 20px;
}

:deep(h3) {
  font-size: 18px;
  margin: 15px 0 10px;
}

:deep(p) {
  line-height: 1.6;
  margin-bottom: 10px;
}
</style>
