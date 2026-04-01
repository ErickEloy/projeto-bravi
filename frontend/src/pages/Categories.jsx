import { useState, useEffect, useCallback } from "react";
import client from "../api/client";
import CategoryForm from "../components/CategoryForm";

export default function Categories() {
  const [categories, setCategories] = useState([]);
  const [editingCategory, setEditingCategory] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);

  const fetchCategories = useCallback(async () => {
    try {
      const response = await client.get("/categories/");
      setCategories(response.data);
    } catch (err) {
      console.error("Failed to fetch categories:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCategories();
  }, [fetchCategories]);

  const handleCreate = async (name) => {
    await client.post("/categories/", { name });
    setShowForm(false);
    fetchCategories();
  };

  const handleUpdate = async (name) => {
    await client.put(`/categories/${editingCategory.id}/`, { name });
    setEditingCategory(null);
    fetchCategories();
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this category? Tasks in it won't be deleted."))
      return;
    try {
      await client.delete(`/categories/${id}/`);
      fetchCategories();
    } catch (err) {
      console.error("Failed to delete category:", err);
    }
  };

  return (
    <div id="categories-page">
      <div className="page-header">
        <h1>Categories</h1>
        <button
          className="btn btn--primary"
          onClick={() => {
            setEditingCategory(null);
            setShowForm(!showForm);
          }}
          id="add-category-btn"
        >
          {showForm ? "Cancel" : "+ New Category"}
        </button>
      </div>

      {(showForm || editingCategory) && (
        <div className="card" style={{ marginBottom: "var(--space-lg)" }}>
          <CategoryForm
            onSubmit={editingCategory ? handleUpdate : handleCreate}
            initialName={editingCategory?.name || ""}
            onCancel={() => {
              setShowForm(false);
              setEditingCategory(null);
            }}
          />
        </div>
      )}

      {loading ? (
        <div className="loading-screen" style={{ minHeight: "200px" }}>
          <div className="spinner" />
        </div>
      ) : categories.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📂</div>
          <div className="empty-state-text">No categories yet</div>
          <div className="empty-state-sub">
            Create categories to organize your tasks
          </div>
        </div>
      ) : (
        <div className="category-list">
          {categories.map((cat) => (
            <div key={cat.id} className="category-item" id={`category-${cat.id}`}>
              <span className="category-name">{cat.name}</span>
              <div className="category-actions">
                <button
                  className="btn btn--ghost btn--sm"
                  onClick={() => {
                    setShowForm(false);
                    setEditingCategory(cat);
                  }}
                  id={`category-edit-${cat.id}`}
                >
                  ✏️
                </button>
                <button
                  className="btn btn--ghost btn--sm"
                  onClick={() => handleDelete(cat.id)}
                  id={`category-delete-${cat.id}`}
                >
                  🗑️
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
