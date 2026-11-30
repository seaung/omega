import { get, post } from './client'

export interface WorkflowTask {
  task_id: number
  instance_id: number
  business_type: string
  business_id: number
  node_key: string
  node_name: string
  assignee_id: number | null
  due_at: string | null
  variables: Record<string, unknown>
}

export function listTodo(limit = 100) {
  return get<WorkflowTask[]>('/workflow/todo', { limit })
}

export function completeTask(taskId: number, payload: { action: string; comment?: string; assignee_id?: number; variables?: Record<string, unknown> }) {
  return post<{ task_id: number; instance_id: number; status: string; next_node: string }>(
    `/workflow/tasks/${taskId}/complete`,
    payload,
  )
}

export function workflowHistory(instanceId: number) {
  return get<Array<{ id: number; node_key: string; action: string; operator_id: number | null; comment: string | null; created_time: string }>>(
    `/workflow/instances/${instanceId}/history`,
  )
}
