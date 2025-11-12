<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <h2>分析进度</h2>
      </template>

      <el-result
        v-if="status === 'analyzing'"
        icon="info"
        title="正在分析中..."
        sub-title="请稍候，系统正在处理您的数据"
      >
        <template #extra>
          <el-progress :percentage="progress" :status="progressStatus" />
        </template>
      </el-result>

      <el-result
        v-else-if="status === 'completed'"
        icon="success"
        title="分析完成"
        sub-title="数据分析已完成，您可以查看结果"
      >
        <template #extra>
          <el-button type="primary" @click="viewResults">查看结果</el-button>
        </template>
      </el-result>

      <el-result
        v-else-if="status === 'error'"
        icon="error"
        title="分析失败"
        :sub-title="errorMessage"
      >
        <template #extra>
          <el-button type="primary" @click="retry">重试</el-button>
        </template>
      </el-result>

      <!-- 步骤导航 -->
      <StepNavigation
        :project-id="projectId"
        current-step="analysis"
        :can-next="status === 'completed'"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { analysisApi } from '@/api/analysis'
import StepNavigation from '@/components/StepNavigation.vue'

const router = useRouter()
const route = useRoute()
const projectId = route.params.id as string

const status = ref('analyzing')
const progress = ref(0)
const progressStatus = ref<'success' | 'warning' | 'exception'>('success')
const errorMessage = ref('')
let timer: any = null

const checkStatus = async () => {
  try {
    const response: any = await analysisApi.getResults(projectId)
    status.value = 'completed'
    progress.value = 100
    if (timer) {
      clearInterval(timer)
    }
  } catch (error: any) {
    if (error.response?.status === 400) {
      // 还在分析中，继续轮询
      progress.value = Math.min(progress.value + 10, 90)
    } else {
      status.value = 'error'
      errorMessage.value = error.response?.data?.detail || '分析过程中出现错误'
      progressStatus.value = 'exception'
      if (timer) {
        clearInterval(timer)
      }
    }
  }
}

const viewResults = () => {
  router.push({ name: 'Results', params: { id: projectId } })
}

const retry = () => {
  router.push({ name: 'Config', params: { id: projectId } })
}

onMounted(() => {
  // 模拟分析进度，实际应该通过WebSocket或轮询获取真实进度
  timer = setInterval(() => {
    checkStatus()
  }, 2000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})
</script>
