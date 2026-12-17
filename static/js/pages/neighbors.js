/*
NeighborsCalculator — Regional Nearest-Neighbor Computation and Connectivity Graph

Overview:
    Manages classified cloud CSV uploads with real progress tracking, query-param
    handoff loading, inline k-neighbor recalculation without re-uploading, interactive
    connectivity canvas rendering in Light/Dark modes, and CSV/PNG/SVG downloads.

Public API:
    None (Event-driven DOM interactions)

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

const canvasData = {                                                                                                                     // Interactive connectivity canvas state
    points:          [],
    neighbors:       [],
    regions:         [],
    classifications: [],
    scale:           1,
    offsetX:         0,
    offsetY:         0,
    minX:            0,
    maxX:            1,
    minY:            0,
    maxY:            1,
    hoverIdx:        -1,
    colorRegions:    true,
    isDragging:      false,
    lastMouseX:      0,
    lastMouseY:      0,
};

let uploadZone            = null;                                                                                                        // Dropzone container
let fileInput             = null;                                                                                                        // Hidden file input
let uploadContent         = null;                                                                                                        // Default prompt wrapper
let uploadTitle           = null;                                                                                                        // Prompt heading
let uploadSubtitle        = null;                                                                                                        // Prompt subtitle
let dragCounter           = 0;                                                                                                           // Nested drag balance counter
let currentFile           = null;                                                                                                        // Selected File object
let currentServerFilename = null;                                                                                                        // Server cloud CSV filename for recalculation
let currentSource         = 'output';                                                                                                    // File lookup scope ('output' or 'example')
let canvasInitialized     = false;                                                                                                       // Guard against duplicate listeners

const MAX_FILE_SIZE       = 16 * 1024 * 1024;                                                                                            // 16 MB upload limit matching backend

function formatSci(val) {
    if (val === 0) return '0.000';
    if (Math.abs(val) < 0.01 || Math.abs(val) >= 10000) return val.toExponential(3);
    return val.toFixed(4);
}

document.addEventListener('DOMContentLoaded', () => {                                                                                    // Boot NeighborsCalculator module
    const i18nEl = document.getElementById('i18n-data');
    if (i18nEl) {
        try {
            window.I18N = JSON.parse(i18nEl.textContent);
        } catch (e) {
            console.error('Error parsing I18N data:', e);
        }
    }

    setupDragAndDrop();

    const retryBtn       = document.getElementById('retryBtn');
    const btnNewFile     = document.getElementById('btnNewFile');
    const btnRecalculate = document.getElementById('btnRecalculate');
    if (retryBtn) retryBtn.addEventListener('click', (e) => { e.stopPropagation(); resetUpload(); });
    if (btnNewFile) btnNewFile.addEventListener('click', resetUpload);
    if (btnRecalculate) btnRecalculate.addEventListener('click', recalculateNeighbors);

    const toggleColorRegions = document.getElementById('toggleColorRegions');
    const colorModeBtn       = document.getElementById('colorModeBtn');
    if (toggleColorRegions) {                                                                                                          // Wire Colors toggle button
        toggleColorRegions.checked = canvasData.colorRegions;                                                                          // Sync initial checkbox state
        if (colorModeBtn) colorModeBtn.classList.toggle('active', canvasData.colorRegions);                                            // Sync initial button visual state
        toggleColorRegions.addEventListener('change', (e) => {
            canvasData.colorRegions = e.target.checked;                                                                                // Update canvas coloring mode
            if (colorModeBtn) colorModeBtn.classList.toggle('active', canvasData.colorRegions);                                        // Toggle active styling
            updateRegionLegend();                                                                                                      // Show or hide region color legend
            if (canvasData.points.length > 0) drawCanvas();                                                                            // Repaint connectivity graph
        });
    }

    window.addEventListener('themechange', () => {                                                                                     // Repaint canvas on Light/Dark switch
        if (canvasData.points.length > 0) drawCanvas();
    });

    checkQueryAutoload();                                                                                                              // Auto-calculate when arriving with ?csv=
});

function checkQueryAutoload() {
    const params       = new URLSearchParams(window.location.search);
    const exampleParam = params.get('example');
    const csvParam     = params.get('csv');
    const filename     = exampleParam || csvParam;
    if (!filename) return;

    currentSource         = exampleParam ? 'example' : 'output';
    currentServerFilename = filename;
    const nvecInput       = document.getElementById('numNeighbors');
    const nvec            = nvecInput ? parseInt(nvecInput.value, 10) || 9 : 9;
    runRecalculationRequest(filename, nvec, currentSource);
}

function setupDragAndDrop() {
    uploadZone     = document.getElementById('uploadZone');
    fileInput      = document.getElementById('csvFileInput');
    uploadContent  = document.getElementById('uploadContent');
    uploadTitle    = document.getElementById('uploadTitle');
    uploadSubtitle = document.getElementById('uploadSubtitle');

    if (!uploadZone || !fileInput) return;

    uploadZone.addEventListener('dragenter', handleDragEnter);
    uploadZone.addEventListener('dragover', handleDragOver);
    uploadZone.addEventListener('dragleave', handleDragLeave);
    uploadZone.addEventListener('drop', handleDrop);

    uploadZone.addEventListener('click', (e) => {
        if (e.target.closest('button')) return;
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

function updateUploadContent(state) {
    const title    = document.getElementById('uploadTitle');
    const subtitle = document.getElementById('uploadSubtitle');
    if (!title || !subtitle) return;

    const i18n = window.I18N || {};
    if (state === 'drag-over') {
        title.textContent    = i18n.dropCsvHereHover || 'Drop your CSV file here';
        subtitle.textContent = i18n.processFileImmediately || 'We will process your file immediately';
    } else {
        title.textContent    = i18n.dropCsvHere || 'Drop your CSV file here';
        subtitle.textContent = i18n.clickToBrowse || 'or click to browse files';
    }
}

function processFile(file) {
    const i18n = window.I18N || {};
    if (!file.name.toLowerCase().endsWith('.csv')) {
        Utils.showUploadError(
            uploadZone,
            uploadContent,
            i18n.invalidFile || 'Invalid File',
            i18n.selectCsvFile || 'Please select a CSV file.'
        );
        return;
    }

    if (file.size > MAX_FILE_SIZE) {
        const msg = (i18n.fileMustBeSmallerTemplate || 'File must be smaller than {size}.')
            .replace('{size}', Utils.formatFileSize(MAX_FILE_SIZE));
        Utils.showUploadError(uploadZone, uploadContent, i18n.fileTooLarge || 'File too large', msg);
        return;
    }

    currentFile = file;
    calculateNeighbors(file);
}

function setProgressRing(pct) {
    const progressText   = document.getElementById('progressText');
    const progressCircle = document.querySelector('.progress-ring-circle');
    if (progressText) progressText.textContent = `${Math.round(pct)}%`;
    if (progressCircle) {
        const circumference                   = 2 * Math.PI * 36;
        progressCircle.style.strokeDasharray  = `${circumference} ${circumference}`;
        progressCircle.style.strokeDashoffset = circumference - (pct / 100) * circumference;
    }
}

function showUploadSuccess(fileName) {
    if (uploadZone) {
        uploadZone.classList.remove('uploading', 'error');
        uploadZone.classList.add('success');
    }

    const uploadProgress   = document.getElementById('uploadProgress');
    const uploadSuccess    = document.getElementById('uploadSuccess');
    const successTitle     = document.getElementById('successTitle');
    const uploadedFileName = document.getElementById('uploadedFileName');
    const i18n             = window.I18N || {};

    if (uploadProgress) { uploadProgress.classList.add('hidden'); uploadProgress.classList.remove('flex'); }
    if (uploadSuccess) { uploadSuccess.classList.remove('hidden'); uploadSuccess.classList.add('flex'); }
    if (successTitle) successTitle.textContent = i18n.calculationComplete || 'Calculation Complete!';
    if (uploadedFileName) uploadedFileName.textContent = fileName || i18n.resultsGenerated || 'Results generated successfully';
}

function resetUpload() {
    if (uploadZone) uploadZone.classList.remove('uploading', 'success', 'error', 'drag-over');

    const uploadProgress = document.getElementById('uploadProgress');
    const uploadSuccess  = document.getElementById('uploadSuccess');
    const uploadError    = document.getElementById('uploadError');

    if (uploadProgress) { uploadProgress.classList.add('hidden'); uploadProgress.classList.remove('flex'); }
    if (uploadSuccess) { uploadSuccess.classList.add('hidden'); uploadSuccess.classList.remove('flex'); }
    if (uploadError) { uploadError.classList.add('hidden'); uploadError.classList.remove('flex'); }
    if (uploadContent) { uploadContent.classList.remove('hidden'); uploadContent.classList.add('flex'); }

    if (fileInput) fileInput.value = '';
    currentFile           = null;
    currentServerFilename = null;
    currentSource         = 'output';
    dragCounter           = 0;

    const resultSection   = document.getElementById('resultSection');
    const uploadWorkspace = document.getElementById('uploadWorkspace');
    if (resultSection && !resultSection.classList.contains('hidden')) {
        resultSection.classList.remove('opacity-100');
        resultSection.classList.add('opacity-0', 'hidden');
    }
    if (uploadWorkspace) uploadWorkspace.classList.remove('hidden');
}

/*
calculateNeighbors
Upload a cloud CSV via real XHR progress and compute its regional neighbor graph.

Input:
    file        File            Optional File object (defaults to currentFile).

Output:
    None
*/
async function calculateNeighbors(file) {
    const targetFile = file || currentFile;
    if (!targetFile) return;
    currentSource = 'output';

    const uploadProgress = document.getElementById('uploadProgress');
    const uploadSuccess  = document.getElementById('uploadSuccess');
    const uploadError    = document.getElementById('uploadError');
    const errorMessage   = document.getElementById('errorMessage');
    const progressMsg    = document.getElementById('progressMessage');
    const i18n           = window.I18N || {};

    const numNeighborsInput = document.getElementById('numNeighbors');
    const nvecVal           = numNeighborsInput ? parseInt(numNeighborsInput.value, 10) : 9;
    if (isNaN(nvecVal) || nvecVal < 1 || nvecVal > 100) {
        Utils.showUploadError(uploadZone, uploadContent, i18n.uploadFailed || 'Calculation Failed', i18n.invalidNvec || 'Invalid number of neighbors.');
        return;
    }

    if (uploadZone) {
        uploadZone.classList.add('uploading');
        uploadZone.classList.remove('success', 'error');
    }
    if (uploadContent) { uploadContent.classList.add('hidden'); uploadContent.classList.remove('flex'); }
    if (uploadSuccess) { uploadSuccess.classList.add('hidden'); uploadSuccess.classList.remove('flex'); }
    if (uploadError) { uploadError.classList.add('hidden'); uploadError.classList.remove('flex'); }
    if (uploadProgress) { uploadProgress.classList.remove('hidden'); uploadProgress.classList.add('flex'); }
    setProgressRing(0);

    if (progressMsg) {
        progressMsg.textContent = (i18n.uploadingFileTemplate || 'Uploading {filename}...').replace('{filename}', targetFile.name);
    }

    const formData = new FormData();
    formData.append('file', targetFile);
    formData.append('nvec', String(nvecVal));

    try {
        const data = await Utils.uploadWithProgress(`${BASE_URL}/upload_neighbors`, formData, (pct) => {
            setProgressRing(pct);
            if (pct >= 100 && progressMsg) {
                progressMsg.textContent = i18n.calculatingNeighbors || 'Calculating Neighbors...';
            }
        });

        if (uploadProgress) { uploadProgress.classList.add('hidden'); uploadProgress.classList.remove('flex'); }

        if (data.success) {
            showUploadSuccess(targetFile.name);
            applyNeighborsResponse(data);
        } else {
            if (uploadZone) uploadZone.classList.remove('uploading');
            if (uploadError) { uploadError.classList.remove('hidden'); uploadError.classList.add('flex'); }
            if (errorMessage) errorMessage.textContent = data.error || 'Error computing neighbors.';
        }
    } catch (error) {
        if (uploadZone) uploadZone.classList.remove('uploading');
        if (uploadProgress) { uploadProgress.classList.add('hidden'); uploadProgress.classList.remove('flex'); }
        if (uploadError) { uploadError.classList.remove('hidden'); uploadError.classList.add('flex'); }
        if (errorMessage) errorMessage.textContent = error.message || 'Network error.';
    }
}

/*
recalculateNeighbors
Recompute neighbor connectivity with a new nvec without re-uploading the CSV.
*/
function recalculateNeighbors() {
    if (!currentServerFilename) return;
    const resultNvecInput = document.getElementById('resultNumNeighbors');
    const nvec            = resultNvecInput ? parseInt(resultNvecInput.value, 10) : 9;
    const i18n            = window.I18N || {};

    if (isNaN(nvec) || nvec < 1 || nvec > 100) {
        if (typeof window.showToast === 'function') {
            window.showToast(i18n.uploadFailed || 'Error', i18n.invalidNvec || 'Please enter a valid number of neighbors (1 to 100).', 'error');
        }
        return;
    }

    runRecalculationRequest(currentServerFilename, nvec, currentSource);
}

function runRecalculationRequest(filename, nvec, source = 'output') {
    const i18n = window.I18N || {};
    if (window.showGlobalLoading) {
        window.showGlobalLoading(i18n.calculatingNeighbors || 'Calculating Neighbors...');
    }

    fetch(`${BASE_URL}/recalculate_neighbors`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ filename, nvec, source }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            if (data.success) {
                applyNeighborsResponse(data);
            } else if (typeof window.showToast === 'function') {
                window.showToast(i18n.uploadFailed || 'Calculation Failed', data.error || 'Error', 'error');
            }
        })
        .catch((error) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            if (typeof window.showToast === 'function') {
                window.showToast(i18n.uploadFailed || 'Calculation Failed', error.message || 'Network error.', 'error');
            }
        });
}

function applyNeighborsResponse(data) {
    const i18n            = window.I18N || {};
    const resultSection   = document.getElementById('resultSection');
    const resultNvecInput = document.getElementById('resultNumNeighbors');
    const initNvecInput   = document.getElementById('numNeighbors');

    currentServerFilename = data.source_filename || currentServerFilename;
    if (data.source) currentSource = data.source;
    if (typeof data.nvec === 'number') {
        if (resultNvecInput) resultNvecInput.value = data.nvec;
        if (initNvecInput) initNvecInput.value = data.nvec;
    }

    if (resultSection) {
        resultSection.classList.remove('hidden');
        setTimeout(() => {
            resultSection.classList.remove('opacity-0');
            resultSection.classList.add('opacity-100');
            resultSection.scrollIntoView({ behavior: 'smooth' });
        }, 50);
    }

    const statsContainer = document.getElementById('statsContainer');
    if (statsContainer && data.stats) {
        const lblTotal   = Utils.escapeHtml(i18n.totalPoints || 'Total Points');
        const lblRegions = Utils.escapeHtml(i18n.regions || 'Regions');
        const lblAvg     = Utils.escapeHtml(i18n.avgNeighbors || 'Avg Neighbors');
        const lblMax     = Utils.escapeHtml(i18n.maxNeighbors || 'Max Neighbors');

        statsContainer.innerHTML = `
            <div class="bg-white dark:bg-surface-darkCard rounded-xl p-5 border border-slate-200 dark:border-slate-800 flex items-center justify-between min-w-[200px] flex-grow shadow-sm">
                <div>
                    <h4 class="text-xs font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">${lblTotal}</h4>
                    <p class="text-2xl font-bold text-slate-900 dark:text-white font-mono count-up" data-target="${data.stats.total_points}">0</p>
                </div>
                <div class="h-10 w-10 rounded-full bg-sky-100 dark:bg-sky-500/10 flex items-center justify-center text-sky-600 dark:text-sky-400">
                    <i class="fas fa-layer-group" aria-hidden="true"></i>
                </div>
            </div>
            <div class="bg-white dark:bg-surface-darkCard rounded-xl p-5 border border-slate-200 dark:border-slate-800 flex items-center justify-between min-w-[200px] flex-grow shadow-sm">
                <div>
                    <h4 class="text-xs font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">${lblRegions}</h4>
                    <p class="text-2xl font-bold text-slate-900 dark:text-white font-mono count-up" data-target="${data.stats.total_regions}">0</p>
                </div>
                <div class="h-10 w-10 rounded-full bg-cyan-100 dark:bg-cyan-500/10 flex items-center justify-center text-cyan-600 dark:text-cyan-400">
                    <i class="fas fa-map-marked-alt" aria-hidden="true"></i>
                </div>
            </div>
            <div class="bg-white dark:bg-surface-darkCard rounded-xl p-5 border border-slate-200 dark:border-slate-800 flex items-center justify-between min-w-[200px] flex-grow shadow-sm">
                <div>
                    <h4 class="text-xs font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">${lblAvg}</h4>
                    <p class="text-2xl font-bold text-slate-900 dark:text-white font-mono count-up" data-target="${data.stats.avg_neighbors}" data-decimals="2">0</p>
                </div>
                <div class="h-10 w-10 rounded-full bg-teal-100 dark:bg-teal-500/10 flex items-center justify-center text-teal-600 dark:text-teal-400">
                    <i class="fas fa-network-wired" aria-hidden="true"></i>
                </div>
            </div>
            <div class="bg-white dark:bg-surface-darkCard rounded-xl p-5 border border-slate-200 dark:border-slate-800 flex items-center justify-between min-w-[200px] flex-grow shadow-sm">
                <div>
                    <h4 class="text-xs font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">${lblMax}</h4>
                    <p class="text-2xl font-bold text-slate-900 dark:text-white font-mono count-up" data-target="${data.stats.max_neighbors}">0</p>
                </div>
                <div class="h-10 w-10 rounded-full bg-rose-100 dark:bg-rose-500/10 flex items-center justify-center text-rose-600 dark:text-rose-400">
                    <i class="fas fa-chart-bar" aria-hidden="true"></i>
                </div>
            </div>
        `;
        setTimeout(animateNumbers, 80);
    }

    if (data.points && data.neighbors_indices) {
        canvasData.points          = data.points;
        canvasData.neighbors       = data.neighbors_indices;
        canvasData.regions         = data.regions || [];
        canvasData.classifications = data.classifications || [];
        canvasData.hoverIdx        = -1;
        updateRegionLegend();
        initCanvas();
    }

    const downloadCsvBtn = document.getElementById('downloadNeighbors');
    const downloadPngBtn = document.getElementById('downloadNeighborsPng');
    const downloadSvgBtn = document.getElementById('downloadNeighborsSvg');

    if (downloadCsvBtn && data.neighbors_csv_url) {
        downloadCsvBtn.href = data.neighbors_csv_url;
        downloadCsvBtn.setAttribute('download', 'neighbors.csv');
    }
    if (downloadPngBtn) {
        if (data.png_url) {
            downloadPngBtn.href = data.png_url;
            downloadPngBtn.classList.remove('hidden');
        } else {
            downloadPngBtn.classList.add('hidden');
        }
    }
    if (downloadSvgBtn) {
        if (data.svg_url) {
            downloadSvgBtn.href = data.svg_url;
            downloadSvgBtn.classList.remove('hidden');
        } else {
            downloadSvgBtn.classList.add('hidden');
        }
    }
}

function animateNumbers() {
    const counters = document.querySelectorAll('.count-up');
    counters.forEach((counter) => {
        const target        = parseFloat(counter.getAttribute('data-target'));
        const decimals      = parseInt(counter.getAttribute('data-decimals') || '0', 10);
        const duration      = 1000;
        const frameDuration = 1000 / 60;
        const totalFrames   = Math.round(duration / frameDuration);
        let frame           = 0;
        const easeOutQuad   = (t) => t * (2 - t);

        const updateCounter = () => {
            frame++;
            const current = target * easeOutQuad(frame / totalFrames);
            if (frame < totalFrames) {
                counter.textContent = decimals > 0 ? current.toFixed(decimals) : Math.round(current).toLocaleString();
                requestAnimationFrame(updateCounter);
            } else {
                counter.textContent = decimals > 0 ? target.toFixed(decimals) : Math.round(target).toLocaleString();
            }
        };
        updateCounter();
    });
}

function initCanvas() {
    const canvas  = document.getElementById('cloudCanvas');
    const wrapper = document.getElementById('canvasContainer');
    if (!canvas || !wrapper) return;

    canvas.width  = wrapper.clientWidth || 800;
    canvas.height = wrapper.clientHeight || 600;

    if (canvasData.points.length > 0) {                                                                                                // Iterative bounds calculation (no stack overflow)
        let minX = canvasData.points[0][0], maxX = canvasData.points[0][0];
        let minY = canvasData.points[0][1], maxY = canvasData.points[0][1];
        for (let i = 1; i < canvasData.points.length; i++) {
            const x = canvasData.points[i][0], y = canvasData.points[i][1];
            if (x < minX) minX = x;
            if (x > maxX) maxX = x;
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
        }
        canvasData.minX = minX;
        canvasData.maxX = maxX;
        canvasData.minY = minY;
        canvasData.maxY = maxY;
    }

    resetView();

    if (!canvasInitialized) {                                                                                                          // Register listeners once per page load
        canvasInitialized = true;
        setupCanvasEvents(canvas);

        const btnReset = document.getElementById('btnResetView');
        if (btnReset) btnReset.addEventListener('click', resetView);

        window.addEventListener('resize', () => {
            const wrap = document.getElementById('canvasContainer');
            const cvs  = document.getElementById('cloudCanvas');
            if (wrap && cvs && wrap.clientWidth > 0 && wrap.clientHeight > 0) {
                cvs.width  = wrap.clientWidth;
                cvs.height = wrap.clientHeight;
                resetView();
            }
        });
    }
}

function resetView() {
    const canvas = document.getElementById('cloudCanvas');
    if (!canvas || canvasData.points.length === 0) return;

    const padding    = 40;
    const dataWidth  = canvasData.maxX - canvasData.minX || 1;
    const dataHeight = canvasData.maxY - canvasData.minY || 1;
    const scaleX     = (canvas.width - padding * 2) / dataWidth;
    const scaleY     = (canvas.height - padding * 2) / dataHeight;
    canvasData.scale = Math.min(scaleX, scaleY);

    const cx           = (canvasData.minX + canvasData.maxX) / 2;
    const cy           = (canvasData.minY + canvasData.maxY) / 2;
    canvasData.offsetX = canvas.width / 2 - cx * canvasData.scale;
    canvasData.offsetY = canvas.height / 2 + cy * canvasData.scale;

    drawCanvas();
}

/*
updateRegionLegend
Render or hide the floating region color legend using DOM textContent without HTML interpolation.

Input:
    None (Reads canvasData.regions and canvasData.colorRegions)

Output:
    None
*/
function updateRegionLegend() {
    const legend = document.getElementById('regionLegend');
    const items  = document.getElementById('regionLegendItems');
    if (!legend || !items) return;

    items.textContent = '';                                                                                                            // Clear existing chips safely

    const seen   = new Set();
    const unique = [];
    for (let i = 0; i < canvasData.regions.length; i++) {                                                                              // Collect unique region identifiers
        const reg = canvasData.regions[i];
        const key = String(reg);
        if (!seen.has(key)) {
            seen.add(key);
            unique.push(reg);
        }
    }

    if (!canvasData.colorRegions || unique.length === 0) {                                                                             // Hide legend when monochrome or empty
        legend.classList.add('hidden');
        return;
    }

    unique.sort((a, b) => {                                                                                                            // Sort numeric regions before string labels
        const na = parseInt(a, 10);
        const nb = parseInt(b, 10);
        if (!isNaN(na) && !isNaN(nb)) return na - nb;
        return String(a).localeCompare(String(b));
    });

    unique.forEach((regionId) => {                                                                                                     // Build region swatch pill elements
        const pill     = document.createElement('span');
        pill.className = 'inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-black/5 dark:bg-white/10 text-xs font-mono text-gray-800 dark:text-gray-200 border border-black/5 dark:border-white/10';

        const dot                 = document.createElement('span');
        dot.className             = 'w-2.5 h-2.5 rounded-full flex-shrink-0 border border-black/15 dark:border-white/25';
        dot.style.backgroundColor = Utils.getRegionColor(regionId);

        const label       = document.createElement('span');
        label.textContent = String(regionId);

        pill.appendChild(dot);
        pill.appendChild(label);
        items.appendChild(pill);
    });

    legend.classList.remove('hidden');                                                                                                 // Reveal populated legend
}

function drawCanvas() {
    const canvas = document.getElementById('cloudCanvas');
    if (!canvas) return;
    const ctx    = canvas.getContext('2d');
    const isDark = document.documentElement.classList.contains('dark');
    const i18n   = window.I18N || {};

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Subtle theme-aware coordinate grid matching CloudViewer
    ctx.strokeStyle = isDark ? 'rgba(255, 255, 255, 0.06)' : 'rgba(0, 0, 0, 0.06)';
    ctx.lineWidth   = 1;
    ctx.beginPath();
    for (let x = canvasData.offsetX % 50; x < canvas.width; x += 50) {
        ctx.moveTo(x, 0);
        ctx.lineTo(x, canvas.height);
    }
    for (let y = canvasData.offsetY % 50; y < canvas.height; y += 50) {
        ctx.moveTo(0, y);
        ctx.lineTo(canvas.width, y);
    }
    ctx.stroke();

    const r               = 3;
    const hIdx            = canvasData.hoverIdx;
    const activeNeighbors = (hIdx !== -1 && canvasData.neighbors[hIdx])
        ? canvasData.neighbors[hIdx].filter((n) => n !== -1)
        : [];
    const activeSet       = new Set(activeNeighbors);

    // Pass 1: Render non-active background nodes (dimmed gently when inspecting a hover star)
    ctx.globalAlpha = hIdx !== -1 ? (canvasData.colorRegions ? 0.30 : 0.45) : 1.0;
    for (let i = 0; i < canvasData.points.length; i++) {
        if (i === hIdx || activeSet.has(i)) continue;

        const pt      = canvasData.points[i];
        const screenX = pt[0] * canvasData.scale + canvasData.offsetX;
        const screenY = -pt[1] * canvasData.scale + canvasData.offsetY;

        if (screenX < -10 || screenX > canvas.width + 10 || screenY < -10 || screenY > canvas.height + 10) continue;

        const isBoundary = canvasData.classifications[i] === 'boundary';
        let fillColor;
        let strokeColor;
        let lineWidth;

        if (canvasData.colorRegions) {
            fillColor   = Utils.getRegionColor(canvasData.regions[i]);
            strokeColor = isBoundary
                ? (isDark ? '#ffffff' : '#111827')
                : (isDark ? 'rgba(0, 0, 0, 0.35)' : 'rgba(255, 255, 255, 0.6)');
            lineWidth   = isBoundary ? 1.2 : 0.75;
        } else {
            fillColor   = isBoundary
                ? (isDark ? 'rgba(255, 255, 255, 0.7)' : 'rgba(15, 23, 42, 0.75)')
                : (isDark ? 'rgba(255, 255, 255, 0.35)' : 'rgba(51, 65, 85, 0.45)');
            strokeColor = isDark ? 'rgba(255, 255, 255, 0.15)' : 'rgba(15, 23, 42, 0.2)';
            lineWidth   = 1;
        }

        ctx.beginPath();
        ctx.arc(screenX, screenY, r, 0, 2 * Math.PI);
        ctx.fillStyle   = fillColor;
        ctx.fill();
        ctx.strokeStyle = strokeColor;
        ctx.lineWidth   = lineWidth;
        ctx.stroke();
    }
    ctx.globalAlpha = 1.0;

    // Pass 2: Draw connectivity edges for hovered central node
    if (hIdx !== -1 && activeNeighbors.length > 0) {
        const centerPt  = canvasData.points[hIdx];
        const cx        = centerPt[0] * canvasData.scale + canvasData.offsetX;
        const cy        = -centerPt[1] * canvasData.scale + canvasData.offsetY;
        ctx.strokeStyle = isDark ? 'rgba(16, 185, 129, 0.85)' : 'rgba(5, 150, 105, 0.9)';
        ctx.lineWidth   = 1.75;

        activeNeighbors.forEach((nIdx) => {
            const nPt = canvasData.points[nIdx];
            if (!nPt) return;
            const nx  = nPt[0] * canvasData.scale + canvasData.offsetX;
            const ny  = -nPt[1] * canvasData.scale + canvasData.offsetY;
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.lineTo(nx, ny);
            ctx.stroke();
        });
    }

    // Pass 3: Render active k-neighbors and central node on top for crisp contrast
    const activeStroke = isDark ? '#ffffff' : '#111827';
    activeNeighbors.forEach((nIdx) => {
        const pt = canvasData.points[nIdx];
        if (!pt) return;
        const screenX = pt[0] * canvasData.scale + canvasData.offsetX;
        const screenY = -pt[1] * canvasData.scale + canvasData.offsetY;
        if (screenX < -10 || screenX > canvas.width + 10 || screenY < -10 || screenY > canvas.height + 10) return;

        ctx.beginPath();
        ctx.arc(screenX, screenY, r * 1.55, 0, 2 * Math.PI);
        ctx.fillStyle   = '#10b981';
        ctx.fill();
        ctx.strokeStyle = activeStroke;
        ctx.lineWidth   = 1.25;
        ctx.stroke();
    });

    if (hIdx !== -1 && canvasData.points[hIdx]) {
        const pt      = canvasData.points[hIdx];
        const screenX = pt[0] * canvasData.scale + canvasData.offsetX;
        const screenY = -pt[1] * canvasData.scale + canvasData.offsetY;

        ctx.beginPath();
        ctx.arc(screenX, screenY, r * 2.1, 0, 2 * Math.PI);
        ctx.fillStyle   = '#ef4444';
        ctx.fill();
        ctx.strokeStyle = activeStroke;
        ctx.lineWidth   = 1.5;
        ctx.stroke();
    }

    const centerEl    = document.getElementById('centerIdDisplay');
    const regionEl    = document.getElementById('regionDisplay');
    const swatchEl    = document.getElementById('regionColorSwatch');
    const neighborsEl = document.getElementById('neighborsFoundDisplay');

    if (hIdx !== -1) {
        if (centerEl) centerEl.textContent = hIdx;
        if (regionEl) regionEl.textContent = canvasData.regions[hIdx] ?? '-';
        if (neighborsEl) neighborsEl.textContent = activeNeighbors.length;
        if (swatchEl) {
            if (canvasData.colorRegions && canvasData.regions[hIdx] != null) {
                swatchEl.style.backgroundColor = Utils.getRegionColor(canvasData.regions[hIdx]);
                swatchEl.classList.remove('hidden');
            } else {
                swatchEl.classList.add('hidden');
            }
        }
    } else {
        if (centerEl) centerEl.textContent = i18n.none || 'None';
        if (regionEl) regionEl.textContent = '-';
        if (neighborsEl) neighborsEl.textContent = '0';
        if (swatchEl) swatchEl.classList.add('hidden');
    }
}

function getPointAt(screenX, screenY, hitRadius = 10) {
    const thresholdSq = hitRadius * hitRadius;                                                                                         // Hit radius squared in canvas pixels
    let closestIdx    = -1;
    let closestDistSq = thresholdSq;
    for (let i = 0; i < canvasData.points.length; i++) {
        const pt = canvasData.points[i];
        const px = pt[0] * canvasData.scale + canvasData.offsetX;
        const py = -pt[1] * canvasData.scale + canvasData.offsetY;
        const dx = px - screenX;
        const dy = py - screenY;
        const d2 = dx * dx + dy * dy;
        if (d2 <= closestDistSq) {
            closestDistSq = d2;
            closestIdx    = i;
        }
    }
    return closestIdx;
}

function setupCanvasEvents(canvas) {
    let touchState = { mode: 'none', startX: 0, startY: 0, moved: false, pinchDist: 0 };

    canvas.addEventListener('mousedown', (e) => {
        const rect            = canvas.getBoundingClientRect();
        canvasData.lastMouseX = e.clientX - rect.left;
        canvasData.lastMouseY = e.clientY - rect.top;
        canvasData.isDragging = true;
    });

    canvas.addEventListener('mousemove', (e) => {
        const rect         = canvas.getBoundingClientRect();
        const x            = e.clientX - rect.left;
        const y            = e.clientY - rect.top;
        const mathX        = (x - canvasData.offsetX) / canvasData.scale;
        const mathY        = -(y - canvasData.offsetY) / canvasData.scale;
        const coordDisplay = document.getElementById('coordinatesDisplay');

        if (coordDisplay) coordDisplay.textContent = `X: ${formatSci(mathX)}, Y: ${formatSci(mathY)}`;

        if (canvasData.isDragging) {
            canvasData.offsetX   += x - canvasData.lastMouseX;
            canvasData.offsetY   += y - canvasData.lastMouseY;
            canvasData.lastMouseX = x;
            canvasData.lastMouseY = y;
            requestAnimationFrame(() => drawCanvas());
        } else {
            const hovered = getPointAt(x, y);
            if (hovered !== canvasData.hoverIdx) {
                canvasData.hoverIdx = hovered;
                requestAnimationFrame(() => drawCanvas());
            }
        }
    });

    window.addEventListener('mouseup', () => {
        canvasData.isDragging = false;
    });

    canvas.addEventListener('wheel', (e) => {
        e.preventDefault();
        const rect       = canvas.getBoundingClientRect();
        const x          = e.clientX - rect.left;
        const y          = e.clientY - rect.top;
        const zoomFactor = e.deltaY > 0 ? 0.9 : 1.1;

        canvasData.offsetX = x - (x - canvasData.offsetX) * zoomFactor;
        canvasData.offsetY = y - (y - canvasData.offsetY) * zoomFactor;
        canvasData.scale  *= zoomFactor;
        requestAnimationFrame(() => drawCanvas());
    });

    canvas.addEventListener('touchstart', (e) => {
        const rect = canvas.getBoundingClientRect();
        if (e.touches.length === 1) {
            e.preventDefault();
            const x = e.touches[0].clientX - rect.left;
            const y = e.touches[0].clientY - rect.top;
            touchState            = { mode: 'pan', startX: x, startY: y, moved: false, pinchDist: 0 };
            canvasData.lastMouseX = x;
            canvasData.lastMouseY = y;
        } else if (e.touches.length === 2) {
            e.preventDefault();
            const dx   = e.touches[1].clientX - e.touches[0].clientX;
            const dy   = e.touches[1].clientY - e.touches[0].clientY;
            touchState = { mode: 'pinch', startX: 0, startY: 0, moved: true, pinchDist: Math.hypot(dx, dy) };
        }
    }, { passive: false });

    canvas.addEventListener('touchmove', (e) => {
        const rect = canvas.getBoundingClientRect();
        if (touchState.mode === 'pan' && e.touches.length === 1) {
            e.preventDefault();
            const x = e.touches[0].clientX - rect.left;
            const y = e.touches[0].clientY - rect.top;
            if (Math.hypot(x - touchState.startX, y - touchState.startY) > 6) {
                touchState.moved = true;
            }
            if (touchState.moved) {
                canvasData.offsetX   += x - canvasData.lastMouseX;
                canvasData.offsetY   += y - canvasData.lastMouseY;
                canvasData.lastMouseX = x;
                canvasData.lastMouseY = y;
                requestAnimationFrame(() => drawCanvas());
            }
        } else if (touchState.mode === 'pinch' && e.touches.length === 2 && touchState.pinchDist > 0) {
            e.preventDefault();
            const dx         = e.touches[1].clientX - e.touches[0].clientX;
            const dy         = e.touches[1].clientY - e.touches[0].clientY;
            const newDist    = Math.hypot(dx, dy);
            const midX       = (e.touches[0].clientX + e.touches[1].clientX) * 0.5 - rect.left;
            const midY       = (e.touches[0].clientY + e.touches[1].clientY) * 0.5 - rect.top;
            const zoomFactor = newDist / touchState.pinchDist;

            canvasData.offsetX   = midX - (midX - canvasData.offsetX) * zoomFactor;
            canvasData.offsetY   = midY - (midY - canvasData.offsetY) * zoomFactor;
            canvasData.scale    *= zoomFactor;
            touchState.pinchDist = newDist;
            requestAnimationFrame(() => drawCanvas());
        }
    }, { passive: false });

    canvas.addEventListener('touchend', () => {
        if (touchState.mode === 'pan' && !touchState.moved) {
            const mathX        = (touchState.startX - canvasData.offsetX) / canvasData.scale;
            const mathY        = -(touchState.startY - canvasData.offsetY) / canvasData.scale;
            const coordDisplay = document.getElementById('coordinatesDisplay');
            if (coordDisplay) coordDisplay.textContent = `X: ${formatSci(mathX)}, Y: ${formatSci(mathY)}`;

            canvasData.hoverIdx = getPointAt(touchState.startX, touchState.startY, 22);
            requestAnimationFrame(() => drawCanvas());
        }
        touchState.mode = 'none';
    });
}

window.resetUpload = resetUpload;
window.clearUpload = resetUpload;
