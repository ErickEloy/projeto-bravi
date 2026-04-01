import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  if (!isAuthenticated) return null;

  return (
    <nav className="navbar" id="main-navbar">
      <div className="navbar-brand">
        <NavLink to="/" className="navbar-logo">
          ✅ To-Do
        </NavLink>
      </div>

      <div className="navbar-links">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `navbar-link ${isActive ? "navbar-link--active" : ""}`
          }
        >
          Dashboard
        </NavLink>
        <NavLink
          to="/tasks"
          className={({ isActive }) =>
            `navbar-link ${isActive ? "navbar-link--active" : ""}`
          }
        >
          Tasks
        </NavLink>
        <NavLink
          to="/categories"
          className={({ isActive }) =>
            `navbar-link ${isActive ? "navbar-link--active" : ""}`
          }
        >
          Categories
        </NavLink>
        <NavLink
          to="/shared"
          className={({ isActive }) =>
            `navbar-link ${isActive ? "navbar-link--active" : ""}`
          }
        >
          Shared
        </NavLink>
      </div>

      <div className="navbar-user">
        <span className="navbar-username">{user?.username}</span>
        <button
          onClick={handleLogout}
          className="btn btn--ghost btn--sm"
          id="logout-btn"
        >
          Logout
        </button>
      </div>
    </nav>
  );
}
