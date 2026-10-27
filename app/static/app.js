(() => {
  const state = { page: 1, perPage: 10, pages: 0, total: 0, items: [] };
  const $ = (id) => document.getElementById(id);
  const statusFilter = $("status-filter");
  const priorityFilter = $("priority-filter");
  const assigneeFilter = $("assignee-filter");

  const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);

  async function loadTickets() {
    const params = new URLSearchParams({ page: String(state.page), per_page: String(state.perPage) });
    if (statusFilter.value) params.set("status", statusFilter.value);
    if (priorityFilter.value) params.set("priority", priorityFilter.value);
    if (assigneeFilter.value.trim()) params.set("assignee", assigneeFilter.value.trim());
    const [response, statsResponse] = await Promise.all([
      fetch(`/api/tickets?${params}`),
      fetch("/api/tickets/stats")
    ]);
    const payload = await response.json();
    const stats = await statsResponse.json();
    if (!response.ok) throw new Error(payload.error || "Could not load tickets");
    if (!statsResponse.ok) throw new Error(stats.error || "Could not load ticket summary");
    state.items = payload.items;
    Object.assign(state, payload.pagination);
    state.stats = stats;
    renderTickets();
  }

  function renderTickets() {
    $("open-count").textContent = state.stats.open;
    $("progress-count").textContent = state.stats.in_progress;
    $("resolved-count").textContent = state.stats.resolved;
    $("closed-count").textContent = state.stats.closed;
    const rows = state.items.map((ticket) => `
      <tr data-ticket-id="${ticket.id}">
        <td><div class="ticket-title">#${ticket.id} ${escapeHtml(ticket.title)}</div><div class="ticket-description">${escapeHtml(ticket.description)}</div></td>
        <td><span class="pill status-${ticket.status}">${escapeHtml(ticket.status.replace("_", " "))}</span></td>
        <td><span class="priority priority-${ticket.priority}"><span></span>${escapeHtml(ticket.priority)}</span></td>
        <td>${escapeHtml(ticket.assignee || "Unassigned")}</td><td class="date-cell">${escapeHtml(formatDate(ticket.updated_at))}</td>
        <td><button class="text-button" data-action="cycle-status" data-id="${ticket.id}" data-status="${ticket.status}">Update status</button></td>
      </tr>`).join("");
    $("ticket-rows").innerHTML = rows || '<tr><td colspan="6" class="empty">No tickets match these filters.</td></tr>';
    $("page-summary").textContent = state.total ? `${(state.page - 1) * state.per_page + 1}–${Math.min(state.page * state.per_page, state.total)} of ${state.total} tickets` : "0 tickets";
    $("page-number").textContent = `Page ${state.page} of ${state.pages}`;
    $("previous-page").disabled = state.page <= 1;
    $("next-page").disabled = state.pages === 0 || state.page >= state.pages;
  }

  function formatDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? value : date.toLocaleString([], { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
  }

  function loadWithReset() { state.page = 1; loadTickets().catch(showLoadError); }
  function showLoadError(error) {
    $("ticket-rows").innerHTML = `<tr><td colspan="6" class="empty error">${escapeHtml(error.message)}</td></tr>`;
  }

  statusFilter.addEventListener("change", loadWithReset);
  priorityFilter.addEventListener("change", loadWithReset);
  let assigneeTimer;
  assigneeFilter.addEventListener("input", () => { clearTimeout(assigneeTimer); assigneeTimer = setTimeout(loadWithReset, 250); });
  $("clear-filters").addEventListener("click", () => { statusFilter.value = ""; priorityFilter.value = ""; assigneeFilter.value = ""; loadWithReset(); });
  $("previous-page").addEventListener("click", () => { if (state.page > 1) { state.page -= 1; loadTickets().catch(showLoadError); } });
  $("next-page").addEventListener("click", () => { if (state.page < state.pages) { state.page += 1; loadTickets().catch(showLoadError); } });

  $("ticket-rows").addEventListener("click", async (event) => {
    const button = event.target.closest('[data-action="cycle-status"]');
    if (!button) return;
    const order = ["open", "in_progress", "resolved", "closed"];
    const current = button.dataset.status;
    const next = order[(order.indexOf(current) + 1) % order.length];
    button.disabled = true;
    try {
      const response = await fetch(`/api/tickets/${button.dataset.id}/status`, {
        method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status: next })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Could not update ticket");
      $("live-message").textContent = `Ticket #${result.id} updated`;
      await loadTickets();
    } catch (error) { showLoadError(error); }
    finally { button.disabled = false; }
  });

  const dialog = $("ticket-dialog");
  $("new-ticket-button").addEventListener("click", () => dialog.showModal());
  $("close-dialog").addEventListener("click", () => dialog.close());
  $("cancel-dialog").addEventListener("click", () => dialog.close());
  $("ticket-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const payload = { title: data.get("title"), description: data.get("description"), priority: data.get("priority"), assignee_id: data.get("assignee_id") || null };
    try {
      const response = await fetch("/api/tickets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Could not create ticket");
      dialog.close(); form.reset(); $("form-error").textContent = ""; loadWithReset();
    } catch (error) { $("form-error").textContent = error.message; }
  });

  function connectLiveUpdates() {
    const protocol = location.protocol === "https:" ? "wss:" : "ws:";
    const socket = new WebSocket(`${protocol}//${location.host}/ws/tickets`);
    socket.addEventListener("open", () => { $("live-indicator").classList.add("connected"); $("live-indicator").innerHTML = '<span class="status-dot"></span> Live updates connected'; });
    socket.addEventListener("message", (event) => {
      try {
        const message = JSON.parse(event.data);
        if (message.type !== "ticket_changed") return;
        $("live-message").textContent = `Live update: ticket #${message.ticket.id} ${message.action.replace("_", " ")}`;
        loadTickets().catch(showLoadError);
      } catch (error) { console.warn("Invalid live update", error); }
    });
    socket.addEventListener("close", () => {
      $("live-indicator").classList.remove("connected");
      $("live-indicator").innerHTML = '<span class="status-dot"></span> Live updates disconnected';
      setTimeout(connectLiveUpdates, 1500);
    });
    socket.addEventListener("error", () => socket.close());
  }

  loadTickets().catch(showLoadError);
  connectLiveUpdates();
})();
