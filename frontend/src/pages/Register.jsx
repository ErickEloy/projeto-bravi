import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    username: "",
    email: "",
    password: "",
    password_confirm: "",
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    // Clear field-level error on change
    if (errors[e.target.name]) {
      setErrors({ ...errors, [e.target.name]: null });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setLoading(true);

    try {
      await register(formData);
      navigate("/login");
    } catch (err) {
      if (err.response?.data) {
        setErrors(err.response.data);
      } else {
        setErrors({ non_field_errors: ["Registration failed. Please try again."] });
      }
    } finally {
      setLoading(false);
    }
  };

  const getError = (field) => {
    const err = errors[field];
    if (Array.isArray(err)) return err[0];
    if (typeof err === "string") return err;
    return null;
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-header">
          <h1 className="auth-title">Create account</h1>
          <p className="auth-subtitle">Get started with your to-do list</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form" id="register-form">
          {errors.non_field_errors && (
            <div className="alert alert--error">
              {errors.non_field_errors[0]}
            </div>
          )}

          <div className="form-group">
            <label htmlFor="reg-username" className="form-label">
              Username
            </label>
            <input
              type="text"
              id="reg-username"
              name="username"
              className={`form-input ${getError("username") ? "form-input--error" : ""}`}
              value={formData.username}
              onChange={handleChange}
              placeholder="Choose a username"
              required
              autoFocus
            />
            {getError("username") && (
              <span className="form-error">{getError("username")}</span>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="reg-email" className="form-label">
              Email
            </label>
            <input
              type="email"
              id="reg-email"
              name="email"
              className={`form-input ${getError("email") ? "form-input--error" : ""}`}
              value={formData.email}
              onChange={handleChange}
              placeholder="you@example.com"
              required
            />
            {getError("email") && (
              <span className="form-error">{getError("email")}</span>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="reg-password" className="form-label">
              Password
            </label>
            <input
              type="password"
              id="reg-password"
              name="password"
              className={`form-input ${getError("password") ? "form-input--error" : ""}`}
              value={formData.password}
              onChange={handleChange}
              placeholder="At least 8 characters"
              required
            />
            {getError("password") && (
              <span className="form-error">{getError("password")}</span>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="reg-password-confirm" className="form-label">
              Confirm Password
            </label>
            <input
              type="password"
              id="reg-password-confirm"
              name="password_confirm"
              className={`form-input ${getError("password_confirm") ? "form-input--error" : ""}`}
              value={formData.password_confirm}
              onChange={handleChange}
              placeholder="Repeat your password"
              required
            />
            {getError("password_confirm") && (
              <span className="form-error">{getError("password_confirm")}</span>
            )}
          </div>

          <button
            type="submit"
            className="btn btn--primary btn--full"
            disabled={loading}
            id="register-submit"
          >
            {loading ? "Creating account..." : "Create Account"}
          </button>
        </form>

        <p className="auth-footer">
          Already have an account?{" "}
          <Link to="/login" className="auth-link">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
