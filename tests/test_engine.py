from app.services.orchestrator import run_sync
from orchestrator.state import TaskStatus


def test_run_sync_completes_all_tasks(tmp_path):
    state = run_sync()
    assert all(task.status == TaskStatus.COMPLETED for task in state.tasks.values())
    assert state.completed_at is not None
