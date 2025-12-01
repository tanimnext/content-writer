// Settings Page JavaScript

// Current selected API (default: gemini)
let currentSelectedAPI = 'gemini';

// Load configuration on page load
window.addEventListener('DOMContentLoaded', () => {
    loadConfig();
    setupPAAPIToggle();
    setupModalListeners();
});

function setupModalListeners() {
    // Close modals on Escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeEditPartnerTagModal();
            closeDeletePartnerTagModal();
            closeWordPressModal();
        }
    });
    
    // Save on Enter in edit modal
    document.getElementById('edit-partner-tag-id').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            saveEditPartnerTag();
        }
    });
    
    // Save on Enter in WordPress modal
    document.getElementById('wp-modal-site-name').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            saveWordPressSite();
        }
    });
    
    // Close modals when clicking outside
    document.getElementById('editPartnerTagModal').addEventListener('click', (e) => {
        if (e.target.id === 'editPartnerTagModal') {
            closeEditPartnerTagModal();
        }
    });
    
    document.getElementById('deletePartnerTagModal').addEventListener('click', (e) => {
        if (e.target.id === 'deletePartnerTagModal') {
            closeDeletePartnerTagModal();
        }
    });
    
    document.getElementById('wordpressSiteModal').addEventListener('click', (e) => {
        if (e.target.id === 'wordpressSiteModal') {
            closeWordPressModal();
        }
    });
}

function loadConfig() {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            // Load Gemini API config
            document.getElementById('gemini-keys').value = (config.gemini_api_keys || []).join('\n');
            document.getElementById('gemini-model').value = config.gemini_model || 'gemini-2.0-flash-exp';
            document.getElementById('gemini-endpoint').value = config.gemini_endpoint || 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent';
            
            // Load OpenAI API config
            document.getElementById('openai-keys').value = (config.openai_api_keys || []).join('\n');
            document.getElementById('openai-model').value = config.openai_model || 'gpt-4';
            document.getElementById('openai-endpoint').value = config.openai_endpoint || 'https://api.openai.com/v1/chat/completions';
            
            // Load LongCat API config
            document.getElementById('longcat-keys').value = (config.longcat_api_keys || []).join('\n');
            document.getElementById('longcat-model').value = config.longcat_model || 'LongCat-Flash-Chat';
            document.getElementById('longcat-endpoint').value = config.longcat_endpoint || 'https://api.longcat.chat/openai/v1/chat/completions';
            
            // Load DeepSeek API config
            document.getElementById('deepseek-keys').value = (config.deepseek_api_keys || []).join('\n');
            
            // Handle DeepSeek model selection
            const deepseekSelectedModel = config.deepseek_selected_model || 'deepseek-reasoner';
            const deepseekModels = config.deepseek_models || ['deepseek-chat', 'deepseek-reasoner'];
            
            // Set the dropdown value
            const modelSelect = document.getElementById('deepseek-model-select');
            if (deepseekModels.includes(deepseekSelectedModel)) {
                modelSelect.value = deepseekSelectedModel;
                document.getElementById('deepseek-model-custom').style.display = 'none';
            } else {
                modelSelect.value = 'custom';
                document.getElementById('deepseek-model-custom').value = deepseekSelectedModel;
                document.getElementById('deepseek-model-custom').style.display = 'block';
            }
            
            // Handle DeepSeek endpoint selection
            const deepseekSelectedEndpoint = config.deepseek_selected_endpoint || 'https://api.deepseek.com/v1';
            const deepseekEndpoints = config.deepseek_endpoints || ['https://api.deepseek.com/v1'];
            
            // Set the dropdown value
            const endpointSelect = document.getElementById('deepseek-endpoint-select');
            if (deepseekEndpoints.includes(deepseekSelectedEndpoint)) {
                endpointSelect.value = deepseekSelectedEndpoint;
                document.getElementById('deepseek-endpoint-custom').style.display = 'none';
            } else {
                endpointSelect.value = 'custom';
                document.getElementById('deepseek-endpoint-custom').value = deepseekSelectedEndpoint;
                document.getElementById('deepseek-endpoint-custom').style.display = 'block';
            }
            
            // Load WordPress config
            loadWordPressSites(config);
            
            // Load Amazon config
            loadPartnerTags(config);
            
            // Load YouTube API config
            document.getElementById('youtube-api-key').value = config.youtube_api_key || '';
            
            // Load PA API settings
            const usePaapi = config.use_paapi || false;
            if (usePaapi) {
                document.getElementById('scrapeWithPA').checked = true;
                document.getElementById('paapi-fields').style.display = 'block';
            } else {
                document.getElementById('scrapeWithoutPA').checked = true;
                document.getElementById('paapi-fields').style.display = 'none';
            }
            document.getElementById('pa-access-key').value = config.pa_access_key || '';
            document.getElementById('pa-secret-key').value = config.pa_secret_key || '';
            document.getElementById('pa-region').value = config.pa_region || 'us-east-1';
            
            // Set selected API and update UI
            const selectedAPI = config.selected_api || 'gemini';
            currentSelectedAPI = selectedAPI;
            selectAPI(selectedAPI);
        })
        .catch(err => {
            showAlert('Failed to load configuration', 'danger');
        });
}

// Select API Provider
function selectAPI(apiName) {
    // Update current selection
    currentSelectedAPI = apiName;
    
    // Hide all API sections
    document.getElementById('gemini-section').classList.add('hidden');
    document.getElementById('openai-section').classList.add('hidden');
    document.getElementById('longcat-section').classList.add('hidden');
    document.getElementById('deepseek-section').classList.add('hidden');
    
    // Show selected API section
    document.getElementById(`${apiName}-section`).classList.remove('hidden');
    
    // Update toggle button styles
    const allToggles = document.querySelectorAll('.api-toggle');
    allToggles.forEach(btn => {
        btn.classList.remove('active', 'from-blue-600', 'to-blue-700', 'from-purple-600', 'to-purple-700', 'from-green-600', 'to-green-700');
        btn.classList.add('bg-slate-700', 'text-gray-300');
    });
    
    // Style active toggle button
    const activeToggle = document.getElementById(`toggle-${apiName}`);
    activeToggle.classList.remove('bg-slate-700', 'text-gray-300');
    activeToggle.classList.add('active', 'text-white');
    
    if (apiName === 'gemini') {
        activeToggle.classList.add('bg-gradient-to-br', 'from-blue-600', 'to-blue-700');
    } else if (apiName === 'openai') {
        activeToggle.classList.add('bg-gradient-to-br', 'from-purple-600', 'to-purple-700');
    } else if (apiName === 'longcat') {
        activeToggle.classList.add('bg-gradient-to-br', 'from-green-600', 'to-green-700');
    } else if (apiName === 'deepseek') {
        activeToggle.classList.add('bg-gradient-to-br', 'from-cyan-600', 'to-cyan-700');
    }
}

function saveSettings() {
    const usePaapi = document.getElementById('scrapeWithPA').checked;
    
    const config = {
        selected_api: currentSelectedAPI,  // Save the selected API
        gemini_api_keys: document.getElementById('gemini-keys').value.split('\n').filter(k => k.trim()),
        gemini_model: document.getElementById('gemini-model').value.trim(),
        gemini_endpoint: document.getElementById('gemini-endpoint').value.trim(),
        openai_api_keys: document.getElementById('openai-keys').value.split('\n').filter(k => k.trim()),
        openai_model: document.getElementById('openai-model').value.trim(),
        openai_endpoint: document.getElementById('openai-endpoint').value.trim(),
        longcat_api_keys: document.getElementById('longcat-keys').value.split('\n').filter(k => k.trim()),
        longcat_model: document.getElementById('longcat-model').value.trim(),
        longcat_endpoint: document.getElementById('longcat-endpoint').value.trim(),
        deepseek_api_keys: document.getElementById('deepseek-keys').value.split('\n').filter(k => k.trim()),
        deepseek_models: ['deepseek-chat', 'deepseek-reasoner'], // Default models
        deepseek_selected_model: getDeepSeekSelectedModel(),
        deepseek_endpoints: ['https://api.deepseek.com/v1', 'https://api.deepseek.com'], // Default endpoints
        deepseek_selected_endpoint: getDeepSeekSelectedEndpoint(),
        wp_sites: [], // Will be populated from current config
        selected_wp_site: 0, // Will be set from current selection
        partner_tags: [], // Will be populated from current config
        selected_partner_tag: '', // Will be set from current selection
        youtube_api_key: document.getElementById('youtube-api-key').value.trim(),
        use_paapi: usePaapi,
        pa_access_key: document.getElementById('pa-access-key').value.trim(),
        pa_secret_key: document.getElementById('pa-secret-key').value.trim(),
        pa_region: document.getElementById('pa-region').value.trim()
    };
    
    // Get current config to preserve WP sites
    fetch('/api/config')
        .then(res => res.json())
        .then(currentConfig => {
            config.wp_sites = currentConfig.wp_sites || [];
            config.selected_wp_site = parseInt(document.getElementById('wp-site-select').value) || 0;
            config.partner_tags = currentConfig.partner_tags || [];
            config.selected_partner_tag = document.getElementById('selected-partner-tag').value || '';
            
            return fetch('/api/config', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });
        })
        .then(res => res.json())
        .then(data => {
            showAlert('Settings saved successfully!', 'success');
        })
        .catch(err => {
            showAlert('Failed to save settings', 'danger');
        });
}

function setupPAAPIToggle() {
    const scrapeWithPA = document.getElementById('scrapeWithPA');
    const scrapeWithoutPA = document.getElementById('scrapeWithoutPA');
    const paapiFields = document.getElementById('paapi-fields');
    
    if (scrapeWithPA && scrapeWithoutPA && paapiFields) {
        scrapeWithPA.addEventListener('change', () => {
            if (scrapeWithPA.checked) {
                paapiFields.style.display = 'block';
            }
        });
        
        scrapeWithoutPA.addEventListener('change', () => {
            if (scrapeWithoutPA.checked) {
                paapiFields.style.display = 'none';
            }
        });
    }
}

// Utility functions
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.style.position = 'fixed';
    alertDiv.style.bottom = '20px';
    alertDiv.style.left = '50%';
    alertDiv.style.transform = 'translateX(-50%)';
    alertDiv.style.zIndex = '9999';
    alertDiv.style.minWidth = '320px';
    alertDiv.style.maxWidth = '500px';
    alertDiv.style.padding = '16px 20px';
    alertDiv.style.backgroundColor = 'rgba(0, 0, 0, 0.85)';
    alertDiv.style.backdropFilter = 'blur(10px)';
    alertDiv.style.border = '1px solid rgba(255, 255, 255, 0.1)';
    alertDiv.style.borderRadius = '12px';
    alertDiv.style.boxShadow = '0 8px 32px rgba(0, 0, 0, 0.3)';
    alertDiv.style.color = 'white';
    alertDiv.style.fontSize = '14px';
    alertDiv.style.fontWeight = '500';
    alertDiv.style.textAlign = 'center';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="alert" style="position: absolute; top: 12px; right: 12px; opacity: 0.7;"></button>
    `;
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 2000);
}

function loadWordPressSites(config) {
    // Render sites as cards
    renderWordPressSites();
}

function renderWordPressSites() {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const sites = config.wp_sites || [];
            const selectedIndex = config.selected_wp_site || 0;
            
            // Populate the dropdown
            const siteSelect = document.getElementById('wp-site-select');
            siteSelect.innerHTML = '';
            
            if (sites.length === 0) {
                const option = document.createElement('option');
                option.value = '';
                option.textContent = 'No sites configured';
                option.disabled = true;
                siteSelect.appendChild(option);
            } else {
                sites.forEach((site, index) => {
                    const option = document.createElement('option');
                    option.value = index;
                    option.textContent = site.name || `Site ${index + 1}`;
                    if (index === selectedIndex) {
                        option.selected = true;
                    }
                    siteSelect.appendChild(option);
                });
            }
            
            // Render sites as cards
            const sitesList = document.getElementById('wp-sites-list');
            sitesList.innerHTML = '';
            
            if (sites.length === 0) {
                sitesList.innerHTML = `
                    <div class="text-center py-8 text-slate-400">
                        <i class="bi bi-wordpress text-4xl mb-4 block"></i>
                        <p>No WordPress sites configured</p>
                        <p class="text-sm">Click "Add Site" to get started</p>
                    </div>
                `;
                return;
            }
            
            sites.forEach((site, index) => {
                const isSelected = index === selectedIndex;
                const siteDiv = document.createElement('div');
                siteDiv.className = `group relative p-4 rounded-xl border transition-all duration-300 hover:shadow-lg cursor-pointer ${
                    isSelected 
                        ? 'bg-gradient-to-r from-blue-600/20 to-indigo-600/20 border-blue-500/50 shadow-lg shadow-blue-500/10' 
                        : 'bg-gradient-to-r from-slate-700 to-slate-600 hover:from-slate-600 hover:to-slate-500 border-slate-500/30'
                }`;
                
                siteDiv.onclick = () => selectWordPressSite(index);
                
                siteDiv.innerHTML = `
                    <div class="flex items-center justify-between">
                        <div class="flex items-center space-x-3 flex-1 min-w-0">
                            <div class="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center flex-shrink-0">
                                <i class="bi bi-wordpress text-white text-sm"></i>
                            </div>
                            <div class="flex-1 min-w-0">
                                <div class="flex items-center gap-2">
                                    <span class="text-white font-semibold text-base truncate">${site.name || `Site ${index + 1}`}</span>
                                    ${isSelected ? '<span class="px-2 py-1 bg-blue-500/20 text-blue-300 text-xs font-medium rounded-full border border-blue-500/30">Active</span>' : ''}
                                </div>
                                <span class="text-slate-400 text-sm block truncate">${site.url || 'No URL set'}</span>
                            </div>
                        </div>
                        <div class="flex space-x-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex-shrink-0">
                            <button onclick="event.stopPropagation(); editWordPressSite(${index})" 
                                    class="p-2 text-blue-400 hover:text-blue-300 hover:bg-blue-500/10 rounded-lg transition-all duration-200">
                                <i class="bi bi-pencil-fill text-xs"></i>
                            </button>
                            <button onclick="event.stopPropagation(); deleteWordPressSite(${index})" 
                                    class="p-2 text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded-lg transition-all duration-200">
                                <i class="bi bi-trash-fill text-xs"></i>
                            </button>
                        </div>
                    </div>
                `;
                sitesList.appendChild(siteDiv);
            });
        })
        .catch(err => {
            console.error('Failed to load WordPress sites:', err);
            showAlert('Failed to load WordPress sites', 'danger');
        });
}

function selectWordPressSite(index) {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            config.selected_wp_site = index;
            
            return fetch('/api/config', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });
        })
        .then(res => res.json())
        .then(data => {
            // Update dropdown selection
            document.getElementById('wp-site-select').value = index;
            // Re-render to show the selected site
            renderWordPressSites();
            showAlert('WordPress site selected successfully!', 'success');
        })
        .catch(err => {
            console.error('Failed to select WordPress site:', err);
            showAlert('Failed to select WordPress site', 'danger');
        });
}

function editWordPressSite(index) {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const wpSites = config.wp_sites || [];
            if (index >= 0 && index < wpSites.length) {
                const site = wpSites[index];
                isEditingWpSite = true;
                currentEditWpSiteIndex = index;
                
                document.getElementById('wp-modal-title').textContent = 'Edit WordPress Site';
                document.getElementById('wp-modal-site-name').value = site.name || '';
                document.getElementById('wp-modal-url').value = site.url || '';
                document.getElementById('wp-modal-user').value = site.user || '';
                document.getElementById('wp-modal-password').value = site.app_password || '';
                
                document.getElementById('wordpressSiteModal').classList.remove('hidden');
            }
        })
        .catch(err => {
            showAlert('Failed to load WordPress site data', 'danger');
        });
}

function deleteWordPressSite(index) {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const wpSites = config.wp_sites || [];
            
            if (wpSites.length <= 1) {
                showAlert('Cannot delete the last WordPress site', 'warning');
                return;
            }
            
            if (index >= 0 && index < wpSites.length) {
                const siteName = wpSites[index].name || `Site ${index + 1}`;
                
                // Create modal dynamically to avoid DOM timing issues
                showDeleteConfirmationModal(siteName, index);
            }
        })
        .catch(err => {
            console.error('Error in deleteWordPressSite:', err);
            showAlert('Failed to load site information', 'danger');
        });
}

function showDeleteConfirmationModal(siteName, siteIndex) {
    // Remove any existing modal first
    const existingModal = document.getElementById('deleteWpSiteModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Create modal HTML
    const modalHTML = `
        <div id="deleteWpSiteModal" class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
            <div class="bg-slate-800 rounded-lg shadow-xl max-w-md w-full border border-slate-700">
                <div class="p-6">
                    <div class="flex items-center gap-3 mb-6">
                        <div class="flex items-center justify-center w-12 h-12 bg-gradient-to-r from-red-500 to-red-600 rounded-lg">
                            <i class="bi bi-exclamation-triangle-fill text-white text-xl"></i>
                        </div>
                        <div>
                            <h3 class="text-lg font-bold text-white">Delete WordPress Site</h3>
                            <p class="text-gray-400 text-sm">This action cannot be undone</p>
                        </div>
                    </div>
                    
                    <div class="mb-6">
                        <p class="text-gray-300 text-sm leading-relaxed">
                            Are you sure you want to delete this WordPress site? All associated configuration will be permanently removed.
                        </p>
                        <div class="mt-3 p-3 bg-red-500/10 border border-red-500/20 rounded-lg">
                            <p class="text-red-400 text-sm font-medium">Site: <span id="delete-site-display-name">${siteName}</span></p>
                        </div>
                    </div>
                    
                    <div class="flex gap-3">
                        <button type="button" onclick="closeDeleteWpSiteModal()" 
                                class="flex-1 px-4 py-2 bg-slate-700 text-gray-300 rounded-lg hover:bg-slate-600 transition-colors duration-200">
                            Cancel
                        </button>
                        <button type="button" onclick="confirmDeleteWpSite(${siteIndex})" 
                                class="flex-1 px-4 py-2 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-lg hover:from-red-600 hover:to-red-700 transition-all duration-200 font-medium">
                            <i class="bi bi-trash mr-2"></i>Delete Site
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Add modal to body
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Add click outside to close
    const modal = document.getElementById('deleteWpSiteModal');
    modal.addEventListener('click', function(e) {
        if (e.target === this) {
            closeDeleteWpSiteModal();
        }
    });
}

function closeDeleteWpSiteModal() {
    const modal = document.getElementById('deleteWpSiteModal');
    if (modal) {
        modal.remove(); // Remove from DOM completely
    }
}

function confirmDeleteWpSite(siteIndex) {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const wpSites = config.wp_sites || [];
            
            if (siteIndex >= 0 && siteIndex < wpSites.length && wpSites.length > 1) {
                wpSites.splice(siteIndex, 1);
                config.wp_sites = wpSites;
                config.selected_wp_site = Math.min(siteIndex, wpSites.length - 1);
                
                return fetch('/api/config', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(config)
                });
            } else {
                throw new Error('Invalid site selection or cannot delete last site');
            }
        })
        .then(res => res.json())
        .then(data => {
            showAlert('WordPress site deleted successfully!', 'success');
            closeDeleteWpSiteModal();
            renderWordPressSites(); // Update display without full reload
        })
        .catch(err => {
            console.error('Delete error:', err);
            showAlert('Failed to delete WordPress site', 'danger');
            closeDeleteWpSiteModal();
        });
}

// Partner Tag Management Functions
let currentEditTagIndex = -1;
let currentDeleteTagIndex = -1;

// WordPress Site Management
let currentEditWpSiteIndex = -1;
let currentDeleteWpSiteIndex = -1;
let isEditingWpSite = false;

function openWordPressModal() {
    isEditingWpSite = false;
    currentEditWpSiteIndex = -1;
    
    document.getElementById('wp-modal-title').textContent = 'Add WordPress Site';
    document.getElementById('wp-modal-site-name').value = '';
    document.getElementById('wp-modal-url').value = '';
    document.getElementById('wp-modal-user').value = '';
    document.getElementById('wp-modal-password').value = '';
    
    document.getElementById('wordpressSiteModal').classList.remove('hidden');
}

function closeWordPressModal() {
    document.getElementById('wordpressSiteModal').classList.add('hidden');
    isEditingWpSite = false;
    currentEditWpSiteIndex = -1;
}

function saveWordPressSite() {
    const siteName = document.getElementById('wp-modal-site-name').value.trim();
    const siteUrl = document.getElementById('wp-modal-url').value.trim();
    const siteUser = document.getElementById('wp-modal-user').value.trim();
    const sitePassword = document.getElementById('wp-modal-password').value.trim();
    
    if (!siteName || !siteUrl) {
        showAlert('Site name and URL are required', 'warning');
        return;
    }
    
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const wpSites = config.wp_sites || [];
            
            if (isEditingWpSite && currentEditWpSiteIndex >= 0) {
                // Check if new name conflicts with other sites
                if (wpSites.some((site, index) => index !== currentEditWpSiteIndex && site.name === siteName)) {
                    showAlert('A site with this name already exists', 'warning');
                    return;
                }
                
                wpSites[currentEditWpSiteIndex] = {
                    name: siteName,
                    url: siteUrl,
                    user: siteUser,
                    app_password: sitePassword
                };
            } else {
                // Check if name already exists
                if (wpSites.some(site => site.name === siteName)) {
                    showAlert('A site with this name already exists', 'warning');
                    return;
                }
                
                wpSites.push({
                    name: siteName,
                    url: siteUrl,
                    user: siteUser,
                    app_password: sitePassword
                });
            }
            
            config.wp_sites = wpSites;
            
            return fetch('/api/config', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });
        })
        .then(res => res.json())
        .then(data => {
            showAlert(isEditingWpSite ? 'WordPress site updated successfully!' : 'WordPress site added successfully!', 'success');
            closeWordPressModal();
            renderWordPressSites();
        })
        .catch(err => {
            showAlert('Failed to save WordPress site', 'danger');
        });
}
function loadPartnerTags(config) {
    let partnerTags = config.partner_tags || [];
    
    // Migration: Update any tags that still have "Tag {number}" names to use ID as name
    let needsUpdate = false;
    partnerTags.forEach(tag => {
        if (tag.name && tag.name.startsWith('Tag ') && tag.name !== tag.id) {
            tag.name = tag.id;
            needsUpdate = true;
        }
    });
    
    // If migration was needed, save the updated config
    if (needsUpdate) {
        config.partner_tags = partnerTags;
        fetch('/api/config', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(config)
        }).then(() => {
            // Continue with rendering using migrated data
            renderPartnerTags(partnerTags, config.selected_partner_tag);
            document.getElementById('selected-partner-tag').value = config.selected_partner_tag || '';
        });
    } else {
        renderPartnerTags(partnerTags, config.selected_partner_tag);
        document.getElementById('selected-partner-tag').value = config.selected_partner_tag || '';
    }
}

function renderPartnerTags(tags, selectedTagId = '') {
    const tagsList = document.getElementById('partner-tags-list');
    const dropdown = document.getElementById('selected-partner-tag');
    
    // Clear existing tags
    tagsList.innerHTML = '';
    dropdown.innerHTML = '<option value="">Select a partner tag...</option>';
    
    // Render each tag
    tags.forEach((tag, index) => {
        // Add to dropdown - show only ID
        const option = document.createElement('option');
        option.value = tag.id;
        option.textContent = tag.id;
        dropdown.appendChild(option);
        
        // Check if this tag is selected
        const isSelected = tag.id === selectedTagId;
        
        // Add to list - modern card design
        const tagDiv = document.createElement('div');
        tagDiv.className = `group relative p-3 rounded-lg border transition-all duration-300 hover:shadow-lg hover:shadow-blue-500/10 ${
            isSelected 
                ? 'bg-gradient-to-r from-orange-600/20 to-red-600/20 border-orange-500/50 shadow-lg shadow-orange-500/10' 
                : 'bg-gradient-to-r from-slate-700 to-slate-600 hover:from-slate-600 hover:to-slate-500 border-slate-500/30'
        }`;
        tagDiv.innerHTML = `
            <div class="flex items-center justify-between">
                <div class="flex items-center space-x-2">
                    <div class="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                        <i class="bi bi-tag text-white text-xs"></i>
                    </div>
                    <div>
                        <div class="flex items-center gap-2">
                            <span class="text-white font-semibold text-base">${tag.id}</span>
                            ${isSelected ? '<span class="px-2 py-1 bg-orange-500/20 text-orange-300 text-xs font-medium rounded-full border border-orange-500/30">Active</span>' : ''}
                        </div>
                    </div>
                </div>
                <div class="flex space-x-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                    <button onclick="editPartnerTag(${index})" 
                            class="p-1.5 text-blue-400 hover:text-blue-300 hover:bg-blue-500/10 rounded-md transition-all duration-200">
                        <i class="bi bi-pencil-fill text-xs"></i>
                    </button>
                    <button onclick="deletePartnerTag(${index})" 
                            class="p-1.5 text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded-md transition-all duration-200">
                        <i class="bi bi-trash-fill text-xs"></i>
                    </button>
                </div>
            </div>
        `;
        tagsList.appendChild(tagDiv);
    });
}

function addPartnerTag() {
    const newTagInput = document.getElementById('new-partner-tag');
    const tagId = newTagInput.value.trim();
    
    if (!tagId) {
        showAlert('Please enter a partner tag ID', 'warning');
        return;
    }
    
    // Get current config
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const partnerTags = config.partner_tags || [];
            
            // Check if tag already exists
            if (partnerTags.some(tag => tag.id === tagId)) {
                showAlert('This partner tag already exists', 'warning');
                return;
            }
            
            // Add new tag
            const tagName = tagId; // Use ID as name
            partnerTags.push({ id: tagId, name: tagName });
            
            // Update config
            config.partner_tags = partnerTags;
            if (!config.selected_partner_tag && partnerTags.length === 1) {
                config.selected_partner_tag = tagId;
            }
            
            return fetch('/api/config', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });
        })
        .then(() => {
            // Fetch updated config and reload
            return fetch('/api/config');
        })
        .then(res => res.json())
        .then(data => {
            newTagInput.value = '';
            loadPartnerTags(data); // Reload tags
            showAlert('Partner tag added successfully!', 'success');
        })
        .catch(err => {
            showAlert('Failed to delete partner tag', 'danger');
        });
}

// Modal Functions
function closeEditPartnerTagModal() {
    document.getElementById('editPartnerTagModal').classList.add('hidden');
    currentEditTagIndex = -1;
}

function saveEditPartnerTag() {
    const newId = document.getElementById('edit-partner-tag-id').value.trim();
    if (!newId) {
        showAlert('Please enter a partner tag ID', 'warning');
        return;
    }
    
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const partnerTags = config.partner_tags || [];
            if (currentEditTagIndex >= 0 && currentEditTagIndex < partnerTags.length) {
                const oldId = partnerTags[currentEditTagIndex].id;
                partnerTags[currentEditTagIndex].id = newId;
                partnerTags[currentEditTagIndex].name = newId; // Update name to match ID
                config.partner_tags = partnerTags;
                
                // If this was the selected tag, update the selection
                if (config.selected_partner_tag === oldId) {
                    config.selected_partner_tag = newId;
                }
                
                return fetch('/api/config', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(config)
                });
            }
        })
        .then(() => {
            // Fetch updated config and reload
            return fetch('/api/config');
        })
        .then(res => res.json())
        .then(data => {
            loadPartnerTags(data);
            closeEditPartnerTagModal();
            showAlert('Partner tag updated successfully!', 'success');
        })
        .catch(err => {
            showAlert('Failed to update partner tag', 'danger');
        });
}

function closeDeletePartnerTagModal() {
    document.getElementById('deletePartnerTagModal').classList.add('hidden');
    currentDeleteTagIndex = -1;
}

function confirmDeletePartnerTag() {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const partnerTags = config.partner_tags || [];
            if (currentDeleteTagIndex >= 0 && currentDeleteTagIndex < partnerTags.length) {
                const deletedTag = partnerTags.splice(currentDeleteTagIndex, 1)[0];
                config.partner_tags = partnerTags;
                
                // If deleted tag was selected, clear selection
                if (config.selected_partner_tag === deletedTag.id) {
                    config.selected_partner_tag = partnerTags.length > 0 ? partnerTags[0].id : '';
                }
                
                return fetch('/api/config', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(config)
                });
            }
        })
        .then(() => {
            // Fetch updated config and reload
            return fetch('/api/config');
        })
        .then(res => res.json())
        .then(data => {
            loadPartnerTags(data);
            closeDeletePartnerTagModal();
            showAlert('Partner tag deleted successfully!', 'success');
        })
        .catch(err => {
            showAlert('Failed to delete partner tag', 'danger');
        });
}

function editPartnerTag(index) {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const partnerTags = config.partner_tags || [];
            if (index >= 0 && index < partnerTags.length) {
                currentEditTagIndex = index;
                document.getElementById('edit-partner-tag-id').value = partnerTags[index].id;
                document.getElementById('editPartnerTagModal').classList.remove('hidden');
            }
        })
        .catch(err => {
            showAlert('Failed to load partner tag data', 'danger');
        });
}

function deletePartnerTag(index) {
    fetch('/api/config')
        .then(res => res.json())
        .then(config => {
            const partnerTags = config.partner_tags || [];
            if (index >= 0 && index < partnerTags.length) {
                currentDeleteTagIndex = index;
                document.getElementById('delete-tag-display').textContent = partnerTags[index].id;
                document.getElementById('deletePartnerTagModal').classList.remove('hidden');
            }
        })
        .catch(err => {
            showAlert('Failed to load partner tag data', 'danger');
        });
}

function getDeepSeekSelectedModel() {
    const modelSelect = document.getElementById('deepseek-model-select');
    const customModelInput = document.getElementById('deepseek-model-custom');
    
    if (modelSelect.value === 'custom') {
        return customModelInput.value.trim() || 'deepseek-reasoner';
    }
    return modelSelect.value;
}

function getDeepSeekSelectedEndpoint() {
    const endpointSelect = document.getElementById('deepseek-endpoint-select');
    const customEndpointInput = document.getElementById('deepseek-endpoint-custom');
    
    if (endpointSelect.value === 'custom') {
        return customEndpointInput.value.trim() || 'https://api.deepseek.com/v1';
    }
    return endpointSelect.value;
}

function toggleCustomDeepSeekModel() {
    const modelSelect = document.getElementById('deepseek-model-select');
    const customModelInput = document.getElementById('deepseek-model-custom');
    
    if (modelSelect.value === 'custom') {
        customModelInput.style.display = 'block';
        customModelInput.focus();
    } else {
        customModelInput.style.display = 'none';
    }
}

function toggleCustomDeepSeekEndpoint() {
    const endpointSelect = document.getElementById('deepseek-endpoint-select');
    const customEndpointInput = document.getElementById('deepseek-endpoint-custom');
    
    if (endpointSelect.value === 'custom') {
        customEndpointInput.style.display = 'block';
        customEndpointInput.focus();
    } else {
        customEndpointInput.style.display = 'none';
    }
}
