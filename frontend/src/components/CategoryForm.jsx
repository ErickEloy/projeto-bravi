import { useState } from "react";

export default function CategoryForm({ onSubmit, initialName = "", onCancel }) {
  const [name, setName] = useState(initialName);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setError("");
    setLoading(true);

    try {
      await onSubmit(name.trim());
      if (!initialName) setName("");
    } catch (err) {
      setError(
        err.response?.data?.name?.[0] ||
          err.response?.data?.detail ||
          "Failed to save category."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} id="category-form">
      {error && <div className="alert alert--error">{error}</div>}
      <div className="form-inline">
        <div className="form-group">
          <label htmlFor="category-name" className="form-label">
            Category Name
          </label>
          <input
            type="text"
            id="category-name"
            className="form-input"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Work, Personal, Shopping"
            required
            autoFocus
          />
        </div>
        <button
          type="submit"
          className="btn btn--primary"
          disabled={loading}
          id="category-submit"
        >
          {loading ? "Saving..." : initialName ? "Update" : "Create"}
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
