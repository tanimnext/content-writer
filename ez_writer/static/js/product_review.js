// Product Review Generator JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Socket.IO connection
    const socket = io();

    // DOM Elements
    const manualProductsRadio = document.getElementById('manualProducts');
    const fileProductsRadio = document.getElementById('fileProducts');
    const manualInput = document.getElementById('manual-input');
    const fileInput = document.getElementById('file-input');
    const postStatusSelect = document.getElementById('post-status');
    const scheduleOptions = document.getElementById('schedule-options');
    const productsFile = document.getElementById('products-file');
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const progressSection = document.querySelector('.progress-section');
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    const logOutput = document.getElementById('log-output');

    // Input method toggle
    if (manualProductsRadio && fileProductsRadio) {
        manualProductsRadio.addEventListener('change', function() {
            if (this.checked) {
                manualInput.classList.remove('hidden');
                fileInput.classList.add('hidden');
                
                // Update label styles
                const manualLabel = document.querySelector('label[for="manualProducts"]');
                const fileLabel = document.querySelector('label[for="fileProducts"]');
                
                if (manualLabel) {
                    manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-yellow-600 text-white font-medium';
                }
                if (fileLabel) {
                    fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
                }
            }
        });

        fileProductsRadio.addEventListener('change', function() {
            if (this.checked) {
                manualInput.classList.add('hidden');
                fileInput.classList.remove('hidden');
                
                // Update label styles
                const manualLabel = document.querySelector('label[for="manualProducts"]');
                const fileLabel = document.querySelector('label[for="fileProducts"]');
                
                if (manualLabel) {
                    manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
                }
                if (fileLabel) {
                    fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-yellow-600 text-white font-medium';
                }
            }
        });
    }

    // Post status change handler
    if (postStatusSelect && scheduleOptions) {
        postStatusSelect.addEventListener('change', function() {
            if (this.value === 'schedule') {
                scheduleOptions.classList.remove('hidden');
                scheduleOptions.classList.add('active');
            } else {
                scheduleOptions.classList.add('hidden');
                scheduleOptions.classList.remove('active');
            }
        });
    }

    // CSV file upload handler
    if (productsFile) {
        productsFile.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const data = new Uint8Array(e.target.result);
                    const workbook = XLSX.read(data, {type: 'array'});
                    const firstSheet = workbook.Sheets[workbook.SheetNames[0]];
                    const rows = XLSX.utils.sheet_to_json(firstSheet, {header: 1});
                    
                    // Convert to ASIN, Category format
                    const products = rows.filter(row => row[0]).map(row => {
                        const asin = row[0] ? row[0].toString().trim() : '';
                        const category = row[1] ? row[1].toString().trim() : '';
                        return `${asin}, ${category}`;
                    }).join('\n');
                    
                    document.getElementById('products').value = products;
                };
                reader.readAsArrayBuffer(file);
            }
        });
    }

    // Socket.IO event handlers
    socket.on('log', function(data) {
        if (logOutput) {
            const logEntry = document.createElement('div');
            logEntry.textContent = data.message;
            logOutput.appendChild(logEntry);
            logOutput.scrollTop = logOutput.scrollHeight;
        }
    });

    socket.on('progress', function(data) {
        if (progressBar && progressText) {
            const progress = data.progress || 0;
            progressBar.style.width = progress + '%';
            progressBar.textContent = progress + '%';
            progressText.textContent = `Generating review ${data.current || 0} of ${data.total || 0}...`;
        }
    });

    socket.on('complete', function(data) {
        if (startBtn && stopBtn && progressSection) {
            startBtn.style.display = 'block';
            startBtn.disabled = false;
            stopBtn.style.display = 'none';
            
            // Reset button to normal state
            const icon = startBtn.querySelector('i');
            if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
            const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
            if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                btnText.textContent = ' Start Generation';
            }
            
            if (progressText) {
                progressText.textContent = `✅ Complete! ${data.successful} successful, ${data.failed} failed`;
            }
        }
    });
});

async function startGeneration() {
    // Check activation FIRST before any validation or UI changes
    try {
        const activationResponse = await fetch('/api/check_activation');
        const activationData = await activationResponse.json();
        
        if (!activationData.activated) {
            const activationWarning = document.getElementById('activation-warning');
            if (activationWarning) {
                activationWarning.classList.remove('hidden');
            }
            return;
        }
    } catch (error) {
        console.error('Activation check failed:', error);
        alert('Unable to verify activation. Please try again.');
        return;
    }

    const inputMethod = document.querySelector('input[name="inputMethod"]:checked').value;
    const productsText = document.getElementById('products').value.trim();
    const postStatus = document.getElementById('post-status').value;
    const scheduleDate = document.getElementById('schedule-date').value;
    const scheduleTime = document.getElementById('schedule-time').value;
    const postsPerDay = parseInt(document.getElementById('posts-per-day').value);
    const wordCount = document.getElementById('word-count').value;
    const articleYear = document.getElementById('article-year').value;
    const includeYearInTitle = document.getElementById('include-year-in-title').checked;
    const delayMin = parseFloat(document.getElementById('delay-min').value);
    const delayMax = parseFloat(document.getElementById('delay-max').value);

    // Validate input
    if (!productsText) {
        alert('Please enter at least one product ASIN');
        return;
    }

    // Parse products (ASIN, Category format)
    const lines = productsText.split('\n').filter(line => line.trim());
    const asinsData = lines.map(line => {
        const parts = line.split(',').map(p => p.trim());
        return {
            asin: parts[0] || '',
            category: parts[1] || ''
        };
    }).filter(item => item.asin);

    if (asinsData.length === 0) {
        alert('No valid ASINs found. Please check your input format.');
        return;
    }

    // Validate schedule
    if (postStatus === 'schedule' && (!scheduleDate || !scheduleTime)) {
        alert('Please set schedule date and time');
        return;
    }

    // Show progress section
    const progressSection = document.querySelector('.progress-section');
    if (progressSection) {
        progressSection.classList.remove('hidden');
    }

    // Update UI - add loading state to button
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    
    if (startBtn) {
        startBtn.disabled = true;
        const icon = startBtn.querySelector('i');
        const originalIconClass = icon ? icon.className : '';
        if (icon) icon.className = 'spinner-border spinner-border-sm';
        const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
        const originalText = btnText && btnText.nodeType === Node.TEXT_NODE ? btnText.textContent.trim() : 'Start Generation';
        if (btnText && btnText.nodeType === Node.TEXT_NODE) {
            btnText.textContent = ' Generating...';
        }
    }

    // Clear log
    const logOutput = document.getElementById('log-output');
    if (logOutput) {
        logOutput.innerHTML = '';
    }

    // Start generation
    fetch('/api/generate_review', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            asins_data: asinsData,
            post_status: postStatus,
            schedule_date: scheduleDate,
            schedule_time: scheduleTime,
            posts_per_day: postsPerDay,
            word_count: wordCount,
            year: articleYear,
            include_year_in_title: includeYearInTitle,
            delay_min: delayMin,
            delay_max: delayMax,
            show_price: document.getElementById('show-price')?.checked ?? true,
            show_reviews: document.getElementById('show-reviews')?.checked ?? true
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Hide start button, show stop button
            if (startBtn && stopBtn) {
                startBtn.style.display = 'none';
                stopBtn.style.display = 'block';
            }
        } else {
            // Reset button on error
            alert(data.message || 'Failed to start generation');
            if (startBtn) {
                startBtn.disabled = false;
                const icon = startBtn.querySelector('i');
                if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
                const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
                if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                    btnText.textContent = ' Start Generation';
                }
            }
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to start generation');
        // Reset button on error
        if (startBtn) {
            startBtn.disabled = false;
            const icon = startBtn.querySelector('i');
            if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
            const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
            if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                btnText.textContent = ' Start Generation';
            }
        }
    });
}

function stopGeneration() {
    fetch('/api/stop_review', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        const startBtn = document.getElementById('start-btn');
        const stopBtn = document.getElementById('stop-btn');
        if (startBtn && stopBtn) {
            startBtn.style.display = 'block';
            startBtn.disabled = false;
            
            // Reset button to normal state
            const icon = startBtn.querySelector('i');
            if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
            const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
            if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                btnText.textContent = ' Start Generation';
            }
            stopBtn.style.display = 'none';
        }
    });
}

function closeActivationWarning() {
    const activationWarning = document.getElementById('activation-warning');
    if (activationWarning) {
        activationWarning.classList.add('hidden');
    }
    
    // Reset Start Generation button
    const startBtn = document.getElementById('start-btn');
    if (startBtn) {
        startBtn.disabled = false;
        const icon = startBtn.querySelector('i');
        if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
        const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
        if (btnText && btnText.nodeType === Node.TEXT_NODE) {
            btnText.textContent = ' Start Generation';
        }
    }
}

