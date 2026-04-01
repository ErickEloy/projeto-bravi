import { useState, useEffect } from "react";

export default function TaskForm({
  onSubmit,
  initialData = null,
  categories = [],
  onCancel,
}) {
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    priority: "medium",
    due_date: "",
    category: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (initialData) {
      setFormData({
        title: initialData.title || "",
        description: initialData.description || "",
        priority: initialData.priority || "medium",
        due_date: initialData.due_date || "",
        category: initialData.category || "",
      });
    }
  }, [initialData]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const data = { ...formData };
      if (!data.due_date) delete data.due_date;
      if (!data.category) data.category = null;
      else data.category = parseInt(data.category, 10);

      await onSubmit(data);
      if (!initialData) {
        setFormData({
          title: "",
          description: "",
          priority: "medium",
          due_date: "",
          category: "",
        });
      }
    } catch (err) {
      setError(
        err.response?.data?.title?.[0] ||
          err.response?.data?.detail ||
          "Failed to save task."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} id="task-form">
      {error && <div className="alert alert--error">{error}</div>}

      <div className="form-group">
        <label htmlFor="task-title" className="form-label">
          Title
        </label>
        <input
          type="text"
          id="task-title"
          name="title"
          className="form-input"
          value={formData.title}
          onChange={handleChange}
          placeholder="What needs to be done?"
          required
          autoFocus
        />
      </div>

      <div className="form-group">
        <label htmlFor="task-description" className="form-label">
          Description
        </label>
        <textarea
          id="task-description"
          name="description"
          className="form-input form-textarea"
          value={formData.description}
          onChange={handleChange}
          placeholder="Add details (optional)"
        />
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="task-priority" className="form-label">
            Priority
          </label>
          <select
            id="task-priority"
            name="priority"
            className="form-input form-select"
            value={formData.priority}
            onChange={handleChange}
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="task-due-date" className="form-label">
            Due Date
          </label>
          <input
            type="date"
            id="task-due-date"
            name="due_date"
            className="form-input"
            value={formData.due_date}
            onChange={handleChange}
          />
        </div>
      </div>

      <div className="form-group">
        <label htmlFor="task-category" className="form-label">
          Category
        </label>
        <select
          id="task-category"
          name="category"
          className="form-input form-select"
          value={formData.category}
          onChange={handleChange}
        >
          <option value="">No category</option>
          {categories.map((cat) => (
            <option key={cat.id} value={cat.id}>
              {cat.name}
            </option>
          ))}
        </select>
      </div>

      <div style={{ display: "flex", gap: "var(--space-sm)" }}>
        <button
          type="submit"
          className="btn btn--primary"
          disabled={loading}
          id="task-submit"
        >
          {loading
            ? "Saving..."
            : initialData
            ? "Update Task"
            : "Create Task"}
        </button>
        {onCancel && (
          <button
            type="button"
            className="btn btn--secondary"
            onClick={onCancel}
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
