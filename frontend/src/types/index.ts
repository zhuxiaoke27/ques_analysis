// 项目相关类型
export interface Project {
  id: string
  name: string
  description?: string
  created_at: string
  updated_at: string
  status: ProjectStatus
  excel_file_path?: string | null
  json_structure_path?: string | null
  descriptive_stats_path?: string | null
  cross_analysis_path?: string | null
  report_path?: string | null
}

// 使用字符串字面量类型而不是enum，因为后端返回的是字符串
export type ProjectStatus = 'created' | 'uploaded' | 'configured' | 'analyzing' | 'completed' | 'error'

// 问卷结构类型
export interface SurveyStructure {
  survey_name: string
  questions: Question[]
}

export interface Question {
  question: string
  options: string[]
  type?: 'single' | 'multiple' | 'text'
}

// 分析配置类型
export interface AnalysisConfig {
  cross_analysis: CrossAnalysisPair[]
  sort_questions: Record<string, string[]>
  ai_config: AIConfig
}

export interface CrossAnalysisPair {
  question_1: string
  question_2: string
}

export interface AIConfig {
  provider: 'openai_compatible' | 'openai' | 'custom'
  model_id: string
  model_name: string
  api_key: string
  base_url: string
}

// 分析结果类型
export interface DescriptiveStats {
  project_name: string
  questions: QuestionResult[]
}

export interface QuestionResult {
  question_text: string
  question_type: 'single' | 'multiple'
  base_data: BaseData[]
}

export interface BaseData {
  sample_size: number
  distribution: Record<string, number>
}

// 交叉分析结果类型
export interface CrossAnalysisResult {
  question_1: string
  question_2: string
  sample_size: number
  results: CrossAnalysisGroup[]
}

export interface CrossAnalysisGroup {
  group: string
  sample_size: number
  distribution: Record<string, number>
}

// 报告类型
export interface Report {
  id: string
  project_id: string
  content: string
  created_at: string
  updated_at: string
}

// 任务状态类型
export interface TaskStatus {
  task_id: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress: number
  message: string
  result?: any
}
