
"use strict";

// ============================================
// BENCHLOG FRONTEND
// ============================================

const API_BASE = "/api";

const $ = (id) => document.getElementById(id);

const elements = {
    connectionIndicator: $("connection-indicator"),
    connectionStatus: $("connection-status"),

    totalAssets: $("total-assets"),
    totalReports: $("total-reports"),
    openReports: $("open-reports"),
    inProgressReports: $("in-progress-reports"),
    resolvedReports: $("resolved-reports"),
    activeReports: $("active-reports"),
    highPriorityActive: $("high-priority-active"),

    assetsTable: $("assets-table-body"),
    reportsTable: $("reports-table-body"),

    refreshButton: $("refresh-button"),
    addAssetButton: $("add-asset-button"),
    addReportButton: $("add-report-button"),

    assetDialog: $("asset-dialog"),
    reportDialog: $("report-dialog"),
    reportDetailsDialog: $("report-details-dialog"),

    assetForm: $("asset-form"),
    reportForm: $("report-form"),
    reportStatusForm: $("report-status-form"),

    reportAsset: $("report-asset"),

    reportDetailsTitle: $("details-report-title"),
    reportDetailsContent: $("report-details-content"),
    reportHistoryContent: $("report-history-content"),

    toast: $("toast")
};

let activeReportId = null;
let toastTimer = null;


// ============================================
// DOM VALIDATION
// ============================================

function validatePage() {
    const requiredIds = [
        "connection-indicator",
        "connection-status",
        "total-assets",
        "total-reports",
        "open-reports",
        "in-progress-reports",
        "resolved-reports",
        "active-reports",
        "high-priority-active",
        "assets-table-body",
        "reports-table-body",
        "refresh-button",
        "add-asset-button",
        "add-report-button",
        "asset-dialog",
        "report-dialog",
        "report-details-dialog",
        "asset-form",
        "report-form",
        "report-status-form",
        "report-asset",
        "details-report-title",
        "report-details-content",
        "report-history-content",
        "update-status-button",
        "toast"
    ];

    const missing = requiredIds.filter(id => !$(id));

    if (missing.length) {
        console.error(
            "BenchLog HTML is missing required elements:",
            missing
        );

        return false;
    }

    console.info("BenchLog HTML validation passed.");

    return true;
}


// ============================================
// SAFE EVENT REGISTRATION
// ============================================

function bindEvent(element, eventName, handler) {
    if (!element) {
        console.error(
            `BenchLog: cannot attach ${eventName} listener because an element is missing.`
        );

        return;
    }

    element.addEventListener(eventName, handler);
}


// ============================================
// HTML ESCAPING
// ============================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => {
        const replacements = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return replacements[character];
    });
}


// ============================================
// DATE FORMATTING
// ============================================

function formatDate(value) {
    if (!value) {
        return "Not recorded";
    }

    const text = String(value);

    const hasTimezone =
        /(?:Z|[+-]\d{2}:?\d{2})$/i.test(text);

    const date = new Date(
        hasTimezone ? text : `${text}Z`
    );

    if (Number.isNaN(date.getTime())) {
        return "Invalid date";
    }

    return new Intl.DateTimeFormat("en-IN", {
        timeZone: "Asia/Kolkata",
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: true
    }).format(date);
}


// ============================================
// NOTIFICATION
// ============================================

function showToast(message) {
    elements.toast.textContent = message;
    elements.toast.classList.add("show");

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        elements.toast.classList.remove("show");
    }, 3500);
}


// ============================================
// API CLIENT
// ============================================

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(
        `${API_BASE}${endpoint}`,
        {
            ...options,

            headers: {
                Accept: "application/json",

                ...(options.body
                    ? { "Content-Type": "application/json" }
                    : {}),

                ...options.headers
            }
        }
    );

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        const message =
            typeof data?.detail === "string"
                ? data.detail
                : `Request failed (${response.status}).`;

        throw new Error(message);
    }

    return data;
}


// ============================================
// CONNECTION STATUS
// ============================================

function setConnectionStatus(online) {
    elements.connectionIndicator.classList.toggle(
        "online",
        online
    );

    elements.connectionIndicator.classList.toggle(
        "offline",
        !online
    );

    elements.connectionStatus.textContent = online
        ? "Connected"
        : "Disconnected";
}


async function checkConnection() {
    try {
        const response = await fetch("/health", {
            cache: "no-store"
        });

        setConnectionStatus(response.ok);

        return response.ok;

    } catch (error) {
        console.error("Backend health check failed:", error);

        setConnectionStatus(false);

        return false;
    }
}


// ============================================
// DASHBOARD STATISTICS
// ============================================

async function loadDashboard() {
    const data = await apiRequest("/dashboard/summary");

    elements.totalAssets.textContent = data.total_assets;
    elements.totalReports.textContent = data.total_reports;
    elements.openReports.textContent = data.open_reports;

    elements.inProgressReports.textContent =
        data.in_progress_reports;

    elements.resolvedReports.textContent =
        data.resolved_reports;

    elements.activeReports.textContent =
        data.active_reports;

    elements.highPriorityActive.textContent =
        data.high_priority_active;
}


// ============================================
// ASSETS
// ============================================

function renderAssets(assets) {
    if (!assets.length) {
        elements.assetsTable.innerHTML = `
            <tr>
                <td colspan="5" class="empty-cell">
                    No equipment records found.
                </td>
            </tr>
        `;

        return;
    }

    elements.assetsTable.innerHTML = assets.map(asset => `
        <tr>
            <td>
                <span class="asset-code">
                    ${escapeHTML(asset.asset_code)}
                </span>
            </td>

            <td>
                <strong class="table-primary-text">
                    ${escapeHTML(asset.name)}
                </strong>

                <span class="table-secondary-text">
                    Asset #${escapeHTML(asset.id)}
                </span>
            </td>

            <td>${escapeHTML(asset.category)}</td>
            <td>${escapeHTML(asset.lab_name)}</td>
            <td>${escapeHTML(asset.location)}</td>
        </tr>
    `).join("");
}


function populateAssetOptions(assets) {
    const previousValue = elements.reportAsset.value;

    elements.reportAsset.innerHTML =
        '<option value="">Select equipment</option>';

    assets.forEach(asset => {
        const option = document.createElement("option");

        option.value = String(asset.id);

        option.textContent =
            `${asset.asset_code} — ${asset.name}`;

        elements.reportAsset.appendChild(option);
    });

    if (
        assets.some(
            asset => String(asset.id) === previousValue
        )
    ) {
        elements.reportAsset.value = previousValue;
    }
}


async function loadAssets() {
    const assets = await apiRequest("/assets/");

    renderAssets(assets);
    populateAssetOptions(assets);
}


// ============================================
// WORK ORDERS
// ============================================

function renderReports(reports) {
    if (!reports.length) {
        elements.reportsTable.innerHTML = `
            <tr>
                <td colspan="6" class="empty-cell">
                    No work orders recorded.
                </td>
            </tr>
        `;

        return;
    }

    elements.reportsTable.innerHTML = reports.map(report => {
        const statusClass = report.status
            .toLowerCase()
            .replace(/\s+/g, "-");

        const priorityClass = report.priority.toLowerCase();

        return `
            <tr>
                <td>
                    <strong class="table-primary-text">
                        #${escapeHTML(report.id)}
                    </strong>

                    <span class="table-secondary-text">
                        ${escapeHTML(report.reported_by)}
                    </span>
                </td>

                <td>Asset #${escapeHTML(report.asset_id)}</td>

                <td>
                    <strong class="table-primary-text">
                        ${escapeHTML(report.title)}
                    </strong>
                </td>

                <td>
                    <span class="priority-badge ${escapeHTML(priorityClass)}">
                        ${escapeHTML(report.priority)}
                    </span>
                </td>

                <td>
                    <span class="status-badge ${escapeHTML(statusClass)}">
                        ${escapeHTML(report.status)}
                    </span>
                </td>

                <td>
                    <button
                        type="button"
                        class="secondary-button view-report-button"
                        data-report-id="${escapeHTML(report.id)}"
                    >
                        View record
                    </button>
                </td>
            </tr>
        `;
    }).join("");
}


async function loadReports() {
    const reports = await apiRequest("/reports/");

    renderReports(reports);
}


// ============================================
// REPORT DETAILS
// ============================================

function renderReportDetails(report) {
    elements.reportDetailsTitle.textContent =
        `Work order #${report.id}`;

    const statusClass = report.status
        .toLowerCase()
        .replace(/\s+/g, "-");

    const priorityClass = report.priority.toLowerCase();

    elements.reportDetailsContent.innerHTML = `
        <div class="report-detail-grid">

            <div class="report-detail-item">
                <span>Asset reference</span>
                <strong>#${escapeHTML(report.asset_id)}</strong>
            </div>

            <div class="report-detail-item">
                <span>Reported by</span>
                <strong>${escapeHTML(report.reported_by)}</strong>
            </div>

            <div class="report-detail-item">
                <span>Priority</span>
                <strong>
                    <span class="priority-badge ${priorityClass}">
                        ${escapeHTML(report.priority)}
                    </span>
                </strong>
            </div>

            <div class="report-detail-item">
                <span>Current status</span>
                <strong>
                    <span class="status-badge ${statusClass}">
                        ${escapeHTML(report.status)}
                    </span>
                </strong>
            </div>

        </div>

        <div class="report-description-block">
            <span>Issue description</span>
            <h3>${escapeHTML(report.title)}</h3>
            <p>${escapeHTML(report.description)}</p>
        </div>

        <div class="report-date-grid">
            <div>
                <span>Reported</span>
                <p>${escapeHTML(formatDate(report.created_at))}</p>
            </div>

            <div>
                <span>Last updated</span>
                <p>${escapeHTML(formatDate(report.updated_at))}</p>
            </div>

            <div>
                <span>Resolved</span>
                <p>${escapeHTML(formatDate(report.resolved_at))}</p>
            </div>
        </div>
    `;

    $("report-status").value = report.status;
}


function renderRepairHistory(history) {
    if (!history.length) {
        elements.reportHistoryContent.innerHTML = `
            <p class="empty-cell">No repair activity recorded.</p>
        `;

        return;
    }

    elements.reportHistoryContent.innerHTML =
        history.map(item => {
            const transition = item.old_status
                ? `${item.old_status} → ${item.new_status}`
                : item.new_status;

            return `
                <article class="history-item">
                    <span class="history-marker"></span>

                    <div class="history-content">
                        <strong>${escapeHTML(transition)}</strong>

                        <p>
                            ${escapeHTML(
                                item.note || "No activity note provided."
                            )}
                        </p>

                        <time>
                            ${escapeHTML(formatDate(item.created_at))}
                        </time>
                    </div>
                </article>
            `;
        }).join("");
}


async function loadReportDetails(reportId) {
    elements.reportDetailsContent.innerHTML =
        '<p class="loading-cell">Loading work order...</p>';

    elements.reportHistoryContent.innerHTML =
        '<p class="loading-cell">Loading repair history...</p>';

    const [report, history] = await Promise.all([
        apiRequest(`/reports/${reportId}`),
        apiRequest(`/reports/${reportId}/history`)
    ]);

    if (Number(activeReportId) !== Number(reportId)) {
        return;
    }

    renderReportDetails(report);
    renderRepairHistory(history);
}


async function openReportDetails(reportId) {
    activeReportId = Number(reportId);

    if (!elements.reportDetailsDialog.open) {
        elements.reportDetailsDialog.showModal();
    }

    try {
        await loadReportDetails(activeReportId);

    } catch (error) {
        console.error("Work order loading failed:", error);

        elements.reportDetailsContent.innerHTML = `
            <p class="error-cell">${escapeHTML(error.message)}</p>
        `;

        elements.reportHistoryContent.innerHTML = `
            <p class="error-cell">Unable to retrieve repair history.</p>
        `;
    }
}


// ============================================
// STATUS UPDATES
// ============================================

async function handleStatusUpdate(event) {
    event.preventDefault();

    if (!activeReportId) {
        showToast("Select a work order first.");
        return;
    }

    const submitButton = $("update-status-button");
    const formData = new FormData(elements.reportStatusForm);

    const note = String(formData.get("note") || "").trim();

    if (!note) {
        showToast("Please enter a maintenance activity note.");
        $("status-note").focus();
        return;
    }

    const payload = {
        status: formData.get("status"),
        note
    };

    submitButton.disabled = true;

    try {
        await apiRequest(
            `/reports/${activeReportId}/status`,
            {
                method: "PATCH",
                body: JSON.stringify(payload)
            }
        );

        showToast("Work order status updated.");

        elements.reportStatusForm.reset();

        await refreshData();

        await loadReportDetails(activeReportId);

    } catch (error) {
        showToast(error.message);

    } finally {
        submitButton.disabled = false;
    }
}


// ============================================
// REGISTER EQUIPMENT
// ============================================

async function handleAssetSubmit(event) {
    event.preventDefault();

    const form = elements.assetForm;
    const submitButton = form.querySelector('[type="submit"]');
    const data = new FormData(form);

    const payload = {
        asset_code: String(data.get("asset_code")).trim(),
        name: String(data.get("name")).trim(),
        category: data.get("category"),
        lab_name: String(data.get("lab_name")).trim(),
        location: String(data.get("location")).trim()
    };

    submitButton.disabled = true;

    try {
        await apiRequest("/assets/", {
            method: "POST",
            body: JSON.stringify(payload)
        });

        form.reset();
        elements.assetDialog.close();

        showToast("Equipment registered successfully.");

        await refreshData();

    } catch (error) {
        showToast(error.message);

    } finally {
        submitButton.disabled = false;
    }
}


// ============================================
// CREATE WORK ORDER
// ============================================

async function handleReportSubmit(event) {
    event.preventDefault();

    const form = elements.reportForm;
    const submitButton = form.querySelector('[type="submit"]');
    const data = new FormData(form);

    const payload = {
        asset_id: Number(data.get("asset_id")),
        title: String(data.get("title")).trim(),
        description: String(data.get("description")).trim(),
        priority: data.get("priority"),
        reported_by: String(data.get("reported_by")).trim()
    };

    submitButton.disabled = true;

    try {
        await apiRequest("/reports/", {
            method: "POST",
            body: JSON.stringify(payload)
        });

        form.reset();
        elements.reportDialog.close();

        showToast("Work order created successfully.");

        await refreshData();

    } catch (error) {
        showToast(error.message);

    } finally {
        submitButton.disabled = false;
    }
}


// ============================================
// REFRESH DATA
// ============================================

async function refreshData() {
    elements.refreshButton.disabled = true;

    const results = await Promise.allSettled([
        loadDashboard(),
        loadAssets(),
        loadReports()
    ]);

    const failures = results.filter(
        result => result.status === "rejected"
    );

    await checkConnection();

    if (failures.length) {
        console.error("BenchLog loading failures:", failures);

        showToast(
            "Some records could not be loaded. See the browser console."
        );
    }

    elements.refreshButton.disabled = false;
}


// ============================================
// INITIALIZE EVENT LISTENERS
// ============================================

function initializeEvents() {
    bindEvent(elements.refreshButton, "click", refreshData);

    bindEvent(elements.addAssetButton, "click", () => {
        elements.assetDialog.showModal();
    });

    bindEvent(elements.addReportButton, "click", () => {
        elements.reportDialog.showModal();
    });

    bindEvent(elements.assetForm, "submit", handleAssetSubmit);

    bindEvent(elements.reportForm, "submit", handleReportSubmit);

    bindEvent(
        elements.reportStatusForm,
        "submit",
        handleStatusUpdate
    );

    bindEvent(elements.reportsTable, "click", event => {
        const button = event.target.closest("[data-report-id]");

        if (!button) {
            return;
        }

        openReportDetails(button.dataset.reportId);
    });

    document.querySelectorAll("[data-close-dialog]").forEach(button => {
        bindEvent(button, "click", () => {
            const dialog = button.closest("dialog");

            if (dialog) {
                dialog.close();
            }
        });
    });

    document.querySelectorAll(".nav-link").forEach(link => {
        bindEvent(link, "click", () => {
            document.querySelectorAll(".nav-link").forEach(item => {
                item.classList.remove("active");
            });

            link.classList.add("active");
        });
    });
}


// ============================================
// START APPLICATION
// ============================================

async function initializeBenchLog() {
    console.info("Starting BenchLog...");

    if (!validatePage()) {
        showToast("Page structure is incomplete. Check the console.");
        return;
    }

    initializeEvents();

    await refreshData();

    console.info("BenchLog initialization completed.");
}


document.addEventListener(
    "DOMContentLoaded",
    initializeBenchLog,
    { once: true }
);
