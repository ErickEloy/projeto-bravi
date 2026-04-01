import { useState, useEffect, useCallback } from "react";
import client from "../api/client";
import TaskForm from "../components/TaskForm";
import TaskItem from "../components/TaskItem";
import FilterBar from "../components/FilterBar";
import Pagination from "../components/Pagination";
import ShareModal from "../components/ShareModal";

export default function TaskList() {
  const [tasks, setTasks] = useState([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [filters, setFilters] = useState({});
  const [categories, setCategories] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [shareTask, setShareTask] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, owned_only: true, ...filters };
      // Remove empty filter values
      Object.keys(params).forEach((key) => {
        if (params[key] === "" || params[key] === undefined) {
          delete params[key];
        }
      });
      const response = await client.get("/tasks/", { params });
      setTasks(response.data.results || []);
      setCount(response.data.count || 0);
    } catch (err) {
      console.error("Failed to fetch tasks:", err);
    } finally {
      setLoading(false);
    }
  }, [page, filters]);

  const fetchCategories = useCallback(async () => {
    try {
      const response = await client.get("/categories/");
      setCategories(response.data);
    } catch (err) {
      console.error("Failed to fetch categories:", err);
    }
  }, []);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  useEffect(() => {
    fetchCategories();
  }, [fetchCategories]);

  const handleCreate = async (data) => {
    try {
      await client.post("/tasks/", data);
      setShowForm(false);
      setPage(1);
      fetchTasks();
    } catch (err) {
      throw err;
    }
  };

  const handleUpdate = async (data) => {
    try {
      await client.put(`/tasks/${editingTask.id}/`, data);
      setEditingTask(null);
      fetchTasks();
    } catch (err) {
      throw err;
    }
  };

  const handleDelete = async (taskId) => {
    if (!window.confirm("Are you sure you want to delete this task?")) return;
    try {
      await client.delete(`/tasks/${taskId}/`);
      fetchTasks();
    } catch (err) {
      console.error("Failed to delete task:", err);
    }
  };

  const handleToggle = async (task) => {
    try {
      await client.patch(`/tasks/${task.id}/`, {
        is_completed: !task.is_completed,
      });
      fetchTasks();
    } catch (err) {
      console.error("Failed to toggle task:", err);
    }
  };

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
    setPage(1);
  };

  return (
    <div id="task-list-page">
      <div className="page-header">
        <h1>My Tasks</h1>
        <button
          className="btn btn--primary"
          onClick={() => {
            setEditingTask(null);
            setShowForm(!showForm);
          }}
          id="add-task-btn"
        >
          {showForm ? "Cancel" : "+ New Task"}
        </button>
      </div>

      {(showForm || editingTask) && (
        <div className="card" style={{ marginBottom: "var(--space-lg)" }}>
          <TaskForm
            onSubmit={editingTask ? handleUpdate : handleCreate}
            initialData={editingTask}
            categories={categories}
            onCancel={() => {
              setShowForm(false);
              setEditingTask(null);
            }}
          />
        </div>
      )}

      <FilterBar
        filters={filters}
        onChange={handleFilterChange}
        categories={categories}
      />

      {loading ? (
        <div className="loading-screen" style={{ minHeight: "200px" }}>
          <div className="spinner" />
        </div>
      ) : tasks.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📋</div>
          <div className="empty-state-text">No tasks found</div>
          <div className="empty-state-sub">
            Create your first task or adjust your filters
          </div>
        </div>
      ) : (
        <>
          <div className="task-list">
            {tasks.map((task) => (
              <TaskItem
                key={task.id}
                task={task}
                onToggle={handleToggle}
                onEdit={(t) => {
                  setShowForm(false);
                  setEditingTask(t);
                }}
                onDelete={handleDelete}
                onShare={(t) => setShareTask(t)}
              />
            ))}
          </div>

          <Pagination
            currentPage={page}
            totalCount={count}
            pageSize={10}
            onPageChange={setPage}
          />
        </>
      )}

      {shareTask && (
        <ShareModal
          task={shareTask}
          onClose={() => setShareTask(null)}
          onShared={() => {
            setShareTask(null);
            fetchTasks();
          }}
        />
      )}
    </div>
  );
}
