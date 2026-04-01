export default function FilterBar({ filters, onChange, categories = [] }) {
  const handleChange = (field, value) => {
    onChange({ ...filters, [field]: value });
  };

  const handleClear = () => {
    onChange({});
  };

  const hasActiveFilters = Object.values(filters).some(
    (v) => v !== "" && v !== undefined
  );

  return (
    <div className="filter-bar" id="filter-bar">
      <div className="form-group">
        <label className="form-label">Search</label>
        <input
          type="text"
          className="form-input"
          placeholder="Search tasks..."
          value={filters.search || ""}
          onChange={(e) => handleChange("search", e.target.value)}
          id="filter-search"
        />
      </div>

      <div className="form-group">
        <label className="form-label">Status</label>
        <select
          className="form-input form-select"
          value={filters.is_completed ?? ""}
          onChange={(e) => handleChange("is_completed", e.target.value)}
          id="filter-status"
        >
          <option value="">All</option>
          <option value="true">Completed</option>
          <option value="false">Pending</option>
        </select>
      </div>

      <div className="form-group">
        <label className="form-label">Priority</label>
        <select
          className="form-input form-select"
          value={filters.priority || ""}
          onChange={(e) => handleChange("priority", e.target.value)}
          id="filter-priority"
        >
          <option value="">All</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </div>

      <div className="form-group">
        <label className="form-label">Category</label>
        <select
          className="form-input form-select"
          value={filters.category || ""}
          onChange={(e) => handleChange("category", e.target.value)}
          id="filter-category"
        >
          <option value="">All</option>
          {categories.map((cat) => (
            <option key={cat.id} value={cat.id}>
              {cat.name}
            </option>
          ))}
        </select>
      </div>

      {hasActiveFilters && (
        <button
          className="btn btn--ghost btn--sm"
          onClick={handleClear}
          style={{ alignSelf: "flex-end", marginBottom: "2px" }}
          id="filter-clear"
        >
          Clear filters
        </button>
      )}
    </div>
  );
}
