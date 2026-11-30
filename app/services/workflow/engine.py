from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.settings import settings
from app.helper.log import get_logger
from app.services.workflow.task_map import NEXT_NODE

logger = get_logger(__name__)


class WorkflowEngine:
    """SpiffWorkflow 适配层；流程定义不可用时退化为确定性状态机。"""

    def __init__(self, bpmn_path: str | None = None) -> None:
        self.bpmn_path = Path(bpmn_path or settings.BPMN_DIR) / 'vulnerability_closure.bpmn'
        self._spec: Any = None
        self._workflow_cls: Any = None
        self._task_state: Any = None
        self.enabled = False
        self._load()

    def _load(self) -> None:
        try:
            from SpiffWorkflow.bpmn.parser.BpmnParser import BpmnParser
            from SpiffWorkflow.bpmn.workflow import BpmnWorkflow
            from SpiffWorkflow.task import TaskState
        except ImportError as exc:
            logger.warning('spiffworkflow_unavailable', extra={'extra': {'error': str(exc)}})
            return
        if not self.bpmn_path.exists():
            logger.warning('bpmn_file_missing', extra={'extra': {'path': str(self.bpmn_path)}})
            return
        try:
            parser = BpmnParser()
            parser.add_bpmn_file(str(self.bpmn_path))
            self._spec = parser.get_spec('vulnerability_closure')
            self._workflow_cls = BpmnWorkflow
            self._task_state = TaskState.READY
            self.enabled = True
            logger.info('spiffworkflow_enabled', extra={'extra': {'path': str(self.bpmn_path)}})
        except Exception as exc:
            logger.warning('spiffworkflow_parse_failed', extra={'extra': {'error': str(exc)}})

    def _new_workflow(self) -> Any:
        if not self.enabled or self._workflow_cls is None:
            return None
        workflow = self._workflow_cls(self._spec)
        workflow.do_engine_steps()
        return workflow

    def _ready_tasks(self, workflow: Any) -> list[Any]:
        if workflow is None:
            return []
        return [task for task in workflow.get_tasks_iterator() if task.state == self._task_state]

    @staticmethod
    def _node_name(task: Any) -> str:
        return getattr(task.task_spec, 'name', None) or getattr(task.task_spec, 'id', '') or ''

    def _ready_node(self, workflow: Any) -> str:
        tasks = self._ready_tasks(workflow)
        return self._node_name(tasks[0]) if tasks else ''

    def _complete_node(self, workflow: Any, node_key: str, variables: dict[str, Any] | None) -> bool:
        tasks = self._ready_tasks(workflow)
        target = next((task for task in tasks if self._node_name(task) == node_key), tasks[0] if tasks else None)
        if target is None:
            return False
        target.data.update(variables or {})
        target.complete()
        workflow.do_engine_steps()
        return True

    def initial_node(self) -> str:
        workflow = self._new_workflow()
        return self._ready_node(workflow) if workflow is not None else NEXT_NODE['discover']

    def advance(self, current_node: str, variables: dict[str, Any] | None = None) -> str:
        fallback = NEXT_NODE.get(current_node, '')
        workflow = self._new_workflow()
        if workflow is None:
            return fallback
        replay = self.initial_node()
        visited: set[str] = set()
        while replay and replay != current_node and replay not in visited:
            visited.add(replay)
            if not self._complete_node(workflow, replay, None):
                return fallback
            replay = self._ready_node(workflow)
        if replay != current_node:
            return fallback
        if not self._complete_node(workflow, current_node, variables):
            return fallback
        return self._ready_node(workflow) or fallback


workflow_engine = WorkflowEngine()
