import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomePage.vue'),
    meta: { title: '首页' },
  },
  {
    path: '/project/:id/upload',
    name: 'Upload',
    component: () => import('@/views/UploadPage.vue'),
    meta: { title: '上传数据' },
  },
  {
    path: '/project/:id/config',
    name: 'Config',
    component: () => import('@/views/ConfigPage.vue'),
    meta: { title: '配置分析' },
  },
  {
    path: '/project/:id/analysis',
    name: 'Analysis',
    component: () => import('@/views/AnalysisPage.vue'),
    meta: { title: '分析进度' },
  },
  {
    path: '/project/:id/results',
    name: 'Results',
    component: () => import('@/views/ResultsPage.vue'),
    meta: { title: '查看结果' },
  },
  {
    path: '/project/:id/report',
    name: 'Report',
    component: () => import('@/views/ReportPage.vue'),
    meta: { title: '报告编辑' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title as string} - 问卷分析系统` || '问卷分析系统'
  next()
})

export default router
