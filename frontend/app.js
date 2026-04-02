const today = new Date().toISOString().split("T")[0];

function showFeedback(message, type) {
  const el = document.getElementById("feedback");
  el.textContent = message;
  el.className = `feedback ${type}`;
  setTimeout(() => { el.className = "feedback hidden"; }, 3000);
}

function isOverdue(dueDate) {
  return dueDate && dueDate < today;
}

function createTaskCard(task) {
  const li = document.createElement("li");
  li.className = "task-card";
  li.dataset.id = task.id;

  const dueDateHtml = task.due_date
    ? `<div class="task-due${isOverdue(task.due_date) && !task.completed ? " overdue" : ""}">Due: ${task.due_date}</div>`
    : "";

  const completeBtn = !task.completed
    ? `<button class="btn-complete">Complete</button>`
    : "";

  li.innerHTML = `
    <div class="task-info">
      <div class="task-title">${escapeHtml(task.title)}</div>
      ${task.description ? `<div class="task-description">${escapeHtml(task.description)}</div>` : ""}
      ${dueDateHtml}
    </div>
    <div class="task-actions">
      ${completeBtn}
      <button class="btn-delete">Delete</button>
    </div>
  `;

  if (!task.completed) {
    li.querySelector(".btn-complete").addEventListener("click", () => completeTask(task.id));
  }
  li.querySelector(".btn-delete").addEventListener("click", () => removeTask(task.id));

  return li;
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function renderTasks(tasks) {
  const activeList = document.getElementById("active-list");
  const completedList = document.getElementById("completed-list");
  activeList.innerHTML = "";
  completedList.innerHTML = "";

  const active = tasks
    .filter(t => !t.completed)
    .sort((a, b) => {
      if (!a.due_date) return 1;
      if (!b.due_date) return -1;
      return a.due_date.localeCompare(b.due_date);
    });

  const completed = tasks.filter(t => t.completed);

  active.forEach(t => activeList.appendChild(createTaskCard(t)));
  completed.forEach(t => completedList.appendChild(createTaskCard(t)));
}

async function loadTasks() {
  const tasks = await getTasks();
  renderTasks(tasks);
}

async function completeTask(id) {
  try {
    await updateTask(id, { completed: 1 });
    showFeedback("Task completed!", "success");
    await loadTasks();
  } catch {
    showFeedback("Failed to complete task.", "error");
  }
}

async function removeTask(id) {
  try {
    await deleteTask(id);
    showFeedback("Task deleted.", "success");
    await loadTasks();
  } catch {
    showFeedback("Failed to delete task.", "error");
  }
}

document.getElementById("add-task-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = document.getElementById("title").value.trim();
  const description = document.getElementById("description").value.trim();
  const dueDate = document.getElementById("due-date").value;
  try {
    await createTask(title, description, dueDate);
    e.target.reset();
    showFeedback("Task added!", "success");
    await loadTasks();
  } catch {
    showFeedback("Failed to add task.", "error");
  }
});

document.getElementById("search").addEventListener("input", async (e) => {
  const q = e.target.value.trim();
  const tasks = q ? await getTasks(q) : await getTasks();
  renderTasks(tasks);
});

loadTasks();
