import { useState } from "react";
import client from "../api/client";

export default function ShareModal({ task, onClose, onShared }) {
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [permission, setPermission] = useState("view");
  const [shares, setShares] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [sharesLoaded, setSharesLoaded] = useState(false);

  // Load existing shares on mount
  useState(() => {
    const loadShares = async () => {
      try {
        const response = await client.get(`/tasks/${task.id}/shares/`);
        setShares(response.data);
        setSharesLoaded(true);
      } catch (err) {
        console.error("Failed to load shares:", err);
      }
    };
    loadShares();
  });

  const handleSearch = async (query) => {
    setSearchQuery(query);
    if (query.length < 2) {
      setSearchResults([]);
      return;
    }

    try {
      const response = await client.get("/auth/users/", {
        params: { search: query },
      });
      setSearchResults(response.data);
    } catch (err) {
      console.error("User search failed:", err);
    }
  };

  const handleShare = async () => {
    if (!selectedUser) return;
    setError("");
    setLoading(true);

    try {
      await client.post(`/tasks/${task.id}/share/`, {
        shared_with: selectedUser.id,
        permission,
      });
      setSelectedUser(null);
      setSearchQuery("");
      setSearchResults([]);
      // Refresh shares list
      const response = await client.get(`/tasks/${task.id}/shares/`);
      setShares(response.data);
      onShared();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Failed to share task. User may already have access."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleUnshare = async (userId) => {
    try {
      await client.delete(`/tasks/${task.id}/unshare/${userId}/`);
      setShares(shares.filter((s) => s.shared_with !== userId));
    } catch (err) {
      console.error("Failed to revoke share:", err);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()} id="share-modal">
        <div className="modal-header">
          <h2 className="modal-title">Share "{task.title}"</h2>
          <button className="modal-close" onClick={onClose}>
            ✕
          </button>
        </div>

        {error && <div className="alert alert--error">{error}</div>}

        {/* Search users */}
        <div className="form-group">
          <label className="form-label">Search users</label>
          <input
            type="text"
            className="form-input"
            placeholder="Type a username..."
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            id="share-user-search"
          />
        </div>

        {/* Search results */}
        {searchResults.length > 0 && !selectedUser && (
          <div
            style={{
              marginBottom: "var(--space-md)",
              maxHeight: "150px",
              overflowY: "auto",
            }}
          >
            {searchResults.map((u) => (
              <div
                key={u.id}
                onClick={() => {
                  setSelectedUser(u);
                  setSearchQuery(u.username);
                  setSearchResults([]);
                }}
                style={{
                  padding: "var(--space-sm) var(--space-md)",
                  cursor: "pointer",
                  borderRadius: "var(--radius-sm)",
                  transition: "background var(--transition-fast)",
                }}
                onMouseEnter={(e) =>
                  (e.target.style.backgroundColor = "var(--color-bg-hover)")
                }
                onMouseLeave={(e) =>
                  (e.target.style.backgroundColor = "transparent")
                }
              >
                {u.username}
              </div>
            ))}
          </div>
        )}

        {/* Selected user + permission */}
        {selectedUser && (
          <div
            style={{
              display: "flex",
              gap: "var(--space-sm)",
              alignItems: "flex-end",
              marginBottom: "var(--space-md)",
            }}
          >
            <div className="form-group" style={{ flex: 1, marginBottom: 0 }}>
              <label className="form-label">Permission</label>
              <select
                className="form-input form-select"
                value={permission}
                onChange={(e) => setPermission(e.target.value)}
                id="share-permission"
              >
                <option value="view">View only</option>
                <option value="edit">Can edit</option>
              </select>
            </div>
            <button
              className="btn btn--primary"
              onClick={handleShare}
              disabled={loading}
              id="share-submit"
            >
              {loading ? "Sharing..." : "Share"}
            </button>
          </div>
        )}

        {/* Existing shares */}
        {sharesLoaded && shares.length > 0 && (
          <div>
            <h3
              style={{
                fontSize: "var(--font-size-sm)",
                color: "var(--color-text-secondary)",
                marginBottom: "var(--space-sm)",
                textTransform: "uppercase",
                letterSpacing: "0.05em",
              }}
            >
              Shared with
            </h3>
            {shares.map((share) => (
              <div
                key={share.id}
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  padding: "var(--space-sm) 0",
                  borderBottom: "1px solid var(--color-border)",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: "var(--space-sm)" }}>
                  <span>{share.shared_with_username}</span>
                  <span className={`badge badge--${share.permission}`}>
                    {share.permission}
                  </span>
                </div>
                <button
                  className="btn btn--ghost btn--sm"
                  onClick={() => handleUnshare(share.shared_with)}
                  title="Revoke access"
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
