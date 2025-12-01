// Buying Guide Generator JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const socket = io();
    let isGenerating = false;

    // Get DOM elements
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const manualTopicsRadio = document.getElementById('manualTopics');
    const fileTopicsRadio = document.getElementById('fileTopics');
    const manualInput = document.getElementById('manual-input');
    const fileInput = document.getElementById('file-input');
    const postStatusSelect = document.getElementById('post-status');
    const scheduleOptions = document.getElementById('schedule-options');

    // Null checks
    if (!startBtn || !stopBtn || !manualTopicsRadio || !fileTopicsRadio) {
        console.error('Critical DOM elements not found!');
        return;
    }

    // Input method toggle
    manualTopicsRadio.addEventListener('change', function() {
        if (this.checked) {
            manualInput.classList.remove('hidden');
            fileInput.classList.add('hidden');
            
            // Update label styles
            const manualLabel = document.querySelector('label[for="manualTopics"]');
            const fileLabel = document.querySelector('label[for="fileTopics"]');
            
            if (manualLabel) {
                manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-orange-600 text-white font-medium';
            }
            if (fileLabel) {
                fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
            }
        }
    });

    fileTopicsRadio.addEventListener('change', function() {
        if (this.checked) {
            manualInput.classList.add('hidden');
            fileInput.classList.remove('hidden');
            
            // Update label styles
            const manualLabel = document.querySelector('label[for="manualTopics"]');
            const fileLabel = document.querySelector('label[for="fileTopics"]');
            
            if (fileLabel) {
                fileLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-orange-600 text-white font-medium';
            }
            if (manualLabel) {
                manualLabel.className = 'flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 bg-white/5 hover:bg-white/10 text-gray-300 font-medium border border-white/10';
            }
        }
    });

    // Post status change handler
    if (postStatusSelect) {
        postStatusSelect.addEventListener('change', function() {
            if (this.value === 'future') {
                scheduleOptions.classList.remove('hidden');
                scheduleOptions.classList.add('active');
                
                // Set default date to tomorrow
                const tomorrow = new Date();
                tomorrow.setDate(tomorrow.getDate() + 1);
                const scheduleDateInput = document.getElementById('schedule-date');
                if (scheduleDateInput) {
                    scheduleDateInput.value = tomorrow.toISOString().split('T')[0];
                }
            } else {
                scheduleOptions.classList.add('hidden');
                scheduleOptions.classList.remove('active');
            }
        });
    }

    // CSV file upload handler
    const topicsFileInput = document.getElementById('topics-file');
    if (topicsFileInput) {
        topicsFileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                console.log(`File selected: ${file.name}`);
            }
        });
    }

    // Socket.IO event handlers
    socket.on('log', function(data) {
        addLog(data.message);
    });

    socket.on('progress', function(data) {
        updateProgress(data.progress, data.current, data.total);
    });

    socket.on('complete', function() {
        isGenerating = false;
        startBtn.disabled = false;
        stopBtn.disabled = true;
        startBtn.style.display = 'flex';
        stopBtn.style.display = 'none';
        
        // Reset button to normal state
        const icon = startBtn.querySelector('i');
        if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
        const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
        if (btnText && btnText.nodeType === Node.TEXT_NODE) {
            btnText.textContent = ' Start Generation';
        }
        
        addLog('✅ Generation completed!');
    });

    function addLog(message) {
        const logsDiv = document.getElementById('log-output');
        if (!logsDiv) return;
        
        const logEntry = document.createElement('div');
        logEntry.className = 'text-gray-400';
        logEntry.textContent = message;
        logsDiv.appendChild(logEntry);
        logsDiv.scrollTop = logsDiv.scrollHeight;
    }

    function updateProgress(progress, current, total) {
        const progressBar = document.getElementById('progress-bar');
        const progressText = document.getElementById('progress-text');
        const progressSection = document.querySelector('.progress-section');

        if (progressSection) {
            progressSection.classList.remove('hidden');
        }

        if (progressBar) {
            progressBar.style.width = progress + '%';
            progressBar.textContent = progress + '%';
        }
        if (progressText) {
            progressText.textContent = `Processing ${current} of ${total} buying guides...`;
        }
    }

    window.startGeneration = async function() {
        if (isGenerating) return;

        // Check activation first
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

        // Show progress section immediately
        const progressSection = document.querySelector('.progress-section');
        if (progressSection) {
            progressSection.classList.remove('hidden');
        }

        // Clear previous logs
        const logOutput = document.getElementById('log-output');
        if (logOutput) {
            logOutput.innerHTML = '';
        }

        // Get keywords
        let topicsText = '';
        if (manualTopicsRadio.checked) {
            topicsText = document.getElementById('topics').value.trim();
            if (!topicsText) {
                alert('Please enter at least one topic!');
                return;
            }
        } else {
            const topicsFile = document.getElementById('topics-file').files[0];
            if (!topicsFile) {
                alert('Please select a CSV file!');
                return;
            }
            topicsText = await topicsFile.text();
        }

        // Parse topics (Keyword, Category format)
        const lines = topicsText.split('\n').filter(line => line.trim());
        const keywords = lines.map(line => {
            const parts = line.split(',').map(p => p.trim());
            // Support both formats: "Keyword, Category" or just "Keyword"
            return {
                keyword: parts[0] || '',
                category: parts[1] || 'Buying Guide'  // Default to "Buying Guide" if no category
            };
        }).filter(item => item.keyword);

        if (keywords.length === 0) {
            alert('No valid topics found!');
            return;
        }

        // Get settings
        const postStatus = postStatusSelect.value;
        const scheduleDate = document.getElementById('schedule-date').value;
        const scheduleTime = document.getElementById('schedule-time').value;
        const postsPerDay = parseInt(document.getElementById('posts-per-day').value);
        const wordCount = document.getElementById('word-count').value;
        const year = document.getElementById('article-year').value || '2025';
        const includeYearInTitle = document.getElementById('include-year-in-title').checked;
        const delayMin = parseFloat(document.getElementById('delay-min').value);
        const delayMax = parseFloat(document.getElementById('delay-max').value);

        // Validate schedule settings
        if (postStatus === 'future' && !scheduleDate) {
            alert('Please select a schedule date!');
            return;
        }

        // Clear logs
        const logsDiv = document.getElementById('log-output');
        if (logsDiv) logsDiv.innerHTML = '';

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

        // Send request
        try {
            const response = await fetch('/api/generate_buying_guide', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    keywords: keywords,
                    post_status: postStatus,
                    schedule_date: scheduleDate,
                    schedule_time: scheduleTime,
                    posts_per_day: postsPerDay,
                    word_count: wordCount,
                    year: year,
                    include_year_in_title: includeYearInTitle,
                    delay_min: delayMin,
                    delay_max: delayMax
                })
            });

            const data = await response.json();
            
            if (data.success) {
                // Update UI
                isGenerating = true;
                stopBtn.disabled = false;
                startBtn.style.display = 'none';
                stopBtn.style.display = 'flex';
            } else {
                // Reset button on error
                startBtn.disabled = false;
                if (icon) icon.className = originalIconClass;
                if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                    btnText.textContent = ' ' + originalText;
                }
                alert(data.message || 'Failed to start generation');
            }
        } catch (error) {
            // Reset button on error
            startBtn.disabled = false;
            if (icon) icon.className = originalIconClass || 'bi bi-play-circle-fill text-xl';
            if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                btnText.textContent = ' ' + originalText;
            }
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        }
    };

    window.stopGeneration = async function() {
        if (!isGenerating) return;

        try {
            const response = await fetch('/api/stop_buying_guide', {
                method: 'POST'
            });

            const data = await response.json();
            
            if (data.success) {
                isGenerating = false;
                startBtn.disabled = false;
                stopBtn.disabled = true;
                startBtn.style.display = 'flex';
                stopBtn.style.display = 'none';
                
                // Reset button to normal state
                const icon = startBtn.querySelector('i');
                if (icon) icon.className = 'bi bi-play-circle-fill text-xl';
                const btnText = startBtn.childNodes[startBtn.childNodes.length - 1];
                if (btnText && btnText.nodeType === Node.TEXT_NODE) {
                    btnText.textContent = ' Start Generation';
                }
                addLog('⏹ Generation stopped by user');
            }
        } catch (error) {
            console.error('Error:', error);
        }
    };

    window.closeActivationWarning = function() {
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
    };

}); // End DOMContentLoaded
