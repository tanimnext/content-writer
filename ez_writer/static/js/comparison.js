// Comparison Article Generator JavaScript

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {

const socket = io();
let isGenerating = false;

// DOM Elements
const asinPairsInput = document.getElementById('asin-pairs');
const fileUpload = document.getElementById('file-upload');
const wordCountSelect = document.getElementById('word-count');
const postStatusSelect = document.getElementById('post-status');
const scheduleOptions = document.querySelector('.schedule-options');
const scheduleDateInput = document.getElementById('schedule-date');
const scheduleTimeInput = document.getElementById('schedule-time');
const postsPerDayInput = document.getElementById('posts-per-day');
const startBtn = document.getElementById('start-btn');
const stopBtn = document.getElementById('stop-btn');
const progressSection = document.getElementById('progress-section');
const progressBar = document.getElementById('progress-bar');
const progressText = document.getElementById('progress-text');
const currentArticleSpan = document.getElementById('current-article');
const totalArticlesSpan = document.getElementById('total-articles');
const logsDiv = document.getElementById('logs');

// Method toggle
const manualAsinsRadio = document.getElementById('manualAsins');
const fileAsinsRadio = document.getElementById('fileAsins');
const manualAsinsSection = document.getElementById('manual-asins-section');
const fileAsinsSection = document.getElementById('file-asins-section');
const filePreview = document.getElementById('file-preview');
const fileAsinsText = document.getElementById('file-asins-text');

// Verify critical elements exist
if (!startBtn || !manualAsinsRadio || !fileAsinsRadio) {
    console.error('Critical DOM elements not found!');
    return;
}

// Toggle between manual and file input
manualAsinsRadio.addEventListener('change', function() {
    if (this.checked) {
        manualAsinsSection.style.display = 'block';
        fileAsinsSection.style.display = 'none';
        
        // Update label styles
        const manualLabel = document.querySelector('label[for="manualAsins"]');
        const fileLabel = document.querySelector('label[for="fileAsins"]');
        
        manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-green-600 text-white font-medium';
        fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
    }
});

fileAsinsRadio.addEventListener('change', function() {
    if (this.checked) {
        manualAsinsSection.style.display = 'none';
        fileAsinsSection.style.display = 'block';
        
        // Update label styles
        const manualLabel = document.querySelector('label[for="manualAsins"]');
        const fileLabel = document.querySelector('label[for="fileAsins"]');
        
        fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-green-600 text-white font-medium';
        manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
    }
});

// Show/hide schedule options based on post status
postStatusSelect.addEventListener('change', function() {
    if (this.value === 'future') {
        scheduleOptions.classList.remove('hidden');
        scheduleDateInput.required = true;
        scheduleTimeInput.required = true;
        
        // Set default date to tomorrow
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        scheduleDateInput.value = tomorrow.toISOString().split('T')[0];
    } else {
        scheduleOptions.classList.add('hidden');
        scheduleDateInput.required = false;
        scheduleTimeInput.required = false;
    }
});

// File upload handler
fileUpload.addEventListener('change', async function(e) {
    const file = e.target.files[0];
    if (!file) return;
    
    try {
        const text = await file.text();
        let pairs = [];
        
        if (file.name.endsWith('.csv')) {
            // Parse CSV
            const lines = text.split('\n').filter(line => line.trim());
            pairs = lines.map(line => {
                const parts = line.split(/,|\t/).map(p => p.trim());
                if (parts.length >= 2) {
                    // Format: ASIN1, ASIN2, Category (optional)
                    const asin1 = parts[0];
                    const asin2 = parts[1];
                    const category = parts[2] || 'Product Comparison';
                    return `${asin1}, ${asin2}, ${category}`;
                }
                return line.trim();
            });
        } else {
            // For Excel files, user needs to paste manually
            showToast('Please copy the ASIN pairs from Excel and paste them in the text area.\nFormat: ASIN1, ASIN2, Category (one per line)', 'info');
            return;
        }
        
        // Show file preview
        filePreview.classList.remove('hidden');
        document.getElementById('file-name').textContent = file.name;
        document.getElementById('file-count').textContent = pairs.length;
        fileAsinsText.value = pairs.join('\n');
        
        // Show success message
        showToast('File loaded successfully! ' + pairs.length + ' ASIN pairs imported.', 'success');
        
    } catch (error) {
        console.error('Error reading file:', error);
        showToast('Error reading file: ' + error.message, 'error');
    }
});

// Start button click handler
startBtn.addEventListener('click', async function(e) {
    e.preventDefault();
    
    if (isGenerating) return;
    
    // Check activation first
    try {
        const response = await fetch('/api/check_activation');
        const data = await response.json();
        
        if (!data.activated) {
            showActivationWarning();
            return;
        }
    } catch (error) {
        console.error('Error checking activation:', error);
        showToast('Error checking activation status', 'error');
        return;
    }
    
    // Get ASIN pairs from the active input method
    let asinPairsText = '';
    if (manualAsinsRadio.checked) {
        asinPairsText = asinPairsInput.value.trim();
    } else {
        asinPairsText = fileAsinsText.value.trim();
    }
    
    if (!asinPairsText) {
        showToast('Please enter at least one ASIN pair', 'error');
        return;
    }
    
    // Parse ASIN pairs with optional categories
    const asinPairs = asinPairsText.split('\n')
        .map(line => line.trim())
        .filter(line => line && line.includes(','))
        .map(line => {
            const parts = line.split(',').map(p => p.trim());
            if (parts.length >= 2) {
                return {
                    asin1: parts[0],
                    asin2: parts[1],
                    category: parts[2] || 'Product Comparison'
                };
            }
            return null;
        })
        .filter(pair => pair !== null);
    
    if (asinPairs.length === 0) {
        showToast('Please enter valid ASIN pairs (ASIN1, ASIN2, Category)', 'error');
        return;
    }
    
    // Validate scheduling if needed
    const postStatus = postStatusSelect.value;
    if (postStatus === 'future') {
        if (!scheduleDateInput.value) {
            showToast('Please select a start date for scheduling', 'error');
            return;
        }
    }
    
    // Prepare data
    const formData = {
        asin_pairs: asinPairs,
        word_count: wordCountSelect.value,
        post_status: postStatus,
        schedule_date: scheduleDateInput.value,
        schedule_time: scheduleTimeInput.value,
        posts_per_day: parseInt(postsPerDayInput.value),
        delay_min: parseFloat(document.getElementById('delay-min').value),
        delay_max: parseFloat(document.getElementById('delay-max').value),
        show_price: document.getElementById('show-price')?.checked ?? true,
        show_reviews: document.getElementById('show-reviews')?.checked ?? true
    };
    
    // Start generation
    // Add loading state to button
    startBtn.disabled = true;
    const icon = startBtn.querySelector('i');
    const originalIconClass = icon ? icon.className : '';
    if (icon) icon.className = 'spinner-border spinner-border-sm';
    const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
    const originalText = btnText && btnText.nodeType === Node.TEXT_NODE ? btnText.textContent.trim() : 'Start Generation';
    if (btnText && btnText.nodeType === Node.TEXT_NODE) {
        btnText.textContent = ' Generating...';
    }
    
    try {
        const response = await fetch('/api/generate_comparison', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            isGenerating = true;
            startBtn.classList.add('hidden');
            stopBtn.classList.remove('hidden');
            progressSection.classList.remove('hidden');
            logsDiv.innerHTML = '';
            
            // Disable form inputs
            asinPairsInput.disabled = true;
            fileAsinsText.disabled = true;
            fileUpload.disabled = true;
            wordCountSelect.disabled = true;
            postStatusSelect.disabled = true;
            scheduleDateInput.disabled = true;
            scheduleTimeInput.disabled = true;
            postsPerDayInput.disabled = true;
            manualAsinsRadio.disabled = true;
            fileAsinsRadio.disabled = true;
            
            showToast('Comparison generation started!', 'success');
        } else {
            // Reset button on error
            startBtn.disabled = false;
            if (icon) icon.className = originalIconClass;
            if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                btnText.textContent = ' ' + originalText;
            }
            showToast(data.message || 'Failed to start generation', 'error');
        }
    } catch (error) {
        // Reset button on error
        startBtn.disabled = false;
        if (icon) icon.className = originalIconClass || 'bi bi-lightning-charge-fill text-xl';
        if (btnText && btnText.nodeType === Node.TEXT_NODE) {
            btnText.textContent = ' ' + originalText;
        }
        console.error('Error starting generation:', error);
        showToast('Error: ' + error.message, 'error');
    }
});

// Stop button
stopBtn.addEventListener('click', async function() {
    try {
        const response = await fetch('/api/stop_comparison', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            isGenerating = false;
            startBtn.classList.remove('hidden');
            startBtn.disabled = false;
            stopBtn.classList.add('hidden');
            
            // Reset button to normal state
            const icon = startBtn.querySelector('i');
            if (icon) icon.className = 'bi bi-lightning-charge-fill text-xl';
            const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
            if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                btnText.textContent = ' Start Generation';
            }
            
            // Re-enable form inputs
            asinPairsInput.disabled = false;
            fileAsinsText.disabled = false;
            fileUpload.disabled = false;
            wordCountSelect.disabled = false;
            postStatusSelect.disabled = false;
            scheduleDateInput.disabled = false;
            scheduleTimeInput.disabled = false;
            postsPerDayInput.disabled = false;
            manualAsinsRadio.disabled = false;
            fileAsinsRadio.disabled = false;
            
            showToast('Generation stopped', 'info');
        }
    } catch (error) {
        console.error('Error stopping generation:', error);
        showToast('Error: ' + error.message, 'error');
    }
});

// Socket.IO event listeners
socket.on('progress', function(data) {
    progressBar.style.width = data.progress + '%';
    progressText.textContent = data.progress + '%';
    currentArticleSpan.textContent = data.current;
    totalArticlesSpan.textContent = data.total;
});

socket.on('log', function(data) {
    const logEntry = document.createElement('div');
    logEntry.textContent = data.message;
    logsDiv.appendChild(logEntry);
    logsDiv.scrollTop = logsDiv.scrollHeight;
});

socket.on('complete', function() {
    isGenerating = false;
    startBtn.classList.remove('hidden');
    startBtn.disabled = false;
    stopBtn.classList.add('hidden');
    
    // Reset button to normal state
    const icon = startBtn.querySelector('i');
    if (icon) icon.className = 'bi bi-lightning-charge-fill text-xl';
    const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
    if (btnText && btnText.nodeType === Node.TEXT_NODE) {
        btnText.textContent = ' Start Generation';
    }
    
    // Re-enable form inputs
    asinPairsInput.disabled = false;
    fileAsinsText.disabled = false;
    fileUpload.disabled = false;
    wordCountSelect.disabled = false;
    postStatusSelect.disabled = false;
    scheduleDateInput.disabled = false;
    scheduleTimeInput.disabled = false;
    postsPerDayInput.disabled = false;
    manualAsinsRadio.disabled = false;
    fileAsinsRadio.disabled = false;
    
    showToast('Comparison generation completed!', 'success');
});

// Activation warning modal functions
function showActivationWarning() {
    // The modal is in base.html
    const modal = document.getElementById('activationWarningModal');
    if (modal) {
        modal.classList.remove('hidden');
    } else {
        alert('Please activate Ez Writer to start generating articles. Click the "Activate" button in the navigation menu.');
    }
}

function closeActivationWarning() {
    const modal = document.getElementById('activationWarningModal');
    if (modal) {
        modal.classList.add('hidden');
    }
}

// Toast notification function
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `fixed top-4 right-4 px-6 py-3 rounded-lg shadow-lg text-white z-50 animate-fade-in-down`;
    
    switch(type) {
        case 'success':
            toast.classList.add('bg-green-500');
            break;
        case 'error':
            toast.classList.add('bg-red-500');
            break;
        case 'info':
            toast.classList.add('bg-blue-500');
            break;
        default:
            toast.classList.add('bg-gray-500');
    }
    
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 4000);
}

// Set default date to tomorrow on page load
const tomorrow = new Date();
tomorrow.setDate(tomorrow.getDate() + 1);
if (scheduleDateInput) {
    scheduleDateInput.value = tomorrow.toISOString().split('T')[0];
}

}); // End of DOMContentLoaded
