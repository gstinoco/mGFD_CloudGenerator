/*
toast.js — Global Toast Notification System

Overview:
    Displays safe, non-blocking floating notifications using DOM textContent
    construction (preventing HTML injection) and full Light/Dark theme support.

Public API:
    window.showToast(title, message, type, duration)

Credits:
    All the codes presented below were developed by:
        Dr. Gerardo Tinoco-Guerrero
        Dr. Francisco Javier Domínguez-Mota
        Dr. José Alberto Guzmán-Torres
        Universidad Michoacana de San Nicolás de Hidalgo
        gerardo.tinoco@umich.mx

    With the funding of:
        Secretary of Science, Humanities, Technology and Innovation, SECIHTI (Secretaria de Ciencia, Humanidades, Tecnología e Innovación). México.
        Coordination of Scientific Research, CIC-UMSNH (Coordinación de la Investigación Científica de la Universidad Michoacana de San Nicolás de Hidalgo, CIC-UMSNH). México.
        Aula CIMNE-Morelia. México.
        SIIIA MATH: Soluciones en Ingeniería. México.

Date:
    August, 2025.
Last Modification:
    December, 2026.
*/

document.addEventListener('DOMContentLoaded', () => {                                                                                    // Create toast container on DOM ready
    if (!document.getElementById('toast-container')) {                                                                                 // Avoid duplicate containers
        const container     = document.createElement('div');                                                                           // Allocate container element
        container.id        = 'toast-container';                                                                                       // Assign global ID
        container.className = 'fixed top-24 right-4 z-[9999] flex flex-col gap-3 pointer-events-none';                                 // Position below floating navbar
        document.body.appendChild(container);                                                                                          // Attach to document body
    }
});

/*
showToast
Display a floating non-blocking notification with XSS-safe DOM rendering.

Input:
    title       string          Notification heading text.
    message     string          Detailed notification body text.
    type        string          Severity ('info', 'success', 'warning', 'error').
    duration    number          Auto-dismiss timeout in milliseconds (default 4000).

Output:
    None
*/
window.showToast = function (title, message, type = 'info', duration = 4000) {
    let container = document.getElementById('toast-container');                                                                        // Look up container node
    if (!container) {                                                                                                                  // Create lazily if invoked early
        container           = document.createElement('div');                                                                           // Allocate container
        container.id        = 'toast-container';                                                                                       // Assign ID
        container.className = 'fixed top-24 right-4 z-[9999] flex flex-col gap-3 pointer-events-none';                                 // Apply positioning classes
        document.body.appendChild(container);                                                                                          // Append to body
    }

    const toast     = document.createElement('div');                                                                                   // Build toast root node
    toast.className = (                                                                                                                // Light and Dark theme styling
        'pointer-events-auto flex items-start gap-3 w-80 p-4 rounded-2xl border border-slate-200 dark:border-slate-700 '
        + 'bg-white/95 dark:bg-surface-darkCard/95 backdrop-blur-xl shadow-2xl transform transition-all duration-300 translate-x-full opacity-0'
    );

    let iconClass = 'fa-info-circle text-blue-600 dark:text-blue-400';                                                                 // Default info icon classes
    let bgIcon    = 'bg-blue-100 dark:bg-blue-500/10 border-blue-200 dark:border-blue-500/20';                                         // Default info badge classes
    if (type === 'success') {                                                                                                          // Success styling
        iconClass = 'fa-check-circle text-teal-600 dark:text-teal-400';                                                                // Success icon
        bgIcon    = 'bg-teal-100 dark:bg-teal-500/10 border-teal-200 dark:border-teal-500/20';                                         // Success badge
    } else if (type === 'warning') {                                                                                                   // Warning styling
        iconClass = 'fa-exclamation-triangle text-amber-600 dark:text-amber-400';                                                      // Warning icon
        bgIcon    = 'bg-amber-100 dark:bg-amber-500/10 border-amber-200 dark:border-amber-500/20';                                     // Warning badge
    } else if (type === 'error') {                                                                                                     // Error styling
        iconClass = 'fa-exclamation-circle text-red-600 dark:text-red-400';                                                            // Error icon
        bgIcon    = 'bg-red-100 dark:bg-red-500/10 border-red-200 dark:border-red-500/20';                                             // Error badge
    }

    const iconWrap     = document.createElement('div');                                                                                // Allocate icon wrapper
    iconWrap.className = `h-10 w-10 shrink-0 rounded-xl border flex items-center justify-center ${bgIcon}`;                            // Apply badge styles
    const iconEl       = document.createElement('i');                                                                                  // Allocate icon element
    iconEl.className   = `fas ${iconClass} text-lg`;                                                                                   // Apply FontAwesome classes
    iconWrap.appendChild(iconEl);                                                                                                      // Nest icon inside wrapper

    const bodyWrap     = document.createElement('div');                                                                                // Allocate text container
    bodyWrap.className = 'flex-1 pt-0.5 min-w-0';                                                                                      // Enable wrapping inside flex item
    const titleEl      = document.createElement('h4');                                                                                 // Allocate title heading
    titleEl.className  = 'text-sm font-bold text-black dark:text-white mb-0.5';                                                        // Apply Light/Dark title style
    titleEl.textContent = String(title || '');                                                                                         // Assign text safely via textContent
    const msgEl        = document.createElement('p');                                                                                  // Allocate message paragraph
    msgEl.className    = 'text-sm text-gray-600 dark:text-gray-400 leading-snug break-words';                                          // Apply Light/Dark body style
    msgEl.textContent  = String(message || '');                                                                                        // Assign text safely via textContent
    bodyWrap.appendChild(titleEl);                                                                                                     // Append title
    bodyWrap.appendChild(msgEl);                                                                                                       // Append message

    const dismissToast = () => {                                                                                                       // Animated removal helper
        toast.classList.add('opacity-0', 'translate-x-full');                                                                          // Slide out and fade
        setTimeout(() => {                                                                                                             // Wait for transition end
            if (toast.parentNode) toast.remove();                                                                                      // Remove from DOM
        }, 300);
    };

    const closeBtn     = document.createElement('button');                                                                             // Allocate close button
    closeBtn.type      = 'button';                                                                                                     // Prevent form submission
    closeBtn.className = 'shrink-0 text-gray-400 hover:text-black dark:text-gray-500 dark:hover:text-white transition-colors';         // Apply Light/Dark hover style
    closeBtn.setAttribute('aria-label', 'Close');                                                                                      // Accessibility label
    const closeIcon     = document.createElement('i');                                                                                 // Allocate close icon
    closeIcon.className = 'fas fa-times';                                                                                              // FontAwesome X icon
    closeBtn.appendChild(closeIcon);                                                                                                   // Nest icon inside button
    closeBtn.addEventListener('click', dismissToast);                                                                                  // Attach click dismissal

    toast.appendChild(iconWrap);                                                                                                       // Assemble toast children
    toast.appendChild(bodyWrap);
    toast.appendChild(closeBtn);
    container.appendChild(toast);                                                                                                      // Mount toast to container

    requestAnimationFrame(() => {                                                                                                      // Trigger CSS entry transition
        requestAnimationFrame(() => {
            toast.classList.remove('translate-x-full', 'opacity-0');                                                                   // Slide into view
        });
    });

    if (duration > 0) {                                                                                                                // Schedule auto-dismissal
        setTimeout(dismissToast, duration);                                                                                            // Dismiss after timeout
    }
};
