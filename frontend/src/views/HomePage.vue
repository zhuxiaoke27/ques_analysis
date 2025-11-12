<template>
  <div class="page-container">
    <el-container>
      <el-header height="60px" style="background-color: #fff; box-shadow: 0 2px 4px rgba(0,0,0,.12);">
        <div style="display: flex; align-items: center; height: 100%; padding: 0 20px;">
          <h2 style="margin: 0; color: #409eff;">问卷分析系统</h2>
        </div>
      </el-header>

      <el-main>
        <div style="max-width: 1200px; margin: 40px auto;">
          <el-row :gutter="20" style="margin-bottom: 20px;">
            <el-col :span="24">
              <el-button type="primary" size="large" @click="createProject">
                <el-icon style="margin-right: 8px;"><Plus /></el-icon>
                创建新项目
              </el-button>
            </el-col>
          </el-row>

          <el-card shadow="hover">
            <template #header>
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-weight: bold; font-size: 16px;">我的项目</span>
                <el-input
                  v-model="searchKeyword"
                  placeholder="搜索项目"
                  style="width: 300px;"
                  clearable
                >
                  <template #prefix>
                    <el-icon><Search /></el-icon>
                  </template>
                </el-input>
              </div>
            </template>

            <el-table
              :data="filteredProjects"
              style="width: 100%"
              v-loading="loading"
            >
              <el-table-column prop="name" label="项目名称" min-width="200" />
              <el-table-column prop="description" label="描述" min-width="250" show-overflow-tooltip />
              <el-table-column prop="status" label="状态" width="120">
                <template #default="{ row }">
                  <el-tag :type="getStatusType(row)">
                    {{ getStatusText(row) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="created_at" label="创建时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.created_at) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="400" fixed="right">
                <template #default="{ row }">
                  <div class="action-buttons">
                    <!-- 根据项目进度显示所有可用的操作按钮 -->

                    <!-- 1. 上传数据 - 如果还没上传 -->
                    <el-button
                      v-if="!row.excel_file_path || !row.json_structure_path"
                      size="small"
                      type="primary"
                      link
                      @click="goToUpload(row)"
                    >
                      {{ !row.excel_file_path ? '上传数据' : '补充文件' }}
                    </el-button>

                    <!-- 2. 数据分析 - 如果已上传但未分析 -->
                    <el-button
                      v-if="row.excel_file_path && row.json_structure_path && !row.descriptive_stats_path"
                      size="small"
                      type="warning"
                      link
                      @click="goToConfig(row)"
                    >
                      数据分析
                    </el-button>

                    <!-- 3. 查看数据结果 - 如果已分析 -->
                    <el-button
                      v-if="row.descriptive_stats_path"
                      size="small"
                      type="success"
                      link
                      @click="goToResults(row)"
                    >
                      查看数据
                    </el-button>

                    <!-- 4. 生成报告 - 如果已分析但未生成报告 -->
                    <el-button
                      v-if="row.descriptive_stats_path && !row.report_path"
                      size="small"
                      type="warning"
                      link
                      @click="goToConfig(row)"
                    >
                      生成报告
                    </el-button>

                    <!-- 5. 查看报告 - 如果已生成报告 -->
                    <el-button
                      v-if="row.report_path"
                      size="small"
                      type="success"
                      link
                      @click="goToReport(row)"
                    >
                      查看报告
                    </el-button>

                    <!-- 6. 删除 - 始终显示 -->
                    <el-button size="small" type="danger" link @click="deleteProject(row)">
                      删除
                    </el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>

            <el-empty v-if="!loading && filteredProjects.length === 0" description="暂无项目" />
          </el-card>
        </div>
      </el-main>
    </el-container>

    <!-- 创建项目对话框 -->
    <el-dialog v-model="createDialogVisible" title="创建新项目" width="500px">
      <el-form :model="newProject" label-width="80px" @submit.prevent="handleCreateProject">
        <el-form-item label="项目名称" required>
          <el-input
            v-model="newProject.name"
            placeholder="请输入项目名称"
            @keyup.enter="handleCreateProject"
            autofocus
          />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input
            v-model="newProject.description"
            type="textarea"
            :rows="3"
            placeholder="请输入项目描述（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false" :disabled="loading">取消</el-button>
        <el-button type="primary" @click="handleCreateProject" :loading="loading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import type { Project, ProjectStatus } from '@/types'
import { projectApi } from '@/api/project'

const router = useRouter()

const loading = ref(false)
const projects = ref<Project[]>([])
const searchKeyword = ref('')
const createDialogVisible = ref(false)
const newProject = ref({
  name: '',
  description: '',
})

// 筛选后的项目列表
const filteredProjects = computed(() => {
  if (!searchKeyword.value) return projects.value
  return projects.value.filter((p) =>
    p.name.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
})

// 加载项目列表
const loadProjects = async () => {
  loading.value = true
  try {
    const response = await projectApi.getProjects()
    // 后端直接返回项目数组
    projects.value = response as Project[]
  } catch (error: any) {
    console.error('加载项目列表失败:', error)
    ElMessage.error(error.response?.data?.detail || '加载项目列表失败')
  } finally {
    loading.value = false
  }
}

// 创建项目
const createProject = () => {
  newProject.value = { name: '', description: '' }
  createDialogVisible.value = true
}

const handleCreateProject = async () => {
  if (!newProject.value.name.trim()) {
    ElMessage.warning('请输入项目名称')
    return
  }

  loading.value = true
  try {
    const response = await projectApi.createProject(newProject.value) as Project
    ElMessage.success('项目创建成功！正在跳转...')
    createDialogVisible.value = false

    // 跳转到上传页面
    router.push({ name: 'Upload', params: { id: response.id } })
  } catch (error: any) {
    console.error('创建项目失败:', error)
    ElMessage.error(error.response?.data?.detail || '创建项目失败，请重试')
  } finally {
    loading.value = false
  }
}

// 导航到不同页面
const goToUpload = (project: Project) => {
  router.push({ name: 'Upload', params: { id: project.id } })
}

const goToAnalysis = (project: Project) => {
  router.push({ name: 'Analysis', params: { id: project.id } })
}

const goToResults = (project: Project) => {
  router.push({ name: 'Results', params: { id: project.id } })
}

const goToConfig = (project: Project) => {
  router.push({ name: 'Config', params: { id: project.id } })
}

const goToReport = (project: Project) => {
  router.push({ name: 'Report', params: { id: project.id } })
}

// 删除项目
const deleteProject = async (project: Project) => {
  try {
    await ElMessageBox.confirm(`确定要删除项目 "${project.name}" 吗？`, '确认删除', {
      type: 'warning',
    })

    await projectApi.deleteProject(project.id)
    ElMessage.success('删除成功')

    // 刷新项目列表
    await loadProjects()
  } catch (error: any) {
    // 如果是用户取消，error为'cancel'字符串
    if (error !== 'cancel') {
      console.error('删除项目失败:', error)
      ElMessage.error(error.response?.data?.detail || '删除项目失败')
    }
  }
}

// 根据项目进度自动识别状态
const getProjectStatus = (project: Project): {
  text: string
  type: 'success' | 'info' | 'warning' | 'primary'
} => {
  // 已完成：已生成报告
  if (project.report_path) {
    return { text: '已完成', type: 'success' }
  }

  // 已分析：已完成数据分析但未生成报告
  if (project.descriptive_stats_path) {
    return { text: '已分析', type: 'primary' }
  }

  // 已上传：已上传文件但未分析
  if (project.excel_file_path && project.json_structure_path) {
    return { text: '已上传', type: 'warning' }
  }

  // 待执行：刚创建，未上传任何文件
  return { text: '待执行', type: 'info' }
}

const getStatusType = (project: Project): 'success' | 'info' | 'warning' | 'primary' => {
  return getProjectStatus(project).type
}

const getStatusText = (project: Project): string => {
  return getProjectStatus(project).text
}

// 格式化日期
const formatDate = (dateStr: string): string => {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

onMounted(() => {
  loadProjects()
})
</script>

<style scoped>
.el-header {
  display: flex;
  align-items: center;
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
</style>
