<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <h2>上传数据文件</h2>
      </template>

      <el-steps :active="currentStep" align-center style="margin-bottom: 30px;">
        <el-step title="上传Excel数据" />
        <el-step title="上传JSON结构" />
        <el-step title="完成" />
      </el-steps>

      <!-- Excel上传 -->
      <el-form label-width="120px">
        <el-form-item label="Excel数据文件">
          <el-upload
            ref="excelUpload"
            :auto-upload="false"
            :limit="1"
            :on-change="handleExcelChange"
            accept=".xlsx,.xls"
          >
            <el-button type="primary">选择Excel文件</el-button>
          </el-upload>
          <el-button
            v-if="excelFile"
            type="success"
            style="margin-left: 10px;"
            @click="uploadExcel"
            :loading="uploading"
          >
            上传
          </el-button>
        </el-form-item>

        <!-- JSON上传 -->
        <el-form-item label="问卷结构JSON">
          <el-upload
            ref="jsonUpload"
            :auto-upload="false"
            :limit="1"
            :on-change="handleJsonChange"
            accept=".json"
          >
            <el-button type="primary">选择JSON文件</el-button>
          </el-upload>
          <el-button
            v-if="jsonFile"
            type="success"
            style="margin-left: 10px;"
            @click="uploadJson"
            :loading="uploading"
          >
            上传
          </el-button>
        </el-form-item>

      </el-form>

      <!-- 步骤导航 -->
      <StepNavigation
        :project-id="projectId"
        current-step="upload"
        :can-next="bothUploaded"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { uploadApi } from '@/api/upload'
import StepNavigation from '@/components/StepNavigation.vue'

const router = useRouter()
const route = useRoute()
const projectId = route.params.id as string

const currentStep = ref(0)
const excelFile = ref<File | null>(null)
const jsonFile = ref<File | null>(null)
const uploading = ref(false)
const bothUploaded = ref(false)

const handleExcelChange = (file: any) => {
  excelFile.value = file.raw
}

const handleJsonChange = (file: any) => {
  jsonFile.value = file.raw
}

const uploadExcel = async () => {
  if (!excelFile.value) return

  uploading.value = true
  try {
    await uploadApi.uploadExcel(projectId, excelFile.value)
    ElMessage.success('Excel文件上传成功')
    currentStep.value = 1
    checkBothUploaded()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

const uploadJson = async () => {
  if (!jsonFile.value) return

  uploading.value = true
  try {
    await uploadApi.uploadStructure(projectId, jsonFile.value)
    ElMessage.success('JSON文件上传成功')
    currentStep.value = 2
    checkBothUploaded()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

const checkBothUploaded = () => {
  if (currentStep.value >= 2) {
    bothUploaded.value = true
  }
}
</script>
