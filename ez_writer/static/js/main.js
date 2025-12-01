// Socket.IO connection
const socket = io();

// Socket connection event handlers
socket.on('connect', () => {
    console.log('✅ Socket.IO connected');
});

socket.on('disconnect', () => {
    console.log('❌ Socket.IO disconnected');
});

socket.on('connect_error', (error) => {
    console.error('Socket.IO connection error:', error);
});

// Load configuration on page load
window.addEventListener('DOMContentLoaded', () => {
    setupScheduleToggle();
    setupKeywordMethodToggle();
    setupFileUpload();
    setDefaultDate();
    setupProductCountCheckboxes();
});

function setupScheduleToggle() {
    const statusSelect = document.getElementById('post-status');
    const scheduleOptions = document.querySelector('.schedule-options');
    
    statusSelect.addEventListener('change', () => {
        if (statusSelect.value === 'schedule') {
            scheduleOptions.classList.remove('hidden');
        } else {
            scheduleOptions.classList.add('hidden');
        }
    });
}

function setupKeywordMethodToggle() {
    const manualRadio = document.getElementById('manualKeywords');
    const fileRadio = document.getElementById('fileKeywords');
    const manualLabel = document.querySelector('label[for="manualKeywords"]');
    const fileLabel = document.querySelector('label[for="fileKeywords"]');
    const manualSection = document.getElementById('manual-keywords-section');
    const fileSection = document.getElementById('file-keywords-section');
    
    function updateToggleStyles() {
        if (manualRadio.checked) {
            // Manual selected - active style
            manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-blue-600 text-white font-medium';
            fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
            manualSection.style.display = 'block';
            fileSection.style.display = 'none';
        } else {
            // File selected - active style
            manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
            fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-blue-600 text-white font-medium';
            manualSection.style.display = 'none';
            fileSection.style.display = 'block';
        }
    }
    
    manualRadio.addEventListener('change', updateToggleStyles);
    fileRadio.addEventListener('change', updateToggleStyles);
    
    // Initialize on load
    updateToggleStyles();
}

function setupProductCountCheckboxes() {
    const checkboxes = document.querySelectorAll('.product-count-checkbox');
    
    checkboxes.forEach(checkbox => {
        const label = checkbox.closest('label');
        const div = label.querySelector('div');
        
        // Initialize state based on checked attribute
        if (checkbox.checked) {
            div.className = 'flex items-center justify-center h-12 rounded-lg bg-blue-600 border border-blue-500 text-white font-medium checkbox-label';
        } else {
            div.className = 'flex items-center justify-center h-12 rounded-lg bg-white/5 border border-white/10 hover:bg-white/10 transition-all duration-200 text-white font-medium checkbox-label';
        }
        
        // Add click handler to the label
        label.addEventListener('click', (e) => {
            e.preventDefault();
            checkbox.checked = !checkbox.checked;
            
            // Update visual state
            if (checkbox.checked) {
                div.className = 'flex items-center justify-center h-12 rounded-lg bg-blue-600 border border-blue-500 text-white font-medium checkbox-label';
            } else {
                div.className = 'flex items-center justify-center h-12 rounded-lg bg-white/5 border border-white/10 hover:bg-white/10 transition-all duration-200 text-white font-medium checkbox-label';
            }
        });
    });
}

// Store parsed keywords from file
let fileKeywords = [];
let fileKeywordsData = []; // Store structured data with keywords and categories

function setupFileUpload() {
    const fileInput = document.getElementById('keywords-file');
    
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (!file) return;
        
        const fileExtension = file.name.split('.').pop().toLowerCase();
        
        if (fileExtension === 'csv') {
            parseCSVFile(file);
        } else if (fileExtension === 'xlsx' || fileExtension === 'xls') {
            parseExcelFile(file);
        } else {
            showAlert('Please upload a valid CSV or Excel file', 'danger');
        }
    });
}

function parseCSVFile(file) {
    const reader = new FileReader();
    
    reader.onload = (e) => {
        const text = e.target.result;
        const lines = text.split('\n').filter(line => line.trim());
        
        fileKeywords = [];
        fileKeywordsData = [];
        
        lines.forEach((line, index) => {
            // Skip header row if it looks like a header
            if (index === 0 && (line.toLowerCase().includes('keyword') || line.toLowerCase().includes('category'))) {
                return;
            }
            
            const parts = line.split(',').map(p => p.trim());
            if (parts[0]) {
                const keyword = parts[0];
                const category = parts[1] || 'Uncategorized';
                // Always format as "Keyword, Category" for consistency with manual entry
                fileKeywords.push(`${keyword}, ${category}`);
                fileKeywordsData.push({ keyword, category });
            }
        });
        
        updateFilePreview(file.name, fileKeywordsData);
    };
    
    reader.readAsText(file);
}

function parseExcelFile(file) {
    const reader = new FileReader();
    
    reader.onload = (e) => {
        try {
            // Load xlsx library if not already loaded
            if (typeof XLSX === 'undefined') {
                loadXLSXLibrary(() => parseExcelData(e.target.result, file.name));
            } else {
                parseExcelData(e.target.result, file.name);
            }
        } catch (error) {
            showAlert('Error parsing Excel file: ' + error.message, 'danger');
        }
    };
    
    reader.readAsArrayBuffer(file);
}

function loadXLSXLibrary(callback) {
    const script = document.createElement('script');
    script.src = 'https://cdn.sheetjs.com/xlsx-0.20.1/package/dist/xlsx.full.min.js';
    script.onload = callback;
    document.head.appendChild(script);
}

function parseExcelData(data, fileName) {
    const workbook = XLSX.read(data, { type: 'array' });
    const firstSheet = workbook.Sheets[workbook.SheetNames[0]];
    const rows = XLSX.utils.sheet_to_json(firstSheet, { header: 1 });
    
    fileKeywords = [];
    fileKeywordsData = [];
    
    rows.forEach((row, index) => {
        // Skip header row if it looks like a header
        if (index === 0 && row[0] && (String(row[0]).toLowerCase().includes('keyword') || String(row[0]).toLowerCase().includes('category'))) {
            return;
        }
        
        if (row[0]) {
            const keyword = String(row[0]).trim();
            const category = row[1] ? String(row[1]).trim() : 'Uncategorized';
            // Always format as "Keyword, Category" for consistency with manual entry
            fileKeywords.push(`${keyword}, ${category}`);
            fileKeywordsData.push({ keyword, category });
        }
    });
    
    updateFilePreview(fileName, fileKeywordsData);
}

function updateFilePreview(fileName, keywordsData) {
    document.getElementById('file-name').textContent = fileName;
    document.getElementById('file-count').textContent = keywordsData.length;
    
    // Build simple comma-separated format for textarea (one per line)
    const keywordsText = keywordsData.map(item => `${item.keyword}, ${item.category}`).join('\n');
    
    // Display in editable textarea
    const textarea = document.getElementById('file-keywords-text');
    textarea.value = keywordsText;
    
    // Add event listener to update count when edited
    textarea.addEventListener('input', function() {
        const lines = this.value.split('\n').filter(line => line.trim()).length;
        document.getElementById('file-count').textContent = lines;
    });
    
    document.getElementById('file-preview').style.display = 'block';
    
    if (keywordsData.length > 0) {
        showAlert(`Successfully loaded ${keywordsData.length} keywords from file`, 'success');
    } else {
        showAlert('No keywords found in file', 'warning');
    }
}

function setDefaultDate() {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('schedule-date').value = today;
}

function startGeneration() {
    // Check activation first
    fetch('/api/check_activation')
        .then(res => res.json())
        .then(activationData => {
            if (!activationData.activated) {
                showActivationWarning();
                return;
            }
            
            // Proceed with generation if activated
            proceedWithGeneration();
        })
        .catch(err => {
            showAlert('Unable to verify activation. Please try again.', 'danger');
        });
}

function proceedWithGeneration() {
    // Determine which keyword method is selected
    const keywordMethod = document.querySelector('input[name="keywordMethod"]:checked').value;
    let keywords = [];
    
    if (keywordMethod === 'manual') {
        keywords = document.getElementById('keywords').value.split('\n').filter(k => k.trim());
    } else {
        // Use keywords from editable textarea (allows user to edit before generation)
        keywords = document.getElementById('file-keywords-text').value.split('\n').filter(k => k.trim());
    }
    
    // Get selected product counts from checkboxes
    const productCounts = Array.from(document.querySelectorAll('.product-count-checkbox:checked'))
        .map(cb => parseInt(cb.value));
    
    const postStatus = document.getElementById('post-status').value;
    const scheduleDate = document.getElementById('schedule-date').value;
    const scheduleTime = document.getElementById('schedule-time').value;
    const postsPerDay = postStatus === 'schedule' ? parseInt(document.getElementById('posts-per-day').value) : 1;
    const articleYear = document.getElementById('article-year').value;
    const includeYearInTitle = document.getElementById('include-year-in-title').checked;
    
    // Get delay settings
    const delayMin = parseFloat(document.getElementById('delay-min').value);
    const delayMax = parseFloat(document.getElementById('delay-max').value);
    
    if (keywords.length === 0) {
        showAlert('Please enter at least one keyword or upload a file with keywords', 'danger');
        return;
    }
    
    if (productCounts.length === 0) {
        showAlert('Please select at least one product count option', 'danger');
        return;
    }
    
    if (postStatus === 'schedule' && !scheduleDate) {
        showAlert('Please select a schedule date', 'danger');
        return;
    }
    
    // Get real-time data toggles
    const showPrice = document.getElementById('show-price')?.checked ?? true;
    const showReviews = document.getElementById('show-reviews')?.checked ?? true;
    
    const data = {
        keywords: keywords,
        product_counts: productCounts,
        post_status: postStatus,
        schedule_date: scheduleDate,
        schedule_time: scheduleTime,
        posts_per_day: postsPerDay,
        year: articleYear,
        include_year_in_title: includeYearInTitle,
        show_price: showPrice,
        show_reviews: showReviews,
        delay_min: delayMin,
        delay_max: delayMax
    };
    
    // Add loading state to start button
    const startBtn = document.getElementById('start-btn');
    if (startBtn) {
        startBtn.disabled = true;
        const icon = startBtn.querySelector('i');
        if (icon) {
            icon.className = 'spinner-border spinner-border-sm';
        }
        // Store original text and set loading text
        if (!startBtn.dataset.originalText) {
            startBtn.dataset.originalText = startBtn.textContent;
        }
        startBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Generating...';
    }
    
    fetch('/api/generate', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            if (startBtn) startBtn.style.display = 'none';
            const stopBtn = document.getElementById('stop-btn');
            if (stopBtn) stopBtn.style.display = 'inline-block';
            const progressSection = document.querySelector('.progress-section');
            if (progressSection) progressSection.classList.remove('hidden');
            const logOutput = document.getElementById('log-output');
            if (logOutput) logOutput.innerHTML = '';
        } else {
            // Reset button on error
            if (startBtn) {
                startBtn.disabled = false;
                const originalText = startBtn.dataset.originalText || 'Start Generation';
                startBtn.innerHTML = '<i class="bi bi-play-circle"></i> ' + originalText;
            }
            showAlert(data.message, 'danger');
        }
    })
    .catch(err => {
        // Reset button on error
        if (startBtn) {
            startBtn.disabled = false;
            const originalText = startBtn.dataset.originalText || 'Start Generation';
            startBtn.innerHTML = '<i class="bi bi-play-circle"></i> ' + originalText;
        }
        showAlert('Failed to start generation', 'danger');
    });
}

function stopGeneration() {
    fetch('/api/stop', {
        method: 'POST'
    })
    .then(res => res.json())
    .then(data => {
        const startBtn = document.getElementById('start-btn');
        const stopBtn = document.getElementById('stop-btn');
        
        if (startBtn) {
            startBtn.style.display = 'inline-block';
            startBtn.disabled = false;
            // Reset to normal state
            const originalText = startBtn.dataset.originalText || 'Start Generation';
            startBtn.innerHTML = '<i class="bi bi-play-circle"></i> ' + originalText;
        }
        
        if (stopBtn) {
            stopBtn.style.display = 'none';
        }
        
        showAlert('Generation stopped', 'info');
    })
    .catch(err => {
        showAlert('Failed to stop generation', 'danger');
    });
}

// Socket.IO event handlers
socket.on('log', (data) => {
    console.log('📝 Log received:', data.message);
    const logOutput = document.getElementById('log-output');
    if (logOutput) {
        const logEntry = document.createElement('div');
        logEntry.textContent = data.message;
        logEntry.className = 'text-gray-300';
        logOutput.appendChild(logEntry);
        logOutput.scrollTop = logOutput.scrollHeight;
    }
});

socket.on('progress', (data) => {
    console.log('📊 Progress:', data);
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    
    if (progressBar) {
        progressBar.style.width = data.percent + '%';
        progressBar.textContent = data.percent + '%';
    }
    if (progressText) {
        progressText.textContent = `Processing article ${data.current} of ${data.total}...`;
    }
});

socket.on('generation_complete', (data) => {
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    
    if (startBtn) {
        startBtn.style.display = 'inline-block';
        startBtn.disabled = false;
        // Remove loading state
        const originalText = startBtn.dataset.originalText || 'Start Generation';
        startBtn.innerHTML = '<i class="bi bi-play-circle"></i> ' + originalText;
    }
    
    if (stopBtn) {
        stopBtn.style.display = 'none';
    }
    
    showAlert('Generation completed successfully!', 'success');
});

// Utility functions
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.style.position = 'fixed';
    alertDiv.style.top = '20px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.style.minWidth = '300px';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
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
