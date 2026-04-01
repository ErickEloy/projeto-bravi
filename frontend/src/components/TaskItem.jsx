export default function TaskItem({ task, onToggle, onEdit, onDelete, onShare }) {
  const isOwner = task.is_owner;

  return (
    <div
      className={`task-item ${task.is_completed ? "task-item--completed" : ""}`}
      id={`task-item-${task.id}`}
    >
      <button
        className={`task-checkbox ${
          task.is_completed ? "task-checkbox--checked" : ""
        }`}
        onClick={() => onToggle(task)}
        title={task.is_completed ? "Mark as pending" : "Mark as completed"}
        id={`task-toggle-${task.id}`}
      >
        {task.is_completed ? "✓" : ""}
      </button>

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
          {task.category_detail && (
            <span>📁 {task.category_detail.name}</span>
          )}
          {task.due_date && <span>📅 {task.due_date}</span>}
          {!isOwner && (
            <span className="shared-badge">
              👤 {task.owner}
            </span>
          )}
        </div>
      </div>

      <div className="task-actions">
        {isOwner && (
          <>
            <button
              className="btn btn--ghost btn--sm"
              onClick={() => onShare(task)}
              title="Share task"
              id={`task-share-${task.id}`}
            >
              🔗
            </button>
            <button
              className="btn btn--ghost btn--sm"
              onClick={() => onEdit(task)}
              title="Edit task"
              id={`task-edit-${task.id}`}
            >
              ✏️
            </button>
            <button
              className="btn btn--ghost btn--sm"
              onClick={() => onDelete(task.id)}
              title="Delete task"
              id={`task-delete-${task.id}`}
            >
              🗑️
            </button>
          </>
        )}
      </div>
    </div>
  );
}
