// History Page JavaScript

// Global variables for pagination
let currentPage = 1;
let totalPages = 1;
let perPage = 30;

// Load history on page load
window.addEventListener('DOMContentLoaded', () => {
    loadHistory();
});

function loadHistory(page = 1) {
    currentPage = page;
    const url = `/api/history?page=${page}&per_page=${perPage}`;

    fetch(url)
        .then(res => {
            if (!res.ok) {
                throw new Error('Network response was not ok');
            }
            return res.json();
        })
        .then(data => {
            const tbody = document.getElementById('history-table');
            const paginationContainer = document.getElementById('pagination-container');

            if (!data.posts || data.posts.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="6" class="px-6 py-12 text-center">
                            <div class="flex flex-col items-center gap-3">
                                <i class="bi bi-inbox text-5xl text-gray-600"></i>
                                <p class="text-gray-400">No posts yet. Generate your first article!</p>
                            </div>
                        </td>
                    </tr>
                `;
                if (paginationContainer) paginationContainer.innerHTML = '';
            } else {
                tbody.innerHTML = data.posts.map(post => {
                    // Handle all article types: Product Roundup, Info Article, and Comparison
                    const type = post.type || 'Product Roundup';
                    const title = post.title || post.keyword || 'Untitled';
                    const keyword = post.keyword || post.asin_pair || 'N/A';

                    // Type badge - different display for each type
                    let badge = '';
                    if (type === 'Info Article' || type === 'info') {
                        badge = `<span class="inline-block px-3 py-1 text-xs font-semibold rounded-full bg-purple-600 text-white">${post.category || 'Info'}</span>`;
                    } else if (type === 'Comparison' || type === 'comparison') {
                        badge = `<span class="inline-block px-3 py-1 text-xs font-semibold rounded-full bg-green-600 text-white">VS</span>`;
                    } else {
                        // Product Roundup
                        badge = `<span class="inline-flex items-center justify-center w-8 h-8 bg-blue-600 text-white text-sm font-bold rounded-lg">${post.products || 0}</span>`;
                    }

                    // Display status
                    const status = post.status || 'publish';
                    const statusBadge = `<span class="inline-block px-3 py-1 text-xs font-semibold rounded-full ${getStatusColor(status)}">${capitalizeFirst(status)}</span>`;

                    // Get post URL
                    const postUrl = post.url || post.link || '#';

                    return `
                        <tr class="hover:bg-white/5 transition-colors">
                            <td class="px-6 py-4 text-white max-w-md truncate" title="${escapeHtml(title)}">${escapeHtml(title)}</td>
                            <td class="px-6 py-4"><code class="text-blue-400 bg-blue-500/10 px-2 py-1 rounded text-xs">${escapeHtml(keyword)}</code></td>
                            <td class="px-6 py-4 text-center">${badge}</td>
                            <td class="px-6 py-4 text-center">${statusBadge}</td>
                            <td class="px-6 py-4 text-gray-300 text-sm">${post.date || 'N/A'}</td>
                            <td class="px-6 py-4 text-center">
                                <a href="${postUrl}" target="_blank" class="inline-flex items-center gap-1 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg transition-colors">
                                    <i class="bi bi-box-arrow-up-right"></i>
                                    View
                                </a>
                            </td>
                        </tr>
                    `;
                }).join('');

                // Update pagination info
                totalPages = data.pagination.total_pages;
                renderPagination(data.pagination);
            }
        })
        .catch(err => {
            console.error('Error loading history:', err);
            const tbody = document.getElementById('history-table');
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" class="px-6 py-12 text-center">
                        <div class="flex flex-col items-center gap-3">
                            <i class="bi bi-exclamation-triangle text-5xl text-red-600"></i>
                            <p class="text-red-400">Failed to load history</p>
                            <button onclick="loadHistory()" class="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg">
                                Retry
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        });
}

function renderPagination(pagination) {
    const container = document.getElementById('pagination-container');
    if (!container) return;

    const { page, total_pages, total, has_prev, has_next } = pagination;

    if (total_pages <= 1) {
        container.innerHTML = '';
        return;
    }

    let paginationHtml = `
        <div class="flex items-center justify-between px-6 py-4 bg-white/5 border-t border-white/10">
            <div class="text-sm text-gray-400">
                Showing ${((page - 1) * perPage) + 1} to ${Math.min(page * perPage, total)} of ${total} posts
            </div>
            <div class="flex items-center gap-2">
    `;

    // Previous button
    if (has_prev) {
        paginationHtml += `
            <button onclick="loadHistory(${page - 1})"
                    class="px-3 py-2 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-colors flex items-center gap-1">
                <i class="bi bi-chevron-left"></i>
                Previous
            </button>
        `;
    } else {
        paginationHtml += `
            <button disabled class="px-3 py-2 bg-white/5 text-gray-500 rounded-lg cursor-not-allowed flex items-center gap-1">
                <i class="bi bi-chevron-left"></i>
                Previous
            </button>
        `;
    }

    // Page numbers
    const startPage = Math.max(1, page - 2);
    const endPage = Math.min(total_pages, page + 2);

    // First page
    if (startPage > 1) {
        paginationHtml += `<button onclick="loadHistory(1)" class="px-3 py-2 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-colors">1</button>`;
        if (startPage > 2) {
            paginationHtml += `<span class="px-2 text-gray-500">...</span>`;
        }
    }

    // Page range
    for (let i = startPage; i <= endPage; i++) {
        if (i === page) {
            paginationHtml += `<button class="px-3 py-2 bg-blue-600 text-white rounded-lg font-semibold">${i}</button>`;
        } else {
            paginationHtml += `<button onclick="loadHistory(${i})" class="px-3 py-2 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-colors">${i}</button>`;
        }
    }

    // Last page
    if (endPage < total_pages) {
        if (endPage < total_pages - 1) {
            paginationHtml += `<span class="px-2 text-gray-500">...</span>`;
        }
        paginationHtml += `<button onclick="loadHistory(${total_pages})" class="px-3 py-2 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-colors">${total_pages}</button>`;
    }

    // Next button
    if (has_next) {
        paginationHtml += `
            <button onclick="loadHistory(${page + 1})"
                    class="px-3 py-2 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-colors flex items-center gap-1">
                Next
                <i class="bi bi-chevron-right"></i>
            </button>
        `;
    } else {
        paginationHtml += `
            <button disabled class="px-3 py-2 bg-white/5 text-gray-500 rounded-lg cursor-not-allowed flex items-center gap-1">
                Next
                <i class="bi bi-chevron-right"></i>
            </button>
        `;
    }

    paginationHtml += `
            </div>
        </div>
    `;

    container.innerHTML = paginationHtml;
}

function clearHistory() {
    if (!confirm('Are you sure you want to clear all history? This action cannot be undone.')) {
        return;
    }

    fetch('/api/history', {
        method: 'DELETE'
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showAlert('History cleared successfully!', 'success');
            loadHistory(1); // Reload to first page after clearing
        } else {
            showAlert('Failed to clear history', 'danger');
        }
    })
    .catch(err => {
        showAlert('Failed to clear history', 'danger');
    });
}

function getStatusColor(status) {
    const colors = {
        'draft': 'bg-gray-600 text-white',
        'publish': 'bg-green-600 text-white',
        'schedule': 'bg-yellow-600 text-white',
        'future': 'bg-yellow-600 text-white'
    };
    return colors[status] || 'bg-gray-600 text-white';
}

function capitalizeFirst(str) {
    if (!str) return '';
    return str.charAt(0).toUpperCase() + str.slice(1);
}

// Utility functions
function showAlert(message, type) {
    const bgColor = type === 'success' ? 'bg-green-600' : type === 'danger' ? 'bg-red-600' : 'bg-blue-600';
    const alertDiv = document.createElement('div');
    alertDiv.className = `fixed top-20 right-4 ${bgColor} text-white px-6 py-4 rounded-xl shadow-2xl z-50 flex items-center gap-3 animate-slide-in`;
    alertDiv.innerHTML = `
        <i class="bi ${type === 'success' ? 'bi-check-circle-fill' : 'bi-exclamation-triangle-fill'} text-xl"></i>
        <span class="font-medium">${message}</span>
        <button onclick="this.parentElement.remove()" class="ml-4 text-white hover:text-gray-200">
            <i class="bi bi-x-lg"></i>
        </button>
    `;
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
