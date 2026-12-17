/*
CloudGenerator — CSV Contour Upload, Preview Charting, and Point Cloud Generation

Overview:
    Manages CSV boundary file uploads with real progress tracking, pipeline
    loading via query parameters, dynamic aspect-preserving Chart.js scatter
    visualizations, Regular/Natural cloud generation calls, and artifact downloads.

Public API:
    None (Event-driven DOM interactions and global button callbacks)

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

let currentFilename     = null;                                                                                                        // Active server CSV filename
let generatedCloudCsv   = null;                                                                                                        // Generated cloud CSV filename for handoff
let lastCsvText         = null;                                                                                                        // Cached CSV text for theme redraws
let uploadZone          = null;                                                                                                        // Dropzone element
let fileInput           = null;                                                                                                        // Hidden CSV input
let uploadContent       = null;                                                                                                        // Default dropzone prompt
let uploadIcon          = null;                                                                                                        // Dropzone icon
let uploadTitle         = null;                                                                                                        // Dropzone heading
let uploadSubtitle      = null;                                                                                                        // Dropzone subtitle
let dragCounter         = 0;                                                                                                           // Nested drag counter

const MAX_FILE_SIZE     = 16 * 1024 * 1024;                                                                                            // 16 MB upload limit matching backend

document.addEventListener('DOMContentLoaded', () => {                                                                                    // Initialize CloudGenerator page
    const i18nEl = document.getElementById('i18n-data');                                                                               // Load localized JSON strings
    if (i18nEl) {
        try {
            window.I18N = JSON.parse(i18nEl.textContent);
        } catch (e) {
            console.error('Error parsing I18N data:', e);
        }
    }

    setupDragAndDrop();                                                                                                                // Configure CSV dropzone
    setupPipelineHandoffButtons();                                                                                                     // Wire CloudViewer and Neighbors links
    checkQueryAutoload();                                                                                                              // Auto-load ?csv=... from ContourCreator

    window.addEventListener('themechange', () => {                                                                                     // Refresh Chart.js colors on theme switch
        if (lastCsvText) createCSVVisualization(lastCsvText);
    });
});

function setupPipelineHandoffButtons() {
    const viewCloudBtn     = document.getElementById('viewCloudBtn');                                                                  // Locate Inspect in CloudViewer button
    const viewNeighborsBtn = document.getElementById('viewNeighborsBtn');                                                              // Locate Continue to Neighbors button

    if (viewCloudBtn) {
        viewCloudBtn.addEventListener('click', () => {
            const base = viewCloudBtn.getAttribute('data-base-url') || `${BASE_URL}/viewer`;
            const target = generatedCloudCsv ? `${base}?csv=${encodeURIComponent(generatedCloudCsv)}` : base;
            window.location.href = target;
        });
    }

    if (viewNeighborsBtn) {
        viewNeighborsBtn.addEventListener('click', () => {
            const base = viewNeighborsBtn.getAttribute('data-base-url') || `${BASE_URL}/neighbors`;
            const target = generatedCloudCsv ? `${base}?csv=${encodeURIComponent(generatedCloudCsv)}` : base;
            window.location.href = target;
        });
    }
}

function checkQueryAutoload() {
    const params   = new URLSearchParams(window.location.search);                                                                      // Inspect query string
    const csvParam = params.get('csv');                                                                                                // Check ?csv= parameter
    if (!csvParam) return;                                                                                                             // Skip when visiting directly

    if (window.showGlobalLoading) {
        window.showGlobalLoading(window.I18N.loadingFromPipeline || 'Loading contour dataset...');
    }

    fetch(`${BASE_URL}/load_existing_csv`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ filename: csvParam }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            if (data.success) {
                currentFilename = data.filename;
                displayFileInfo(data);
                showFileOptions();
                showAlert(window.I18N.csvUploadedSuccessfully || 'CSV uploaded successfully', 'success');
            } else {
                showAlert(data.error || 'Could not load CSV file', 'error');
            }
        })
        .catch((error) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            showAlert((window.I18N.errorUploadingFile || 'Error uploading file:') + ' ' + error.message, 'error');
        });
}

function setupDragAndDrop() {
    uploadZone     = document.getElementById('uploadZone');                                                                            // Locate dropzone
    fileInput      = document.getElementById('csvFileInput');                                                                          // Locate file input
    uploadContent  = document.getElementById('uploadContent');                                                                         // Locate prompt wrapper
    uploadIcon     = document.getElementById('uploadIcon');                                                                            // Locate icon
    uploadTitle    = document.getElementById('uploadTitle');                                                                           // Locate heading
    uploadSubtitle = document.getElementById('uploadSubtitle');                                                                        // Locate subtitle

    if (!uploadZone || !fileInput) return;                                                                                             // Guard missing elements

    uploadZone.addEventListener('dragenter', handleDragEnter);
    uploadZone.addEventListener('dragover', handleDragOver);
    uploadZone.addEventListener('dragleave', handleDragLeave);
    uploadZone.addEventListener('drop', handleDrop);

    uploadZone.addEventListener('click', (e) => {
        if (e.target.closest('button')) return;                                                                                        // Ignore inner retry button clicks
        if (!uploadZone.classList.contains('uploading')) fileInput.click();
    });

    fileInput.addEventListener('change', handleFileSelect);
    document.addEventListener('dragover', (e) => e.preventDefault());
    document.addEventListener('drop', (e) => e.preventDefault());
}

function handleDragEnter(e) {
    e.preventDefault();
    dragCounter++;
    if (dragCounter === 1) {
        uploadZone.classList.add('drag-over');
        updateUploadContent('drag-over');
    }
}

function handleDragOver(e) {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'copy';
}

function handleDragLeave(e) {
    e.preventDefault();
    dragCounter--;
    if (dragCounter === 0) {
        uploadZone.classList.remove('drag-over');
        updateUploadContent('default');
    }
}

function handleDrop(e) {
    e.preventDefault();
    dragCounter = 0;
    uploadZone.classList.remove('drag-over');
    const files = e.dataTransfer.files;
    if (files.length > 0) processFile(files[0]);
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) processFile(files[0]);
}

function processFile(file) {
    if (!file.name.toLowerCase().endsWith('.csv')) {                                                                                   // Enforce .csv extension
        showLocalUploadError(
            window.I18N.uploadError || 'Upload Error',
            window.I18N.invalidFileType || 'Invalid file type. Please select a CSV file.'
        );
        return;
    }

    if (file.size > MAX_FILE_SIZE) {                                                                                                   // Enforce 16 MB ceiling
        showLocalUploadError(
            window.I18N.fileTooLargeTitle || 'File too large',
            (window.I18N.fileTooLarge || 'File must be smaller than {size}.').replace('{size}', Utils.formatFileSize(MAX_FILE_SIZE))
        );
        return;
    }

    uploadCSV(file);                                                                                                                   // Upload immediately with live progress
}

function updateUploadContent(state) {
    if (!uploadTitle || !uploadSubtitle) return;
    if (state === 'drag-over') {
        uploadTitle.textContent    = window.I18N.dropFileHere || 'Drop your CSV file here';
        uploadSubtitle.textContent = window.I18N.processImmediately || 'We will process your file immediately';
    } else {
        uploadTitle.textContent    = window.I18N.dropCsvHere || 'Drop your CSV file here';
        uploadSubtitle.textContent = window.I18N.clickToBrowse || 'or click to browse files';
    }
}

function setProgressRing(pct) {
    const progressText   = document.getElementById('progressText');
    const progressCircle = document.querySelector('.progress-ring-circle');
    if (progressText) progressText.textContent = `${Math.round(pct)}%`;
    if (progressCircle) {
        const circumference                   = 2 * Math.PI * 36;
        progressCircle.style.strokeDashoffset = circumference - (pct / 100) * circumference;
    }
}

function showUploadProgress(file) {
    uploadZone.classList.add('uploading');
    uploadZone.classList.remove('success', 'error');

    const contentEl  = document.getElementById('uploadContent');
    const progressEl = document.getElementById('uploadProgress');
    const successEl  = document.getElementById('uploadSuccess');
    const errorEl    = document.getElementById('uploadError');
    const msgEl      = document.getElementById('progressMessage');

    if (contentEl) contentEl.classList.add('hidden');
    if (successEl) { successEl.classList.add('hidden'); successEl.classList.remove('flex'); }
    if (errorEl) { errorEl.classList.add('hidden'); errorEl.classList.remove('flex'); }
    if (progressEl) { progressEl.classList.remove('hidden'); progressEl.classList.add('flex'); }

    setProgressRing(0);
    if (msgEl) {
        msgEl.textContent = (window.I18N.uploadingFile || 'Uploading {filename}...').replace('{filename}', file.name);
    }
}

function showUploadSuccess(file) {
    uploadZone.classList.remove('uploading', 'error');
    uploadZone.classList.add('success');

    const progressEl = document.getElementById('uploadProgress');
    const successEl  = document.getElementById('uploadSuccess');
    const fileNameEl = document.getElementById('uploadedFileName');

    if (progressEl) { progressEl.classList.add('hidden'); progressEl.classList.remove('flex'); }
    if (successEl) { successEl.classList.remove('hidden'); successEl.classList.add('flex'); }
    if (fileNameEl) fileNameEl.textContent = file.name;
}

function resetUpload() {
    if (uploadZone) uploadZone.classList.remove('uploading', 'success', 'error', 'drag-over');

    const contentEl  = document.getElementById('uploadContent');
    const progressEl = document.getElementById('uploadProgress');
    const successEl  = document.getElementById('uploadSuccess');
    const errorEl    = document.getElementById('uploadError');

    if (progressEl) { progressEl.classList.remove('flex'); progressEl.classList.add('hidden'); }
    if (successEl) { successEl.classList.remove('flex'); successEl.classList.add('hidden'); }
    if (errorEl) { errorEl.classList.remove('flex'); errorEl.classList.add('hidden'); }
    if (contentEl) contentEl.classList.remove('hidden');

    updateUploadContent('default');
    if (fileInput) fileInput.value = '';
    dragCounter = 0;
}

function clearUpload() {
    resetUpload();

    const uploadContainer = document.getElementById('uploadSectionContainer');
    if (uploadContainer) {
        uploadContainer.classList.remove('hidden');
        uploadContainer.style.display = '';
    }

    const cloudSection = document.getElementById('cloudSection');
    if (cloudSection) {
        cloudSection.classList.add('hidden');
        cloudSection.classList.remove('animate-[fade-in-up_1s_ease-out_forwards]');
    }

    const configPanel = document.getElementById('configPanel');
    if (configPanel) configPanel.classList.add('opacity-50', 'pointer-events-none');

    const genPanel = document.getElementById('generationPanel');
    if (genPanel) genPanel.classList.add('opacity-50', 'pointer-events-none');

    const genBtn = document.getElementById('generateBtn');
    if (genBtn) {
        genBtn.disabled  = true;
        genBtn.innerHTML = `<i class="fas fa-magic mr-2"></i> ${Utils.escapeHtml(window.I18N.generatePointCloud || 'Generate Point Cloud')}`;
    }

    const outputLinks = document.getElementById('outputLinks');
    if (outputLinks) outputLinks.classList.add('hidden');

    const fileNameDisplay = document.getElementById('fileNameDisplay');
    if (fileNameDisplay) fileNameDisplay.textContent = '';

    currentFilename   = null;
    generatedCloudCsv = null;
    lastCsvText       = null;
}

/*
uploadCSV
Upload the selected CSV file to /upload_csv using real XHR progress tracking.

Input:
    file        File            Optional File object (defaults to #csvFileInput).

Output:
    None
*/
async function uploadCSV(file) {
    const targetFile = file || (fileInput && fileInput.files[0]);
    if (!targetFile) {
        showAlert(window.I18N.pleaseSelectFile || 'Please select a CSV file', 'error');
        return;
    }

    showUploadProgress(targetFile);

    const formData = new FormData();
    formData.append('file', targetFile);

    try {
        const data = await Utils.uploadWithProgress(`${BASE_URL}/upload_csv`, formData, setProgressRing);
        if (data.success) {
            currentFilename   = data.filename;
            generatedCloudCsv = null;
            showUploadSuccess(targetFile);
            displayFileInfo(data);
            showFileOptions();
            showAlert(window.I18N.csvUploadedSuccessfully || 'CSV uploaded successfully', 'success');
        } else {
            showAlert(data.error || 'Upload failed', 'error');
            showLocalUploadError(window.I18N.uploadError || 'Upload Error', data.error || 'Upload failed');
        }
    } catch (error) {
        showAlert((window.I18N.errorUploadingFile || 'Error uploading file:') + ' ' + error.message, 'error');
        showLocalUploadError(window.I18N.uploadError || 'Upload Error', error.message);
    }
}

function displayFileInfo(data) {
    const totalPointsEl   = document.getElementById('totalPoints');
    const totalRegionsEl  = document.getElementById('totalRegions');
    const fileNameDisplay = document.getElementById('fileNameDisplay');

    if (totalPointsEl) totalPointsEl.textContent = Number(data.total_points || 0).toLocaleString();
    if (totalRegionsEl) totalRegionsEl.textContent = data.regions || 1;
    if (fileNameDisplay && data.filename) fileNameDisplay.textContent = data.filename;

    fetch(data.url)
        .then((response) => {
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return response.text();
        })
        .then((csvText) => {
            lastCsvText = csvText;
            createCSVVisualization(csvText);
        })
        .catch((error) => {
            console.error('Could not load CSV file for visualization:', error);
        });
}

/*
createCSVVisualization
Parse a 2-, 3-, or 4-column CSV dynamically and plot it with equal-aspect bounds.

Input:
    csvText     string          Raw CSV content to parse and chart.

Output:
    None
*/
function createCSVVisualization(csvText) {
    const lines = csvText.trim().split(/\r?\n/);                                                                                       // Split lines handling CRLF and LF
    if (lines.length < 2) return;                                                                                                      // Require header plus at least one row

    const headers  = lines[0].split(',').map((h) => h.trim().toLowerCase());                                                           // Parse normalized column names
    const xIdx     = headers.indexOf('x');                                                                                             // Locate X column
    const yIdx     = headers.indexOf('y');                                                                                             // Locate Y column
    const regIdx   = headers.indexOf('region');                                                                                        // Locate optional region column
    if (xIdx === -1 || yIdx === -1) return;                                                                                            // Abort if coordinate columns missing

    const datasets = {};
    const colors   = [
        '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
        '#9966FF', '#FF9F40', '#10B981', '#EC4899',
    ];
    const regPrefix = window.I18N.regionPrefix || 'Region';

    for (let index = 1; index < lines.length; index++) {
        const line = lines[index].trim();
        if (!line) continue;

        const parts = line.split(',');
        const x     = parseFloat(parts[xIdx]);
        const y     = parseFloat(parts[yIdx]);
        const reg   = (regIdx !== -1 && parts[regIdx] !== undefined && parts[regIdx].trim() !== '') ? parts[regIdx].trim() : '1';

        if (!isNaN(x) && !isNaN(y) && isFinite(x) && isFinite(y)) {
            if (!datasets[reg]) {
                const colorIndex = Object.keys(datasets).length % colors.length;
                const parsedNum  = parseFloat(reg);
                const regLabel   = isNaN(parsedNum) ? `${regPrefix} ${reg}` : `${regPrefix} ${Math.floor(parsedNum)}`;
                datasets[reg]    = {
                    label:           regLabel,
                    data:            [],
                    backgroundColor: colors[colorIndex],
                    borderColor:     colors[colorIndex],
                    pointRadius:     2,
                    pointHoverRadius: 4,
                    pointStyle:      'circle',
                    borderWidth:     0,
                };
            }
            datasets[reg].data.push({ x, y });
        }
    }

    const canvasElement = document.getElementById('previewChart');
    if (!canvasElement) return;

    const ctx = canvasElement.getContext('2d');
    if (window.csvChart && typeof window.csvChart.destroy === 'function') {
        window.csvChart.destroy();
    }

    const datasetsArray = Object.values(datasets);
    if (datasetsArray.length === 0) {
        canvasElement.style.display = 'none';
        return;
    }

    // Compute dynamic square bounding box preserving 1:1 geometric aspect ratio
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    datasetsArray.forEach((dataset) => {
        dataset.data.forEach((point) => {
            if (point.x < minX) minX = point.x;
            if (point.x > maxX) maxX = point.x;
            if (point.y < minY) minY = point.y;
            if (point.y > maxY) maxY = point.y;
        });
    });

    const cx       = (minX + maxX) * 0.5;                                                                                              // Domain center X
    const cy       = (minY + maxY) * 0.5;                                                                                              // Domain center Y
    const halfSpan = Math.max(maxX - minX, maxY - minY, 1e-4) * 0.55;                                                                  // Half-width with 10% margin

    const isDark    = document.documentElement.classList.contains('dark');                                                             // Match active theme
    const gridColor = isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.08)';
    const tickColor = isDark ? '#9ca3af' : '#4b5563';

    canvasElement.style.display = 'block';

    try {
        if (typeof Chart === 'undefined') throw new Error('Chart.js is not available');

        window.csvChart = new Chart(ctx, {
            type: 'scatter',
            data: { datasets: datasetsArray },
            options: {
                responsive:          true,
                maintainAspectRatio: true,
                aspectRatio:         1,
                plugins: {
                    title:  { display: false },
                    legend: {
                        display:  true,
                        position: 'top',
                        labels:   { color: tickColor },
                    },
                },
                scales: {
                    x: {
                        type:     'linear',
                        position: 'bottom',
                        min:      cx - halfSpan,
                        max:      cx + halfSpan,
                        grid:     { color: gridColor },
                        ticks:    { color: tickColor },
                    },
                    y: {
                        min:   cy - halfSpan,
                        max:   cy + halfSpan,
                        grid:  { color: gridColor },
                        ticks: { color: tickColor },
                    },
                },
                interaction: {
                    intersect: false,
                    mode:      'point',
                },
            },
        });
    } catch (error) {
        console.error('Error creating chart:', error);
        canvasElement.style.display = 'none';
    }
}

function showFileOptions() {
    const uploadContainer = document.getElementById('uploadSectionContainer');
    if (uploadContainer) uploadContainer.classList.add('hidden');

    const cloudSection = document.getElementById('cloudSection');
    if (cloudSection) {
        cloudSection.classList.remove('hidden');
        cloudSection.classList.add('animate-[fade-in-up_1s_ease-out_forwards]');
    }

    const configPanel = document.getElementById('configPanel');
    if (configPanel) configPanel.classList.remove('opacity-50', 'pointer-events-none');

    const genPanel = document.getElementById('generationPanel');
    if (genPanel) genPanel.classList.remove('opacity-50', 'pointer-events-none');

    const genBtn = document.getElementById('generateBtn');
    if (genBtn) genBtn.disabled = false;
}

/*
generateCloud
Dispatch cloud generation request to Regular or Natural endpoint and display results.

Input:
    None

Output:
    None
*/
function generateCloud() {
    if (!currentFilename) {
        showAlert(window.I18N.pleaseSelectFile || 'Please select a CSV file', 'error');
        return;
    }

    const regionesInside    = document.getElementById('regionesInsideOption').checked;
    const methodRadio       = document.querySelector('input[name="generationMethodOption"]:checked');
    const generationMethod  = methodRadio ? methodRadio.value : 'regular';
    const densityMultiplier = document.getElementById('densityMultiplierOption')
        ? parseFloat(document.getElementById('densityMultiplierOption').value)
        : 1.0;

    const genBtn     = document.getElementById('generateBtn');
    const genText    = window.I18N.generatingCloud || 'Generating Cloud...';
    const resetLabel = window.I18N.generatePointCloud || 'Generate Point Cloud';

    if (genBtn) {
        genBtn.disabled  = true;
        genBtn.innerHTML = `<i class="fas fa-spinner fa-spin mr-2"></i> ${Utils.escapeHtml(genText)}`;
    }
    if (window.showGlobalLoading) window.showGlobalLoading(genText);

    const endpoint = generationMethod === 'natural'
        ? `${BASE_URL}/generate_cloud_natural`
        : `${BASE_URL}/generate_cloud`;

    fetch(endpoint, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
            csv_filename:       currentFilename,
            regiones_inside:    regionesInside,
            density_multiplier: densityMultiplier,
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.success) {
                displayResults(data);
                showAlert(data.message || 'Point cloud generated successfully', 'success');
            } else {
                showAlert(data.error || window.I18N.errorGeneratingCloud || 'Error generating point cloud', 'error');
            }
        })
        .catch((error) => {
            showAlert(`${window.I18N.errorGeneratingCloud || 'Error generating point cloud'}: ${error.message}`, 'error');
        })
        .finally(() => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            if (genBtn) {
                genBtn.disabled  = false;
                genBtn.innerHTML = `<i class="fas fa-magic mr-2"></i> ${Utils.escapeHtml(resetLabel)}`;
            }
        });
}

function displayResults(data) {
    updateResultsStatistics(data);

    const resultsContent = document.getElementById('downloadButtonsGrid');
    const files          = Array.isArray(data.files) ? data.files : [];
    const csvFiles       = files.filter((file) => file.endsWith('.csv'));
    const pngFiles       = files.filter((file) => file.endsWith('.png'));
    const svgFiles       = files.filter((file) => file.endsWith('.svg'));

    generatedCloudCsv = data.csv_filename || csvFiles[0] || null;

    if (generatedCloudCsv) {                                                                                                           // Fetch generated CSV once to update chart
        fetch(`${BASE_URL}/download/${encodeURIComponent(generatedCloudCsv)}`)
            .then((response) => response.text())
            .then((csvText) => {
                lastCsvText = csvText;
                createCSVVisualization(csvText);
            })
            .catch((error) => {
                console.error('Could not load generated CSV for visualization:', error);
            });
    }

    const csvLabel = Utils.escapeHtml(window.I18N.csvData || 'CSV Data');
    const pngLabel = Utils.escapeHtml(window.I18N.pngImage || 'PNG Image');
    const svgLabel = Utils.escapeHtml(window.I18N.svgVector || 'SVG Vector');

    let html = '';
    if (files.length > 0) {
        const buildCard = (file, iconClass, titleText) => {
            const safeFile = Utils.escapeHtml(file);
            const url      = `${BASE_URL}/download/${encodeURIComponent(file)}`;
            return `<a href="${url}" download="${safeFile}" class="group inline-flex items-center justify-between gap-2 rounded-xl bg-white dark:bg-white/5 border border-black/10 dark:border-white/10 px-4 py-3 text-sm font-medium text-black dark:text-white hover:bg-gray-50 dark:hover:bg-white/10 transition-colors shadow-sm dark:shadow-none">
                <div class="flex items-center gap-3 min-w-0">
                    <i class="${iconClass} text-lg shrink-0"></i>
                    <div class="flex flex-col text-left min-w-0">
                        <span>${titleText}</span>
                        <span class="text-xs text-gray-500 dark:text-gray-400 truncate max-w-[160px]" title="${safeFile}">${safeFile}</span>
                    </div>
                </div>
                <i class="fas fa-download text-gray-400 group-hover:text-black dark:group-hover:text-white transition-colors shrink-0"></i>
            </a>`;
        };

        html += '<div class="grid grid-cols-1 gap-3">';
        csvFiles.forEach((f) => { html += buildCard(f, 'fas fa-file-csv text-blue-600 dark:text-blue-400', csvLabel); });
        pngFiles.forEach((f) => { html += buildCard(f, 'fas fa-image text-purple-600 dark:text-purple-400', pngLabel); });
        svgFiles.forEach((f) => { html += buildCard(f, 'fas fa-vector-square text-teal-600 dark:text-teal-400', svgLabel); });
        html += '</div>';
    }

    if (resultsContent) resultsContent.innerHTML = html;
    const outputLinks = document.getElementById('outputLinks');
    if (outputLinks) outputLinks.classList.remove('hidden');
}

function updateResultsStatistics(data) {
    const totalPointsEl  = document.getElementById('totalPoints');
    const totalRegionsEl = document.getElementById('totalRegions');

    if (totalPointsEl && typeof data.total_nodes === 'number') {                                                                       // Use backend total_nodes directly
        totalPointsEl.textContent = data.total_nodes.toLocaleString();
        totalPointsEl.classList.add('text-green-600', 'dark:text-green-400', 'transition-colors', 'duration-500');
        setTimeout(() => totalPointsEl.classList.remove('text-green-600', 'dark:text-green-400'), 2000);
    }
    if (totalRegionsEl && typeof data.regions_generated === 'number' && data.regions_generated > 0) {
        totalRegionsEl.textContent = data.regions_generated;
    }
}

function showAlert(message, type) {
    if (typeof window.showToast === 'function') {
        const i18n  = window.I18N || {};
        const title = type === 'success'
            ? (i18n.successTitle || 'Success')
            : (type === 'error' ? (i18n.errorTitle || 'Error') : (i18n.notificationTitle || 'Notification'));
        window.showToast(title, message, type);
    } else {
        console.log(`[${type}] ${message}`);
    }
}

function copyToClipboard(text, btn) {
    if (navigator.clipboard && navigator.clipboard.writeText) {                                                                        // Prefer modern async Clipboard API
        navigator.clipboard.writeText(text)
            .then(() => showCopyFeedback(btn))
            .catch(() => fallbackCopyText(text, btn));
    } else {
        fallbackCopyText(text, btn);
    }
}

function fallbackCopyText(text, btn) {
    const tempTextArea          = document.createElement('textarea');
    tempTextArea.value          = text;
    tempTextArea.style.position = 'fixed';
    tempTextArea.style.left     = '-999999px';
    document.body.appendChild(tempTextArea);
    try {
        tempTextArea.focus();
        tempTextArea.select();
        document.execCommand('copy');
        showCopyFeedback(btn);
    } catch (err) {
        console.error('Error copying to clipboard:', err);
    } finally {
        document.body.removeChild(tempTextArea);
    }
}

function showCopyFeedback(btn) {
    showAlert(window.I18N.copiedToClipboard || 'Copied to clipboard', 'info');
    if (!btn) return;
    const icon = btn.querySelector('i');
    if (!icon) return;
    const originalClass = icon.className;
    icon.className      = 'fas fa-check text-teal-600 dark:text-teal-400';
    setTimeout(() => { icon.className = originalClass; }, 2000);
}

function downloadChart() {
    if (!window.csvChart) {
        showAlert(window.I18N.couldNotLoadChart || 'Could not load chart visualization', 'error');
        return;
    }

    try {
        const canvas = document.getElementById('previewChart');
        if (!canvas) throw new Error('Canvas element not found');

        const now       = new Date();
        const timestamp = now.getFullYear().toString()
            + (now.getMonth() + 1).toString().padStart(2, '0')
            + now.getDate().toString().padStart(2, '0') + '_'
            + now.getHours().toString().padStart(2, '0')
            + now.getMinutes().toString().padStart(2, '0')
            + now.getSeconds().toString().padStart(2, '0');

        const link    = document.createElement('a');
        link.download = `data_points_visualization_${timestamp}.png`;
        link.href     = canvas.toDataURL('image/png');
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        showAlert(window.I18N.chartDownloadedSuccessfully || 'Chart downloaded successfully', 'success');
    } catch (error) {
        console.error('Error downloading chart:', error);
        showAlert(window.I18N.errorDownloadingChart || 'Error downloading chart', 'error');
    }
}

function showLocalUploadError(title, message) {
    if (uploadZone) {
        uploadZone.classList.remove('uploading', 'success');
        uploadZone.classList.add('error');
    }
    const contentEl  = document.getElementById('uploadContent');
    const progressEl = document.getElementById('uploadProgress');
    const successEl  = document.getElementById('uploadSuccess');
    const errDiv     = document.getElementById('uploadError');
    const errMsg     = document.getElementById('errorMessage');

    if (contentEl) contentEl.classList.add('hidden');
    if (progressEl) { progressEl.classList.remove('flex'); progressEl.classList.add('hidden'); }
    if (successEl) { successEl.classList.remove('flex'); successEl.classList.add('hidden'); }
    if (errDiv) {
        errDiv.classList.remove('hidden');
        errDiv.classList.add('flex');
        const heading = errDiv.querySelector('h3, h4');
        if (heading) heading.textContent = title;
    }
    if (errMsg) errMsg.textContent = message;
}
