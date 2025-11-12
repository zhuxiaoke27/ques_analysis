<template>
  <div class="step-navigation">
    <el-button @click="goHome" icon="HomeFilled">返回主页</el-button>
    <div class="nav-buttons">
      <el-button v-if="showPrev" @click="goPrev" icon="ArrowLeft">{{ prevLabel }}</el-button>
      <el-button v-if="showNext" @click="goNext" type="primary" icon="ArrowRight">
        {{ nextLabel }}
        <template #icon>
          <el-icon class="el-icon--right"><ArrowRight /></el-icon>
        </template>
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ArrowLeft, ArrowRight, HomeFilled } from '@element-plus/icons-vue'

interface Props {
  projectId: string
  currentStep: 'upload' | 'analysis' | 'config' | 'report'
  canNext?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  canNext: true
})

const router = useRouter()
const route = useRoute()

const stepConfig = {
  upload: {
    prev: null,
    prevLabel: '',
    next: 'analysis',
    nextLabel: '配置分析'
  },
  analysis: {
    prev: 'upload',
    prevLabel: '数据上传',
    next: 'config',
    nextLabel: 'AI配置'
  },
  config: {
    prev: 'analysis',
    prevLabel: '数据分析',
    next: 'report',
    nextLabel: '查看报告'
  },
  report: {
    prev: 'config',
    prevLabel: 'AI配置',
    next: null,
    nextLabel: ''
  }
}

const showPrev = computed(() => stepConfig[props.currentStep].prev !== null)
const showNext = computed(() => stepConfig[props.currentStep].next !== null && props.canNext)
const prevLabel = computed(() => stepConfig[props.currentStep].prevLabel)
const nextLabel = computed(() => stepConfig[props.currentStep].nextLabel)

const goHome = () => {
  router.push({ name: 'Home' })
}

const goPrev = () => {
  const prevStep = stepConfig[props.currentStep].prev
  if (prevStep) {
    const routeName = prevStep.charAt(0).toUpperCase() + prevStep.slice(1)
    router.push({ name: routeName, params: { id: props.projectId } })
  }
}

const goNext = () => {
  const nextStep = stepConfig[props.currentStep].next
  if (nextStep) {
    const routeName = nextStep.charAt(0).toUpperCase() + nextStep.slice(1)
    router.push({ name: routeName, params: { id: props.projectId } })
  }
}
</script>

<style scoped>
.step-navigation {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  margin-top: 24px;
  border-top: 1px solid #eee;
}

.nav-buttons {
  display: flex;
  gap: 12px;
}
</style>
