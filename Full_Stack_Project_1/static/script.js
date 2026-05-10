// Form submission handler with loading state
document.addEventListener("DOMContentLoaded", function() {
    
    // Handle all forms with loading state
    const forms = document.querySelectorAll("form");
    
    forms.forEach(form => {
        form.addEventListener("submit", function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            const fileInput = form.querySelector('input[type="file"]');
            
            // Validate file input if exists
            if (fileInput && fileInput.files.length === 0) {
                e.preventDefault();
                showNotification("Please select a file", "error");
                return;
            }
            
            // Show loading state for image generation form
            if (submitBtn && submitBtn.innerText.includes("Generate")) {
                const originalText = submitBtn.innerText;
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="loading"></span> Generating...';
                
                // Store original text to restore if needed (not on page reload)
                setTimeout(() => {
                    if (submitBtn.disabled) {
                        submitBtn.disabled = false;
                        submitBtn.innerText = originalText;
                    }
                }, 60000); // Reset after 60 seconds
            }
        });
    });
    
    // Image error handling
    const images = document.querySelectorAll('.image-card img, .result-box img');
    images.forEach(img => {
        img.addEventListener('error', function() {
            this.style.display = 'none';
            const parent = this.parentElement;
            if (parent) {
                const errorMsg = document.createElement('p');
                errorMsg.innerText = '❌ Image failed to load';
                errorMsg.style.color = '#ef4444';
                errorMsg.style.fontSize = '14px';
                parent.appendChild(errorMsg);
            }
        });
    });
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
    
    // Copy prompt to clipboard functionality
    const promptTexts = document.querySelectorAll('.prompt-text');
    promptTexts.forEach(prompt => {
        prompt.style.cursor = 'pointer';
        prompt.addEventListener('click', function() {
            const text = this.innerText;
            navigator.clipboard.writeText(text).then(() => {
                showNotification('Prompt copied!', 'success');
            });
        });
    });
    
    // Notification system
    function showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerText = message;
        notification.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            padding: 12px 24px;
            border-radius: 10px;
            color: white;
            font-size: 14px;
            z-index: 1000;
            animation: slideIn 0.3s ease;
            background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }
    
    // Add animation styles
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.error-box, .notice-box');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
    
    // Image lazy loading
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.classList.add('loaded');
                    observer.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('.image-card img').forEach(img => {
            imageObserver.observe(img);
        });
    }
    
    // Download tracking
    const downloadBtns = document.querySelectorAll('.download-btn, .download-btn-small');
    downloadBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            console.log('Image downloaded');
            // You can add analytics tracking here
        });
    });
    
    // Prevent double form submission
    let isSubmitting = false;
    const allForms = document.querySelectorAll('form');
    allForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (isSubmitting) {
                e.preventDefault();
                return;
            }
            isSubmitting = true;
            setTimeout(() => {
                isSubmitting = false;
            }, 5000);
        });
    });
    
    // Add keyboard shortcut (Ctrl+Enter) for form submission
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        textarea.addEventListener('keydown', function(e) {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                const form = this.closest('form');
                if (form) {
                    const submitBtn = form.querySelector('button[type="submit"]');
                    if (submitBtn && !submitBtn.disabled) {
                        form.dispatchEvent(new Event('submit'));
                    }
                }
            }
        });
    });
});

// Console welcome message
console.log('%c✨ AI Image Generator SaaS ✨', 'color: #38bdf8; font-size: 16px; font-weight: bold;');
console.log('%cWelcome to the AI Image Generator!', 'color: #10b981; font-size: 12px;');