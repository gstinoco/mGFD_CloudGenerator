/*
Utils — Shared Frontend Utility Functions

Overview:
    Provides byte formatting, HTML escaping, real XMLHttpRequest upload progress
    tracking, standardized upload error rendering, and global loading overlay control.

Public API:
    Utils.REGION_COLORS
    Utils.getRegionColor
    Utils.escapeHtml
    Utils.formatFileSize
    Utils.uploadWithProgress
    Utils.showUploadError
    window.showGlobalLoading
    window.hideGlobalLoading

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

const Utils = {
    REGION_COLORS: [                                                                                                                     // Categorical region color palette
        '#3399FF', '#22C55E', '#F59E0B', '#A855F7',
        '#EC4899', '#06B6D4', '#64748B', '#F97316',
        '#6366F1', '#EAB308',
    ],

    /*
    getRegionColor
    Resolve a deterministic categorical hex color for a numeric or string region identifier.

    Input:
        regionId     number|string   Region identifier assigned to a node.

    Output:
        hexColor     string          Categorical hex color from Utils.REGION_COLORS.
    */
    getRegionColor: function (regionId) {
        const palette   = Utils.REGION_COLORS;                                                                                         // Shared categorical palette
        const rawRegion = parseInt(regionId, 10);                                                                                      // Attempt integer parse
        if (!isNaN(rawRegion)) {                                                                                                       // Index numeric regions cyclically
            return palette[Math.abs(rawRegion - 1) % palette.length];                                                                  // Wrap around palette length
        }
        const str = String(regionId ?? '1');                                                                                           // Coerce string identifier
        let hash  = 0;                                                                                                                 // Initialize deterministic hash
        for (let i = 0; i < str.length; i++) {                                                                                         // Accumulate character codes
            hash = ((hash << 5) - hash) + str.charCodeAt(i);                                                                           // Mix character bits
            hash |= 0;                                                                                                                 // Force 32-bit signed integer
        }
        return palette[Math.abs(hash) % palette.length];                                                                               // Map hash to palette entry
    },

    /*
    escapeHtml
    Escape special HTML characters before interpolating untrusted strings.

    Input:
        str          string          Raw string to escape.

    Output:
        escaped      string          HTML-safe escaped string.
    */
    escapeHtml: function (str) {
        return String(str ?? '')
            .replace(/&/g, '&amp;')                                                                                                    // Escape ampersands
            .replace(/</g, '&lt;')                                                                                                     // Escape less-than signs
            .replace(/>/g, '&gt;')                                                                                                     // Escape greater-than signs
            .replace(/"/g, '&quot;')                                                                                                   // Escape double quotes
            .replace(/'/g, '&#39;');                                                                                                   // Escape single quotes
    },

    /*
    formatFileSize
    Format a byte count into a human-readable string (Bytes, KB, MB, GB, TB).

    Input:
        bytes        number          File size in bytes.

    Output:
        formatted    string          Formatted file size with unit.
    */
    formatFileSize: function (bytes) {
        if (!bytes || bytes <= 0) return '0 Bytes';                                                                                    // Guard zero or invalid size
        const k     = 1024;                                                                                                            // Binary unit base
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];                                                                               // Unit labels
        const i     = Math.min(sizes.length - 1, Math.floor(Math.log(bytes) / Math.log(k)));                                           // Compute unit exponent safely
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];                                                       // Return rounded label
    },

    /*
    uploadWithProgress
    Upload FormData via XMLHttpRequest and report real upload progress (0..100).

    Input:
        url          string          Target upload endpoint URL.
        formData     FormData        Multipart payload to transmit.
        onProgress   function        Optional callback receiving integer percentage (0..100).

    Output:
        promise      Promise         Resolves with parsed JSON response or rejects on error.
    */
    uploadWithProgress: function (url, formData, onProgress) {
        return new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();                                                                                          // Allocate XHR for upload progress events
            xhr.open('POST', url, true);                                                                                               // Configure asynchronous POST

            xhr.upload.addEventListener('progress', (event) => {                                                                       // Track real bytes transmitted
                if (event.lengthComputable && typeof onProgress === 'function') {                                                      // Ensure total size is known
                    const pct = Math.min(100, Math.round((event.loaded / event.total) * 100));                                         // Compute percentage
                    onProgress(pct);                                                                                                   // Notify UI caller
                }
            });

            xhr.addEventListener('load', () => {                                                                                       // Parse server response on completion
                if (typeof onProgress === 'function') onProgress(100);                                                                 // Ensure progress hits 100%
                let payload = null;                                                                                                    // Parsed JSON response container
                try {                                                                                                                  // Parse JSON body safely
                    payload = JSON.parse(xhr.responseText);                                                                            // Decode response JSON
                } catch (e) {                                                                                                          // Handle non-JSON responses
                    reject(new Error(`Server returned status ${xhr.status}`));                                                         // Reject with HTTP status
                    return;
                }
                if (xhr.status >= 200 && xhr.status < 300) {                                                                           // Resolve HTTP 2xx responses
                    resolve(payload);                                                                                                  // Return parsed payload
                } else {                                                                                                               // Surface backend error message on 4xx/5xx
                    reject(new Error(payload.error || `Server returned status ${xhr.status}`));                                        // Reject with server error
                }
            });

            xhr.addEventListener('error', () => {                                                                                      // Handle transport-level failures
                reject(new Error('Network error during file upload.'));                                                                // Reject with network error
            });

            xhr.addEventListener('abort', () => {                                                                                      // Handle cancelled requests
                reject(new Error('Upload was cancelled.'));                                                                            // Reject with abort error
            });

            xhr.send(formData);                                                                                                        // Transmit multipart request
        });
    },

    /*
    showUploadError
    Display an upload error state cleanly inside a dropzone using safe DOM updates.

    Input:
        zone         HTMLElement     Upload dropzone container element.
        content      HTMLElement     Fallback content container when #uploadError is absent.
        title        string          Error heading text.
        message      string          Detailed error description.
        resetFn      string          Global reset function name (default 'resetUpload').

    Output:
        None
    */
    showUploadError: function (zone, content, title, message, resetFn = 'resetUpload') {
        if (!zone) return;                                                                                                             // Guard missing dropzone element

        zone.classList.remove('uploading', 'success');                                                                                 // Clear prior status classes
        zone.classList.add('error');                                                                                                   // Mark dropzone in error state

        const uploadContent  = document.getElementById('uploadContent');                                                               // Locate default dropzone prompt
        const uploadProgress = document.getElementById('uploadProgress');                                                              // Locate progress container
        const uploadSuccess  = document.getElementById('uploadSuccess');                                                               // Locate success container
        const uploadError    = document.getElementById('uploadError');                                                                 // Locate dedicated error container

        if (uploadError) {                                                                                                             // Prefer dedicated Tailwind error block
            if (uploadContent) uploadContent.classList.add('hidden');                                                                  // Hide default prompt
            if (uploadProgress) {                                                                                                      // Hide progress indicator
                uploadProgress.classList.remove('flex');
                uploadProgress.classList.add('hidden');
            }
            if (uploadSuccess) {                                                                                                       // Hide success indicator
                uploadSuccess.classList.remove('flex');
                uploadSuccess.classList.add('hidden');
            }
            uploadError.classList.remove('hidden');                                                                                    // Reveal error panel
            uploadError.classList.add('flex', 'flex-col', 'items-center', 'justify-center');                                           // Restore centered flex layout

            const heading = uploadError.querySelector('h3, h4');                                                                       // Locate heading element
            const msgEl   = document.getElementById('errorMessage');                                                                   // Locate message paragraph
            if (heading) heading.textContent = String(title || 'Error');                                                               // Assign safe text
            if (msgEl) msgEl.textContent = String(message || '');                                                                      // Assign safe text
            return;
        }

        if (!content) return;                                                                                                          // Fallback when dedicated error block missing
        content.textContent = '';                                                                                                      // Clear content safely

        const wrap     = document.createElement('div');                                                                                // Build safe Tailwind fallback block
        wrap.className = 'py-8 text-center flex flex-col items-center justify-center';                                                 // Apply layout styles

        const h4       = document.createElement('h4');                                                                                 // Allocate heading
        h4.className   = 'text-lg font-bold text-black dark:text-white mb-2';                                                          // Apply theme colors
        h4.textContent = String(title || 'Error');                                                                                     // Set safe text

        const p       = document.createElement('p');                                                                                   // Allocate message
        p.className   = 'text-red-600 dark:text-red-400 mb-4';                                                                         // Apply theme colors
        p.textContent = String(message || '');                                                                                         // Set safe text

        const btn     = document.createElement('button');                                                                              // Allocate retry button
        btn.type      = 'button';                                                                                                      // Prevent form submit
        btn.className = 'px-4 py-2 rounded-lg bg-black/5 dark:bg-white/10 text-black dark:text-white text-sm';                         // Apply button styles
        btn.textContent = 'Try Again';                                                                                                 // Set label
        btn.addEventListener('click', (e) => {                                                                                         // Trigger reset handler
            e.stopPropagation();                                                                                                       // Prevent dropzone click reopening dialog
            if (typeof window[resetFn] === 'function') window[resetFn]();                                                              // Invoke global reset helper
        });

        wrap.appendChild(h4);                                                                                                          // Assemble fallback DOM
        wrap.appendChild(p);
        wrap.appendChild(btn);
        content.appendChild(wrap);                                                                                                     // Mount into container
    },
};

/*
showGlobalLoading
Display the shared global loading overlay with an optional status message.

Input:
    text         string          Optional status text shown beneath the spinner.

Output:
    None
*/
window.showGlobalLoading = function (text) {
    const loader = document.getElementById('global-loader');                                                                           // Locate overlay container
    const textEl = document.getElementById('global-loader-text');                                                                      // Locate label node
    if (loader) {                                                                                                                      // Toggle visibility when present
        if (textEl && text) textEl.textContent = text;                                                                                 // Update status text
        loader.classList.remove('hidden');                                                                                             // Reveal overlay
        loader.classList.add('flex');                                                                                                  // Center overlay content
    }
};

/*
hideGlobalLoading
Hide the shared global loading overlay.

Input:
    None

Output:
    None
*/
window.hideGlobalLoading = function () {
    const loader = document.getElementById('global-loader');                                                                           // Locate overlay container
    if (loader) {                                                                                                                      // Toggle visibility when present
        loader.classList.add('hidden');                                                                                                // Hide overlay
        loader.classList.remove('flex');                                                                                               // Remove flex display class
    }
};
