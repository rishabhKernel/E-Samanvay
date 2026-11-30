/**
 * e-Samanvay Main JavaScript
 * Common UI interactions, notifications, dashboard, integration testing.
 */

'use strict';

// ============================================================
// SIDEBAR TOGGLE (Mobile)
// ============================================================
function initSidebar() {
  const toggleBtn = document.getElementById('sidebar-toggle');
  const sidebar = document.querySelector('.sidebar-es');
  const backdrop = document.getElementById('sidebar-backdrop');

  if (!toggleBtn || !sidebar) return;

  function openSidebar() {
    sidebar.classList.add('open');
    if (backdrop) backdrop.classList.add('show');
    document.body.style.overflow = 'hidden';
  }

  function closeSidebar() {
    sidebar.classList.remove('open');
    if (backdrop) backdrop.classList.remove('show');
    document.body.style.overflow = '';
  }

  toggleBtn.addEventListener('click', function () {
    if (sidebar.classList.contains('open')) {
      closeSidebar();
    } else {
      openSidebar();
    }
  });

  if (backdrop) {
    backdrop.addEventListener('click', closeSidebar);
  }

  // Close sidebar on larger screens
  window.addEventListener('resize', function () {
    if (window.innerWidth >= 992) {
      closeSidebar();
    }
  });
}

// ============================================================
// NOTIFICATIONS
// ============================================================
function initNotifications() {
  // Mark individual notification as read
  document.querySelectorAll('[data-mark-read]').forEach(function (el) {
    el.addEventListener('click', function () {
      const id = this.dataset.markRead;
      const csrfToken = getCsrfToken();
      
      fetch('/notifications/mark-read/' + id + '/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrfToken,
          'Content-Type': 'application/json',
        },
      })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        if (data.status === 'ok') {
          const item = document.getElementById('notif-' + id);
          if (item) {
            item.classList.remove('unread');
            item.querySelector('.unread-dot')?.remove();
          }
          updateNotifBadge();
        }
      })
      .catch(function (err) { console.error('Notification error:', err); });
    });
  });
}

function updateNotifBadge() {
  const badge = document.querySelector('.notif-count');
  if (!badge) return;
  
  const current = parseInt(badge.textContent) || 0;
  if (current <= 1) {
    badge.style.display = 'none';
  } else {
    badge.textContent = current - 1;
  }
}

// ============================================================
// INTEGRATION TESTING
// ============================================================
function initIntegrationTests() {
  document.querySelectorAll('[data-test-integration]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const deptId = this.dataset.testIntegration;
      const resultEl = document.getElementById('result-' + deptId);
      const csrfToken = getCsrfToken();
      
      // Show loading state
      btn.disabled = true;
      btn.innerHTML = '<span class="spinner-es" style="display:inline-block;width:16px;height:16px;border-width:2px;vertical-align:middle;margin-right:6px;"></span> Testing...';
      
      if (resultEl) {
        resultEl.innerHTML = '<div class="text-muted-es" style="font-size:0.8rem;padding:0.5rem 0;">Testing connection...</div>';
        resultEl.style.display = 'block';
      }
      
      fetch('/integration-dashboard/test/' + deptId + '/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrfToken,
          'Content-Type': 'application/json',
        },
      })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-plug me-1"></i> Test Integration';
        
        if (resultEl) {
          if (data.success) {
            resultEl.innerHTML = `
              <div class="alert-es alert-es-success" style="font-size:0.8rem;">
                <i class="bi bi-check-circle-fill me-1"></i>
                <strong>Connected</strong> — ${escapeHtml(data.response)}
              </div>`;
          } else {
            resultEl.innerHTML = `
              <div class="alert-es alert-es-danger" style="font-size:0.8rem;">
                <i class="bi bi-x-circle-fill me-1"></i>
                <strong>Failed</strong> — ${escapeHtml(data.response)}
              </div>`;
          }
        }
        
        // Update the department status indicator
        const indicator = document.querySelector('[data-dept-status="' + deptId + '"]');
        if (indicator) {
          indicator.className = 'dept-status-indicator ' + (data.success ? 'connected' : 'warning');
          const statusText = document.querySelector('[data-dept-status-text="' + deptId + '"]');
          if (statusText) {
            statusText.textContent = data.success ? 'Connected' : 'Warning';
          }
        }
        
        // Refresh stats after short delay
        setTimeout(refreshIntegrationStats, 1000);
      })
      .catch(function (err) {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-plug me-1"></i> Test Integration';
        if (resultEl) {
          resultEl.innerHTML = `
            <div class="alert-es alert-es-danger" style="font-size:0.8rem;">
              <i class="bi bi-exclamation-triangle-fill me-1"></i>
              Request failed: ${escapeHtml(err.message || 'Unknown error')}
            </div>`;
        }
      });
    });
  });
}

function refreshIntegrationStats() {
  // Reload the page stats area - simple page reload for academic purposes
  // In production, this would be a targeted AJAX update
  const statsEl = document.getElementById('integration-stats');
  if (!statsEl) return;
  // Could fetch partial content; for now just update visual indicators
}

// ============================================================
// AUTO-DISMISS ALERTS
// ============================================================
function initAlerts() {
  setTimeout(function () {
    document.querySelectorAll('.django-message').forEach(function (el) {
      el.style.transition = 'opacity 0.5s ease';
      el.style.opacity = '0';
      setTimeout(function () { el.remove(); }, 600);
    });
  }, 5000);
}

// ============================================================
// CONFIRM DIALOGS
// ============================================================
function initConfirmDialogs() {
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      const message = this.dataset.confirm || 'Are you sure?';
      if (!confirm(message)) {
        e.preventDefault();
      }
    });
  });
}

// ============================================================
// SEARCH / FILTER
// ============================================================
function initSearch() {
  const searchInput = document.getElementById('service-search');
  if (!searchInput) return;
  
  searchInput.addEventListener('input', function () {
    const query = this.value.toLowerCase().trim();
    document.querySelectorAll('.service-card-wrap').forEach(function (card) {
      const text = card.textContent.toLowerCase();
      card.style.display = query === '' || text.includes(query) ? '' : 'none';
    });
    
    // Show empty state
    const emptyState = document.getElementById('no-services');
    if (emptyState) {
      const visible = document.querySelectorAll('.service-card-wrap:not([style*="none"])');
      emptyState.style.display = visible.length === 0 ? 'block' : 'none';
    }
  });
}

// ============================================================
// CHART.JS HELPERS
// ============================================================
function initDashboardChart(ctx, data) {
  if (!ctx || typeof Chart === 'undefined') return;
  
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Submitted', 'Verification Pending', 'Under Review', 'Approved', 'Rejected'],
      datasets: [{
        data: [
          data.submitted || 0,
          data.verification_pending || 0,
          data.under_review || 0,
          data.approved || 0,
          data.rejected || 0
        ],
        backgroundColor: ['#3B82F6', '#F59E0B', '#8B5CF6', '#27845A', '#C55353'],
        borderWidth: 0,
        hoverOffset: 4,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            padding: 12,
            font: { size: 12, family: "'Inter', sans-serif" },
            color: document.documentElement.getAttribute('data-theme') === 'dark' ? '#E2E8F0' : '#334155',
          }
        },
        tooltip: {
          callbacks: {
            label: function (ctx) {
              return ' ' + ctx.label + ': ' + ctx.raw;
            }
          }
        }
      }
    }
  });
}

function initIntegrationChart(ctx, successCount, failCount) {
  if (!ctx || typeof Chart === 'undefined') return;
  
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Successful', 'Failed'],
      datasets: [{
        label: 'API Requests',
        data: [successCount, failCount],
        backgroundColor: ['rgba(39, 132, 90, 0.8)', 'rgba(197, 83, 83, 0.8)'],
        borderRadius: 6,
        borderWidth: 0,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            stepSize: 1,
            color: document.documentElement.getAttribute('data-theme') === 'dark' ? '#B8C6D6' : '#64748B',
          },
          grid: {
            color: document.documentElement.getAttribute('data-theme') === 'dark' ? '#3B4D61' : '#DCE3EA',
          }
        },
        x: {
          ticks: {
            color: document.documentElement.getAttribute('data-theme') === 'dark' ? '#B8C6D6' : '#64748B',
          },
          grid: { display: false }
        }
      }
    }
  });
}

// ============================================================
// UTILITIES
// ============================================================
function getCsrfToken() {
  const cookie = document.cookie.match(/csrftoken=([^;]+)/);
  if (cookie) return cookie[1];
  
  const input = document.querySelector('[name=csrfmiddlewaretoken]');
  if (input) return input.value;
  
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (meta) return meta.getAttribute('content');
  
  return '';
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.appendChild(document.createTextNode(String(str)));
  return div.innerHTML;
}

// ============================================================
// INIT
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  initSidebar();
  initNotifications();
  initIntegrationTests();
  initAlerts();
  initConfirmDialogs();
  initSearch();
});
