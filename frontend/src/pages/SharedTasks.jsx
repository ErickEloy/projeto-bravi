import { useState, useEffect, useCallback } from "react";
import client from "../api/client";
import TaskForm from "../components/TaskForm";

export default function SharedTasks() {
  const [tasks, setTasks] = useState([]);
  const [categories, setCategories] = useState([]);
  const [editingTask, setEditingTask] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchSharedTasks = useCallback(async () => {
    try {
      const response = await client.get("/tasks/", {
        params: { shared_only: true, page_size: 50 },
      });
      setTasks(response.data.results || []);
    } catch (err) {
      console.error("Failed to fetch shared tasks:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchCategories = useCallback(async () => {
    try {
      const response = await client.get("/categories/");
      setCategories(response.data);
    } catch (err) {
      console.error("Failed to fetch categories:", err);
    }
  }, []);

  useEffect(() => {
    fetchSharedTasks();
    fetchCategories();
  }, [fetchSharedTasks, fetchCategories]);

  const handleToggle = async (task) => {
    try {
      await client.patch(`/tasks/${task.id}/`, {
        is_completed: !task.is_completed,
      });
      fetchSharedTasks();
    } catch (err) {
      console.error("Failed to toggle task:", err);
    }
  };

  const handleUpdate = async (data) => {
    try {
      await client.put(`/tasks/${editingTask.id}/`, data);
      setEditingTask(null);
      fetchSharedTasks();
    } catch (err) {
      throw err;
    }
  };

  if (loading) {
    return (
      <div className="loading-screen" style={{ minHeight: "200px" }}>
        <div className="spinner" />
      </div>
    );
  }

  return (
    <div id="shared-tasks-page">
      <div className="page-header">
        <h1>Shared With Me</h1>
      </div>

      {editingTask && (
        <div className="card" style={{ marginBottom: "var(--space-lg)" }}>
          <TaskForm
            onSubmit={handleUpdate}
            initialData={editingTask}
            categories={categories}
            onCancel={() => setEditingTask(null)}
          />
        </div>
      )}

      {tasks.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">👥</div>
          <div className="empty-state-text">No shared tasks</div>
          <div className="empty-state-sub">
            When someone shares a task with you, it will appear here
          </div>
        </div>
      ) : (
        <div className="task-list">
          {tasks.map((task) => {
            const canEdit = task.shared_permission === "edit";

            return (
              <div
                key={task.id}
                className={`task-item ${task.is_completed ? "task-item--completed" : ""}`}
                id={`shared-task-${task.id}`}
              >
                {/* Toggle checkbox — clickable only for edit permission */}
                {canEdit ? (
                  <button
                    className={`task-checkbox ${
                      task.is_completed ? "task-checkbox--checked" : ""
                    }`}
                    onClick={() => handleToggle(task)}
                    title={task.is_completed ? "Mark as pending" : "Mark as completed"}
                  >
                    {task.is_completed ? "✓" : ""}
                  </button>
                ) : (
                  <div
                    className={`task-checkbox ${
                      task.is_completed ? "task-checkbox--checked" : ""
                    }`}
                    style={{ cursor: "default", opacity: 0.5 }}
                    title="View-only — cannot toggle"
                  >
                    {task.is_completed ? "✓" : ""}
                  </div>
                )}

                <div className="task-info">
                  <div
                    className={`task-title ${
                      task.is_completed ? "task-title--completed" : ""
                    }`}
                  >
                    {task.title}
                  </div>
                  <div className="task-meta">
                    <span className={`badge badge--${task.priority}`}>
                      {task.priority}
                    </span>
                    <span className={`badge badge--${task.shared_permission}`}>
                      {canEdit ? "✏️ can edit" : "👁️ view only"}
                    </span>
                    {task.category_detail && (
                      <span>📁 {task.category_detail.name}</span>
                    )}
                    {task.due_date && <span>📅 {task.due_date}</span>}
                    <span className="shared-badge">👤 from {task.owner}</span>
                  </div>
                  {task.description && (
                    <p
                      style={{
                        fontSize: "var(--font-size-sm)",
                        color: "var(--color-text-secondary)",
                        marginTop: "var(--space-xs)",
                      }}
                    >
                      {task.description}
                    </p>
                  )}
                </div>

                {/* Edit button — only for edit permission */}
                {canEdit && (
                  <div className="task-actions">
                    <button
                      className="btn btn--ghost btn--sm"
                      onClick={() => setEditingTask(task)}
                      title="Edit task"
                    >
                      ✏️
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
