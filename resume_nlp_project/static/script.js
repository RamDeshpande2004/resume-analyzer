/**
 * Resume AI - Client-side JavaScript
 */

// Utility Functions

/**
 * Format a number with thousands separator
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

/**
 * Get color based on percentage value
 */
function getColorForPercentage(percentage) {
    if (percentage >= 80) return '#28a745'; // Green
    if (percentage >= 60) return '#ffc107'; // Yellow
    if (percentage >= 40) return '#ff9800'; // Orange
    return '#dc3545'; // Red
}

/**
 * Get badge class based on match level
 */
function getBadgeClass(matchLevel) {
    switch (matchLevel) {
        case 'Excellent':
            return 'badge-success';
        case 'Good':
            return 'badge-info';
        case 'Moderate':
            return 'badge-warning';
        case 'Fair':
            return 'badge-warning';
        case 'Poor':
            return 'badge-danger';
        default:
            return 'badge-secondary';
    }
}

/**
 * Create a skill progress bar
 */
function createSkillBar(skillName, frequency, maxFreq = 15) {
    const percentage = (frequency / maxFreq) * 100;
    return `
        <div class="mb-3">
            <div class="d-flex justify-content-between mb-1">
                <span class="fw-500">${skillName}</span>
                <span class="badge bg-secondary">${frequency}</span>
            </div>
            <div class="progress" style="height: 8px;">
                <div class="progress-bar" style="width: ${percentage}%"></div>
            </div>
        </div>
    `;
}

/**
 * Create a skill badge
 */
function createSkillBadge(skill, type = 'primary') {
    return `<span class="badge bg-${type} me-2 mb-2">${skill}</span>`;
}

/**
 * Format text with word wrapping
 */
function truncateText(text, maxLength = 100) {
    if (text.length > maxLength) {
        return text.substring(0, maxLength) + '...';
    }
    return text;
}

/**
 * Show toast notification (optional - for future use)
 */
function showToast(message, type = 'info') {
    // Create toast element
    const toastId = 'toast-' + Date.now();
    const toastClass = `alert-${type}`;
    
    const toastHTML = `
        <div id="${toastId}" class="alert ${toastClass} alert-dismissible fade show position-fixed" 
             style="top: 20px; right: 20px; z-index: 9999; min-width: 300px;" 
             role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Add to page
    document.body.insertAdjacentHTML('beforeend', toastHTML);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        const toastEl = document.getElementById(toastId);
        if (toastEl) {
            const bsToast = new bootstrap.Toast(toastEl);
            bsToast.hide();
        }
    }, 5000);
}

/**
 * Create chart for skills distribution (optional)
 */
function createSkillsChart(skills, canvasId) {
    if (!skills || Object.keys(skills).length === 0) return;
    
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const labels = Object.keys(skills).slice(0, 8);
    const data = Object.values(skills).slice(0, 8);
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Frequency',
                data: data,
                backgroundColor: [
                    '#667eea',
                    '#764ba2',
                    '#f093fb',
                    '#4facfe',
                    '#00f2fe',
                    '#43e97b',
                    '#fa709a',
                    '#fee140'
                ],
                borderRadius: 5,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: Math.max(...data) + 2
                }
            }
        }
    });
}

/**
 * Export results to PDF (future feature)
 */
function exportResultsToPDF() {
    // This would require additional library like jsPDF
    alert('PDF export feature coming soon!');
}

/**
 * Print results
 */
function printResults() {
    window.print();
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard!', 'success');
    }).catch(() => {
        showToast('Failed to copy', 'danger');
    });
}

/**
 * Parse URL parameters
 */
function getURLParameter(name) {
    return decodeURIComponent((new RegExp('[?|&]' + name + '=' + '([^&;]+?)(&|#|;|$)').exec(location.search) || [, ""])[1].replace(/\+/g, '%20')) || null;
}

// Page-specific functionality

/**
 * Initialize home page
 */
document.addEventListener('DOMContentLoaded', function() {
    // Home page drag and drop (if not already handled)
    const dropZone = document.getElementById('dropZone');
    
    if (dropZone) {
        // Already handled in index.html inline scripts
    }
    
    // Add smooth scroll behavior
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

/**
 * Results page utilities
 */
const ResultsPage = {
    /**
     * Display category breakdown chart
     */
    displayCategoryChart: function(data) {
        const canvasId = 'categoryChart';
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        
        const labels = Object.keys(data.classification.all_categories);
        const values = Object.values(data.classification.all_categories);
        const colors = [
            '#28a745',
            '#007bff',
            '#ffc107',
            '#dc3545',
            '#6f42c1'
        ];
        
        new Chart(canvas, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderColor: '#fff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    },
    
    /**
     * Display skills comparison chart
     */
    displaySkillsChart: function(technicalSkills) {
        const canvasId = 'skillsChart';
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        
        const labels = Object.keys(technicalSkills).slice(0, 8);
        const data = Object.values(technicalSkills).slice(0, 8);
        
        new Chart(canvas, {
            type: 'horizontalBar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Frequency',
                    data: data,
                    backgroundColor: '#667eea'
                }]
            },
            options: {
                responsive: true,
                indexAxis: 'y',
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    },
    
    /**
     * Download results as JSON
     */
    downloadResultsJSON: function(data) {
        const element = document.createElement('a');
        element.setAttribute('href', 'data:application/json;charset=utf-8,' + 
                            encodeURIComponent(JSON.stringify(data, null, 2)));
        element.setAttribute('download', 'resume_analysis_results.json');
        element.style.display = 'none';
        document.body.appendChild(element);
        element.click();
        document.body.removeChild(element);
    },
    
    /**
     * Share results (placeholder)
     */
    shareResults: function() {
        if (navigator.share) {
            navigator.share({
                title: 'Resume Analysis Results',
                text: 'Check out my resume analysis results!',
                url: window.location.href
            });
        } else {
            showToast('Sharing not supported on this browser', 'info');
        }
    }
};

/**
 * API Communication
 */
const API = {
    /**
     * Analyze resume
     */
    analyzeResume: async function(file) {
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Analysis failed');
            }
            
            return await response.json();
        } catch (error) {
            throw error;
        }
    },
    
    /**
     * Get health status
     */
    getHealthStatus: async function() {
        try {
            const response = await fetch('/health');
            return await response.json();
        } catch (error) {
            console.error('Health check failed:', error);
            return null;
        }
    },
    
    /**
     * Get sample analysis
     */
    getSampleAnalysis: async function() {
        try {
            const response = await fetch('/sample');
            return await response.json();
        } catch (error) {
            console.error('Failed to get sample:', error);
            return null;
        }
    }
};

/**
 * Initialize tooltips and popovers (Bootstrap)
 */
function initializeBootstrapComponents() {
    // Tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', initializeBootstrapComponents);
