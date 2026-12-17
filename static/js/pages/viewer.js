/*
CloudViewer — Interactive Point Cloud and Contour Inspector

Overview:
    Handles CSV uploads (supporting both boundary contours and classified clouds),
    pipeline/example loading via query strings, O(N) spatial hash nearest-neighbor
    metrics, interactive pan/zoom/add/move/delete with undo/redo, Light/Dark mode
    canvas rendering, and CSV/PNG/SVG exports.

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

let uploadZone            = null;                                                                                                        // Dropzone element
let fileInput             = null;                                                                                                        // Hidden CSV file input
let uploadContent         = null;                                                                                                        // Prompt content container
let uploadTitle           = null;                                                                                                        // Prompt title element
let uploadSubtitle        = null;                                                                                                        // Prompt subtitle element
let dragCounter           = 0;                                                                                                           // Nested dragenter balance counter
let currentFile           = null;                                                                                                        // Selected browser File object
let currentServerFilename = null;                                                                                                        // Server artifact name for pipeline handoff
let currentSource         = 'output';                                                                                                    // Origin scope ('output' or 'example')
let canvasInitialized     = false;                                                                                                       // Prevent duplicate listener registration

const MAX_FILE_SIZE       = 16 * 1024 * 1024;                                                                                            // 16 MB upload limit matching backend

const REGION_COLORS       = Utils.REGION_COLORS;                                                                                       // Shared categorical region palette

const canvasData = {                                                                                                                     // Interactive canvas state
    points:           [],
    regions:          [],
    classifications:  [],
    dataType:         'cloud',
    scale:            1,
    offsetX:          0,
    offsetY:          0,
    minX:             0,
    maxX:             1,
    minY:             0,
    maxY:             1,
    currentTool:      'pan',
    selectedPointIdx: -1,
    isDragging:       false,
    lastMouseX:       0,
    lastMouseY:       0,
    history:          [],
    historyIndex:     -1,
    printMode:        false,
    colorRegions:     false,
    pointMoved:       false,
};

document.addEventListener('DOMContentLoaded', () => {                                                                                    // Boot viewer module
    const i18nEl = document.getElementById('i18n-data');
    if (i18nEl) {
        try {
            window.I18N = JSON.parse(i18nEl.textContent);
        } catch (e) {
            console.error('Error parsing I18N data:', e);
        }
    }

    setupDragAndDrop();

    const retryBtn   = document.getElementById('retryBtn');
    const btnNewFile = document.getElementById('btnNewFile');
    if (retryBtn) retryBtn.addEventListener('click', (e) => { e.stopPropagation(); resetUpload(); });
    if (btnNewFile) btnNewFile.addEventListener('click', resetUpload);

    window.addEventListener('themechange', () => {                                                                                     // Repaint canvas when theme flips
        if (canvasData.points.length > 0) drawCanvas();
    });

    checkQueryAutoload();                                                                                                              // Load ?csv= or ?example= if provided
});

function checkQueryAutoload() {
    const params       = new URLSearchParams(window.location.search);
    const csvParam     = params.get('csv');
    const exampleParam = params.get('example');
    const filename     = exampleParam || csvParam;
    if (!filename) return;

    const source          = exampleParam ? 'example' : 'output';
    currentSource         = source;
    const uploadWorkspace = document.getElementById('uploadWorkspace');
    const loadingSection  = document.getElementById('loadingSection');
    const resultSection   = document.getElementById('resultSection');
    const errorSection    = document.getElementById('errorSection');

    if (uploadWorkspace) uploadWorkspace.classList.add('hidden');
    if (errorSection) errorSection.classList.add('hidden');
    if (loadingSection) loadingSection.classList.remove('hidden');
    if (resultSection) resultSection.classList.add('hidden');

    fetch(`${BASE_URL}/load_viewer_file`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ filename, source }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (loadingSection) loadingSection.classList.add('hidden');
            if (data.success) {
                loadViewerResponse(data);
            } else {
                if (uploadWorkspace) uploadWorkspace.classList.remove('hidden');
                if (errorSection) {
                    errorSection.textContent = data.error || 'Error loading file.';
                    errorSection.classList.remove('hidden');
                }
            }
        })
        .catch((error) => {
            if (loadingSection) loadingSection.classList.add('hidden');
            if (uploadWorkspace) uploadWorkspace.classList.remove('hidden');
            if (errorSection) {
                errorSection.textContent = error.message || 'Network Error';
                errorSection.classList.remove('hidden');
            }
        });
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
        const sizeLabel = Utils.formatFileSize(MAX_FILE_SIZE);
        const msg       = (i18n.fileMustBeSmallerTemplate || 'File must be smaller than {size}.').replace('{size}', sizeLabel);
        Utils.showUploadError(uploadZone, uploadContent, i18n.fileTooLarge || 'File too large', msg);
        return;
    }

    currentFile = file;
    visualizeData(file);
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

function resetUpload() {
    if (uploadZone) uploadZone.classList.remove('uploading', 'success', 'error', 'drag-over');

    const contentEl  = document.getElementById('uploadContent');
    const progressEl = document.getElementById('uploadProgress');
    const successEl  = document.getElementById('uploadSuccess');
    const errorEl    = document.getElementById('uploadError');

    if (contentEl) contentEl.classList.remove('hidden');
    if (progressEl) { progressEl.classList.add('hidden'); progressEl.classList.remove('flex'); }
    if (successEl) { successEl.classList.add('hidden'); successEl.classList.remove('flex'); }
    if (errorEl) { errorEl.classList.add('hidden'); errorEl.classList.remove('flex'); }

    const titleEl    = document.getElementById('uploadTitle');
    const subtitleEl = document.getElementById('uploadSubtitle');
    const iconEl     = document.getElementById('uploadIcon');
    const i18n       = window.I18N || {};

    if (titleEl) titleEl.textContent = i18n.dropCsvHere || 'Drop your CSV file here';
    if (subtitleEl) subtitleEl.textContent = i18n.clickToBrowse || 'or click to browse files';
    if (iconEl) iconEl.className = 'fas fa-file-csv text-3xl text-blue-600 dark:text-blue-400 group-hover:text-blue-500 dark:group-hover:text-blue-300';

    if (fileInput) fileInput.value = '';
    currentFile           = null;
    currentServerFilename = null;
    currentSource         = 'output';
    dragCounter           = 0;

    const resultSection   = document.getElementById('resultSection');
    const uploadWorkspace = document.getElementById('uploadWorkspace');
    const errorSection    = document.getElementById('errorSection');

    if (resultSection) resultSection.classList.add('hidden');
    if (errorSection) errorSection.classList.add('hidden');
    if (uploadWorkspace) uploadWorkspace.classList.remove('hidden');
}

function formatSci(val) {
    if (val === 0) return '0.000';
    if (Math.abs(val) < 0.01 || Math.abs(val) >= 10000) return val.toExponential(3);
    return val.toFixed(4);
}

/*
calculateDensityMetrics
Compute min and average nearest-neighbor distances in O(N) expected time using a spatial grid.

Input:
    None (Reads canvasData.points)

Output:
    None (Updates #minDistDisplay and #avgDistDisplay)
*/
function calculateDensityMetrics() {
    const pts = canvasData.points;
    const n   = pts.length;
    if (n < 2) {
        document.getElementById('minDistDisplay').textContent = '0.000';
        document.getElementById('avgDistDisplay').textContent = '0.000';
        return;
    }

    let minDist = Infinity;
    let sumDist = 0;

    if (n <= 64) {                                                                                                                     // Direct check for tiny point sets
        for (let i = 0; i < n; i++) {
            let bestSq = Infinity;
            const p1   = pts[i];
            for (let j = 0; j < n; j++) {
                if (i === j) continue;
                const dx = p1[0] - pts[j][0];
                const dy = p1[1] - pts[j][1];
                const sq = dx * dx + dy * dy;
                if (sq < bestSq) bestSq = sq;
            }
            const d = Math.sqrt(bestSq);
            if (d < minDist) minDist = d;
            sumDist += d;
        }
    } else {                                                                                                                           // Uniform spatial hash grid O(N)
        let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
        for (let i = 0; i < n; i++) {
            const x = pts[i][0], y = pts[i][1];
            if (x < minX) minX = x;
            if (x > maxX) maxX = x;
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
        }
        const spanX    = Math.max(maxX - minX, 1e-9);
        const spanY    = Math.max(maxY - minY, 1e-9);
        const cellSize = Math.max(Math.sqrt((spanX * spanY) / n), 1e-9);
        const grid     = new Map();

        for (let i = 0; i < n; i++) {
            const gx  = Math.floor((pts[i][0] - minX) / cellSize);
            const gy  = Math.floor((pts[i][1] - minY) / cellSize);
            const key = `${gx},${gy}`;
            let bucket = grid.get(key);
            if (!bucket) {
                bucket = [];
                grid.set(key, bucket);
            }
            bucket.push(i);
        }

        const maxRing = Math.min(8, Math.ceil(Math.max(spanX, spanY) / cellSize) + 1);
        for (let i = 0; i < n; i++) {
            const p1     = pts[i];
            const gx     = Math.floor((p1[0] - minX) / cellSize);
            const gy     = Math.floor((p1[1] - minY) / cellSize);
            let bestSq   = Infinity;

            for (let ring = 1; ring <= maxRing; ring++) {                                                                             // Expand Chebyshev neighborhood rings until found
                for (let dxCell = -ring; dxCell <= ring; dxCell++) {
                    for (let dyCell = -ring; dyCell <= ring; dyCell++) {
                        if (ring > 1 && Math.abs(dxCell) < ring && Math.abs(dyCell) < ring) continue;
                        const bucket = grid.get(`${gx + dxCell},${gy + dyCell}`);
                        if (!bucket) continue;
                        for (let k = 0; k < bucket.length; k++) {
                            const j = bucket[k];
                            if (j === i) continue;
                            const dx = p1[0] - pts[j][0];
                            const dy = p1[1] - pts[j][1];
                            const sq = dx * dx + dy * dy;
                            if (sq < bestSq) bestSq = sq;
                        }
                    }
                }
                const guaranteedBound = (ring - 0) * cellSize;
                if (bestSq <= guaranteedBound * guaranteedBound) break;
            }

            if (bestSq === Infinity) {                                                                                                 // Sparse outlier fallback
                for (let j = 0; j < n; j++) {
                    if (j === i) continue;
                    const dx = p1[0] - pts[j][0];
                    const dy = p1[1] - pts[j][1];
                    const sq = dx * dx + dy * dy;
                    if (sq < bestSq) bestSq = sq;
                }
            }

            const d = Math.sqrt(bestSq);
            if (d < minDist) minDist = d;
            sumDist += d;
        }
    }

    const avgDist = sumDist / n;
    document.getElementById('minDistDisplay').textContent = formatSci(minDist);
    document.getElementById('avgDistDisplay').textContent = formatSci(avgDist);
}

function updateUndoRedoButtons() {
    const undoBtn = document.getElementById('btnUndo');
    const redoBtn = document.getElementById('btnRedo');
    if (undoBtn) undoBtn.disabled = canvasData.historyIndex <= 0;
    if (redoBtn) redoBtn.disabled = canvasData.historyIndex >= canvasData.history.length - 1;
}

function saveState(skipMetrics = false) {
    if (canvasData.historyIndex < canvasData.history.length - 1) {
        canvasData.history = canvasData.history.slice(0, canvasData.historyIndex + 1);
    }

    canvasData.history.push({
        points:          canvasData.points.map((p) => [...p]),
        regions:         [...canvasData.regions],
        classifications: [...canvasData.classifications],
    });

    if (canvasData.history.length > 20) {
        canvasData.history.shift();
    } else {
        canvasData.historyIndex++;
    }

    updateUndoRedoButtons();
    if (!skipMetrics) calculateDensityMetrics();
}

/*
visualizeData
Upload the selected CSV to /upload_viewer using real XHR progress and render the result.

Input:
    file        File            CSV File selected by user.

Output:
    None
*/
async function visualizeData(file) {
    const targetFile = file || currentFile;
    if (!targetFile) return;
    currentSource = 'output';

    const uploadContent  = document.getElementById('uploadContent');
    const uploadProgress = document.getElementById('uploadProgress');
    const progressMsg    = document.getElementById('progressMessage');
    const errorSection   = document.getElementById('errorSection');
    const i18n           = window.I18N || {};

    if (uploadZone) {
        uploadZone.classList.add('uploading');
        uploadZone.classList.remove('success', 'error');
    }
    if (uploadContent) uploadContent.classList.add('hidden');
    if (uploadProgress) { uploadProgress.classList.remove('hidden'); uploadProgress.classList.add('flex'); }
    if (errorSection) errorSection.classList.add('hidden');
    setProgressRing(0);

    if (progressMsg) {
        progressMsg.textContent = (i18n.uploadingFileTemplate || 'Uploading {filename}...').replace('{filename}', targetFile.name);
    }

    const formData = new FormData();
    formData.append('file', targetFile);

    try {
        const data = await Utils.uploadWithProgress(`${BASE_URL}/upload_viewer`, formData, setProgressRing);
        if (uploadZone) uploadZone.classList.remove('uploading');
        if (uploadProgress) { uploadProgress.classList.add('hidden'); uploadProgress.classList.remove('flex'); }

        if (data.success) {
            loadViewerResponse(data);
        } else {
            if (uploadContent) uploadContent.classList.remove('hidden');
            Utils.showUploadError(uploadZone, uploadContent, i18n.uploadFailed || 'Upload Failed', data.error || 'Error');
        }
    } catch (error) {
        if (uploadZone) uploadZone.classList.remove('uploading');
        if (uploadProgress) { uploadProgress.classList.add('hidden'); uploadProgress.classList.remove('flex'); }
        if (uploadContent) uploadContent.classList.remove('hidden');
        Utils.showUploadError(uploadZone, uploadContent, i18n.uploadFailed || 'Upload Failed', error.message);
    }
}

function loadViewerResponse(data) {
    const uploadWorkspace = document.getElementById('uploadWorkspace');
    const resultSection   = document.getElementById('resultSection');
    const errorSection    = document.getElementById('errorSection');

    if (uploadWorkspace) uploadWorkspace.classList.add('hidden');
    if (errorSection) errorSection.classList.add('hidden');
    if (resultSection) resultSection.classList.remove('hidden');

    currentServerFilename      = data.filename || null;
    canvasData.points          = data.points || [];
    canvasData.regions         = data.regions || [];
    canvasData.classifications = data.classifications || [];
    canvasData.dataType        = data.data_type || 'cloud';
    canvasData.history         = [];
    canvasData.historyIndex    = -1;

    // Seed initial metrics directly from server cKDTree computation
    if (data.metrics) {
        document.getElementById('minDistDisplay').textContent = formatSci(data.metrics.min_dist || 0);
        document.getElementById('avgDistDisplay').textContent = formatSci(data.metrics.avg_dist || 0);
        saveState(true);
    } else {
        saveState(false);
    }

    const neighborsBtn = document.getElementById('sendToNeighborsBtn');
    if (neighborsBtn) {
        if (currentServerFilename && canvasData.dataType === 'cloud') {
            neighborsBtn.classList.remove('hidden');
            neighborsBtn.onclick = () => {
                const base  = neighborsBtn.getAttribute('data-base-url') || `${BASE_URL}/neighbors`;
                const param = currentSource === 'example' ? 'example' : 'csv';
                window.location.href = `${base}?${param}=${encodeURIComponent(currentServerFilename)}`;
            };
        } else {
            neighborsBtn.classList.add('hidden');
        }
    }

    setTimeout(() => {
        initCanvas();
        if (resultSection) resultSection.scrollIntoView({ behavior: 'smooth' });
    }, 50);
}

function initCanvas() {
    const canvas  = document.getElementById('cloudCanvas');
    const wrapper = document.getElementById('canvasContainer');
    if (!canvas || !wrapper) return;

    canvas.width  = wrapper.clientWidth;
    canvas.height = wrapper.clientHeight;

    const validPoints = canvasData.points.filter(
        (p) => p != null && typeof p[0] === 'number' && typeof p[1] === 'number' && !isNaN(p[0]) && !isNaN(p[1])
    );

    if (validPoints.length > 0) {
        let minX = validPoints[0][0], maxX = validPoints[0][0];
        let minY = validPoints[0][1], maxY = validPoints[0][1];
        for (let i = 1; i < validPoints.length; i++) {
            const x = validPoints[i][0], y = validPoints[i][1];
            if (x < minX) minX = x;
            if (x > maxX) maxX = x;
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
        }
        canvasData.minX = minX;
        canvasData.maxX = maxX;
        canvasData.minY = minY;
        canvasData.maxY = maxY;
    } else {
        canvasData.minX = 0;
        canvasData.maxX = 1;
        canvasData.minY = 0;
        canvasData.maxY = 1;
    }

    resetView();

    if (!canvasInitialized) {                                                                                                          // Register DOM listeners once
        canvasInitialized = true;
        setupCanvasEvents(canvas);
        setupToolbarEvents();

        window.addEventListener('resize', () => {
            const wrap = document.getElementById('canvasContainer');
            const cvs  = document.getElementById('cloudCanvas');
            if (wrap && cvs && wrap.clientWidth > 0 && wrap.clientHeight > 0) {
                cvs.width  = wrap.clientWidth;
                cvs.height = wrap.clientHeight;
                resetView();
            }
        });

        const csvBtn = document.getElementById('downloadModifiedCsv');
        const pngBtn = document.getElementById('downloadCanvasPng');
        const svgBtn = document.getElementById('downloadCanvasSvg');
        if (csvBtn) csvBtn.addEventListener('click', exportCsv);
        if (pngBtn) pngBtn.addEventListener('click', exportPng);
        if (svgBtn) svgBtn.addEventListener('click', exportSvg);
    }
}

function resetView() {
    const canvas     = document.getElementById('cloudCanvas');
    if (!canvas) return;
    const padding    = 40;
    const dataWidth  = canvasData.maxX - canvasData.minX || 1;
    const dataHeight = canvasData.maxY - canvasData.minY || 1;

    const scaleX     = (canvas.width - padding * 2) / dataWidth;
    const scaleY     = (canvas.height - padding * 2) / dataHeight;
    canvasData.scale = Math.min(scaleX, scaleY);

    const cx = (canvasData.minX + canvasData.maxX) / 2;
    const cy = (canvasData.minY + canvasData.maxY) / 2;

    canvasData.offsetX = canvas.width / 2 - cx * canvasData.scale;
    canvasData.offsetY = canvas.height / 2 + cy * canvasData.scale;

    drawCanvas();
}

function drawCanvas() {
    const canvas = document.getElementById('cloudCanvas');
    if (!canvas) return;
    const ctx    = canvas.getContext('2d');
    const isDark = document.documentElement.classList.contains('dark');

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (canvasData.printMode) {                                                                                                        // Paint explicit white backdrop in Print Mode
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
    }

    // Theme-aware grid
    ctx.strokeStyle = canvasData.printMode
        ? 'rgba(0, 0, 0, 0.08)'
        : (isDark ? 'rgba(255, 255, 255, 0.06)' : 'rgba(0, 0, 0, 0.06)');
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

    const r = 3;
    for (let i = 0; i < canvasData.points.length; i++) {
        const pt      = canvasData.points[i];
        const screenX = pt[0] * canvasData.scale + canvasData.offsetX;
        const screenY = -pt[1] * canvasData.scale + canvasData.offsetY;

        if (screenX < -10 || screenX > canvas.width + 10 || screenY < -10 || screenY > canvas.height + 10) continue;

        const regionColor = Utils.getRegionColor(canvasData.regions[i]);
        const isBoundary  = canvasData.classifications[i] === 'boundary';

        let fillColor;
        let strokeColor = isDark ? 'rgba(0, 0, 0, 0.5)' : 'rgba(255, 255, 255, 0.7)';

        if (canvasData.printMode) {
            fillColor = isBoundary ? '#000000' : (canvasData.colorRegions ? regionColor : '#2563EB');
            if (i === canvasData.selectedPointIdx) {
                fillColor   = '#EF4444';
                strokeColor = '#000000';
            } else if (isBoundary) {
                strokeColor = '#000000';
            }
        } else if (isDark) {
            fillColor = isBoundary ? '#FFFFFF' : (canvasData.colorRegions ? regionColor : '#3B82F6');
            if (i === canvasData.selectedPointIdx) {
                fillColor   = '#FF3366';
                strokeColor = '#FFFFFF';
            } else if (isBoundary) {
                strokeColor = 'rgba(0, 0, 0, 0.5)';
            }
        } else {
            fillColor = isBoundary ? '#111827' : (canvasData.colorRegions ? regionColor : '#2563EB');
            if (i === canvasData.selectedPointIdx) {
                fillColor   = '#DC2626';
                strokeColor = '#111827';
            } else if (isBoundary) {
                strokeColor = '#000000';
            }
        }

        ctx.beginPath();
        ctx.arc(screenX, screenY, i === canvasData.selectedPointIdx ? r * 2 : r, 0, 2 * Math.PI);
        ctx.fillStyle = fillColor;
        ctx.fill();

        if (i === canvasData.selectedPointIdx || isBoundary) {
            ctx.strokeStyle = strokeColor;
            ctx.lineWidth   = i === canvasData.selectedPointIdx ? 2 : 1;
            ctx.stroke();
        }
    }

    const countEl = document.getElementById('pointCountDisplay');
    if (countEl) countEl.textContent = canvasData.points.length.toLocaleString();
}

function getPointAt(screenX, screenY) {
    const thresholdSq = 36;                                                                                                            // 6px hit radius squared
    for (let i = 0; i < canvasData.points.length; i++) {
        const pt = canvasData.points[i];
        const px = pt[0] * canvasData.scale + canvasData.offsetX;
        const py = -pt[1] * canvasData.scale + canvasData.offsetY;
        const dx = px - screenX;
        const dy = py - screenY;
        if (dx * dx + dy * dy <= thresholdSq) return i;
    }
    return -1;
}

function setupCanvasEvents(canvas) {
    const wrapper = document.getElementById('canvasContainer');

    canvas.addEventListener('mousedown', (e) => {
        const rect = canvas.getBoundingClientRect();
        const x    = e.clientX - rect.left;
        const y    = e.clientY - rect.top;

        canvasData.lastMouseX = x;
        canvasData.lastMouseY = y;
        canvasData.isDragging = true;

        const clickedIdx = getPointAt(x, y);

        if (canvasData.currentTool === 'delete') {
            if (clickedIdx !== -1) {
                canvasData.points.splice(clickedIdx, 1);
                canvasData.regions.splice(clickedIdx, 1);
                canvasData.classifications.splice(clickedIdx, 1);
                canvasData.selectedPointIdx = -1;
                saveState();
                drawCanvas();
            }
        } else if (canvasData.currentTool === 'move') {
            canvasData.selectedPointIdx = clickedIdx;
            canvasData.pointMoved       = false;
            drawCanvas();
        } else if (canvasData.currentTool === 'add') {
            const mathX       = (x - canvasData.offsetX) / canvasData.scale;
            const mathY       = -(y - canvasData.offsetY) / canvasData.scale;
            let nearestRegion = 1;
            let minDist       = Infinity;

            for (let i = 0; i < canvasData.points.length; i++) {
                const pt = canvasData.points[i];
                const dx = pt[0] - mathX;
                const dy = pt[1] - mathY;
                const d  = dx * dx + dy * dy;
                if (d < minDist) {
                    minDist       = d;
                    nearestRegion = canvasData.regions[i];
                }
            }

            canvasData.points.push([mathX, mathY]);
            canvasData.regions.push(nearestRegion);
            canvasData.classifications.push('interior');
            saveState();
            drawCanvas();
        }
    });

    canvas.addEventListener('mousemove', (e) => {
        const rect     = canvas.getBoundingClientRect();
        const x        = e.clientX - rect.left;
        const y        = e.clientY - rect.top;
        const dx       = x - canvasData.lastMouseX;
        const dy       = y - canvasData.lastMouseY;
        const hoverIdx = getPointAt(x, y);
        const tooltip  = document.getElementById('nodeTooltip');
        const i18n     = window.I18N || {};

        if (tooltip) {
            if (hoverIdx !== -1 && canvasData.currentTool !== 'pan') {
                const pt            = canvasData.points[hoverIdx];
                tooltip.textContent = `ID: ${hoverIdx}\nX: ${formatSci(pt[0])}, Y: ${formatSci(pt[1])}\n${i18n.region || 'Reg'}: ${canvasData.regions[hoverIdx] ?? '-'}`;
                tooltip.classList.remove('hidden');

                const maxW = wrapper ? wrapper.clientWidth : canvas.width;
                const maxH = wrapper ? wrapper.clientHeight : canvas.height;
                const left = Math.max(8, Math.min(x + 14, maxW - tooltip.offsetWidth - 8));
                const top  = Math.max(8, Math.min(y + 14, maxH - tooltip.offsetHeight - 8));

                tooltip.style.left  = `${left}px`;
                tooltip.style.top   = `${top}px`;
                canvas.style.cursor = 'pointer';
            } else {
                tooltip.classList.add('hidden');
                canvas.style.cursor = canvasData.currentTool === 'pan' ? (canvasData.isDragging ? 'grabbing' : 'grab') : 'crosshair';
            }
        }

        const mathX   = (x - canvasData.offsetX) / canvasData.scale;
        const mathY   = -(y - canvasData.offsetY) / canvasData.scale;
        const coordEl = document.getElementById('coordinatesDisplay');
        if (coordEl) coordEl.textContent = `X: ${formatSci(mathX)}, Y: ${formatSci(mathY)}`;

        if (!canvasData.isDragging) return;

        if (canvasData.currentTool === 'pan') {
            canvasData.offsetX += dx;
            canvasData.offsetY += dy;
            drawCanvas();
        } else if (canvasData.currentTool === 'move' && canvasData.selectedPointIdx !== -1) {
            canvasData.points[canvasData.selectedPointIdx][0] = mathX;
            canvasData.points[canvasData.selectedPointIdx][1] = mathY;
            canvasData.pointMoved                             = true;
            drawCanvas();
        }

        canvasData.lastMouseX = x;
        canvasData.lastMouseY = y;
    });

    window.addEventListener('mouseup', () => {
        if (canvasData.isDragging && canvasData.currentTool === 'move' && canvasData.pointMoved) {
            saveState();
        }
        canvasData.isDragging       = false;
        canvasData.selectedPointIdx = -1;
        canvasData.pointMoved       = false;
        drawCanvas();
    });

    canvas.addEventListener('wheel', (e) => {
        e.preventDefault();
        const rect       = canvas.getBoundingClientRect();
        const x          = e.clientX - rect.left;
        const y          = e.clientY - rect.top;
        const wheel      = e.deltaY < 0 ? 1 : -1;
        const zoomFactor = Math.exp(wheel * 0.1);

        canvasData.offsetX = x - (x - canvasData.offsetX) * zoomFactor;
        canvasData.offsetY = y - (y - canvasData.offsetY) * zoomFactor;
        canvasData.scale  *= zoomFactor;
        drawCanvas();
    });
}

function setupToolbarEvents() {
    const btnPan             = document.getElementById('toolPan');
    const btnMove            = document.getElementById('toolMove');
    const btnDelete          = document.getElementById('toolDelete');
    const btnAdd             = document.getElementById('toolAdd');
    const btnReset           = document.getElementById('btnResetView');
    const btnUndo            = document.getElementById('btnUndo');
    const btnRedo            = document.getElementById('btnRedo');
    const togglePrintMode    = document.getElementById('togglePrintMode');
    const toggleColorRegions = document.getElementById('toggleColorRegions');
    const printModeBtn       = document.getElementById('printModeBtn');
    const colorModeBtn       = document.getElementById('colorModeBtn');

    const setTool = (tool, activeBtn) => {
        canvasData.currentTool = tool;
        [btnPan, btnMove, btnDelete, btnAdd].forEach((b) => { if (b) b.classList.remove('active'); });
        if (activeBtn) activeBtn.classList.add('active');
        const cvs = document.getElementById('cloudCanvas');
        if (cvs) cvs.style.cursor = tool === 'pan' ? 'grab' : 'crosshair';
    };

    if (btnPan) btnPan.addEventListener('click', () => setTool('pan', btnPan));
    if (btnMove) btnMove.addEventListener('click', () => setTool('move', btnMove));
    if (btnDelete) btnDelete.addEventListener('click', () => setTool('delete', btnDelete));
    if (btnAdd) btnAdd.addEventListener('click', () => setTool('add', btnAdd));
    if (btnReset) btnReset.addEventListener('click', resetView);

    if (btnUndo) {
        btnUndo.addEventListener('click', () => {
            if (canvasData.historyIndex > 0) {
                canvasData.historyIndex--;
                const state                = canvasData.history[canvasData.historyIndex];
                canvasData.points          = state.points.map((p) => [...p]);
                canvasData.regions         = [...state.regions];
                canvasData.classifications = [...state.classifications];
                updateUndoRedoButtons();
                calculateDensityMetrics();
                drawCanvas();
            }
        });
    }

    if (btnRedo) {
        btnRedo.addEventListener('click', () => {
            if (canvasData.historyIndex < canvasData.history.length - 1) {
                canvasData.historyIndex++;
                const state                = canvasData.history[canvasData.historyIndex];
                canvasData.points          = state.points.map((p) => [...p]);
                canvasData.regions         = [...state.regions];
                canvasData.classifications = [...state.classifications];
                updateUndoRedoButtons();
                calculateDensityMetrics();
                drawCanvas();
            }
        });
    }

    if (togglePrintMode) {
        togglePrintMode.addEventListener('change', (e) => {
            canvasData.printMode = e.target.checked;
            const wrapper        = document.getElementById('canvasContainer');
            if (wrapper) wrapper.style.backgroundColor = canvasData.printMode ? '#ffffff' : '';
            if (printModeBtn) printModeBtn.classList.toggle('active', canvasData.printMode);
            drawCanvas();
        });
    }

    if (toggleColorRegions) {
        toggleColorRegions.addEventListener('change', (e) => {
            canvasData.colorRegions = e.target.checked;
            if (colorModeBtn) colorModeBtn.classList.toggle('active', canvasData.colorRegions);
            drawCanvas();
        });
    }

    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey || e.metaKey) {
            if (e.key === 'z' && btnUndo) {
                e.preventDefault();
                btnUndo.click();
            } else if (e.key === 'y' && btnRedo) {
                e.preventDefault();
                btnRedo.click();
            }
        }
    });
}

function exportCsv(e) {
    e.preventDefault();
    if (canvasData.points.length === 0) return;

    let csvContent = 'x,y,region,classification\n';
    for (let i = 0; i < canvasData.points.length; i++) {
        const pt = canvasData.points[i];
        csvContent += `${pt[0]},${pt[1]},${canvasData.regions[i]},${canvasData.classifications[i]}\n`;
    }

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url  = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `modified_cloud_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

function exportPng(e) {
    e.preventDefault();
    const canvas = document.getElementById('cloudCanvas');
    if (!canvas) return;
    const url  = canvas.toDataURL('image/png');
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `cloud_snapshot_${Date.now()}.png`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function exportSvg(e) {
    e.preventDefault();
    if (canvasData.points.length === 0) return;

    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (let i = 0; i < canvasData.points.length; i++) {
        const x = canvasData.points[i][0], y = canvasData.points[i][1];
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
    }

    const spanX  = (maxX - minX) || 1;
    const spanY  = (maxY - minY) || 1;
    const pad    = Math.max(spanX, spanY) * 0.05;
    const vbMinX = minX - pad;
    const vbMinY = -(maxY + pad);
    const vbW    = spanX + 2 * pad;
    const vbH    = spanY + 2 * pad;
    const radius = Math.max(vbW, vbH) * 0.004;

    const svgLines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vbMinX.toFixed(6)} ${vbMinY.toFixed(6)} ${vbW.toFixed(6)} ${vbH.toFixed(6)}">`,
    ];

    for (let i = 0; i < canvasData.points.length; i++) {
        const pt          = canvasData.points[i];
        const regionColor = Utils.getRegionColor(canvasData.regions[i]);
        const isBoundary  = canvasData.classifications[i] === 'boundary';
        const color       = isBoundary ? '#111827' : (canvasData.colorRegions ? regionColor : '#2563EB');
        svgLines.push(`  <circle cx="${pt[0].toFixed(6)}" cy="${(-pt[1]).toFixed(6)}" r="${radius.toFixed(6)}" fill="${color}" />`);
    }
    svgLines.push('</svg>');

    const blob = new Blob([svgLines.join('\n') + '\n'], { type: 'image/svg+xml;charset=utf-8;' });
    const url  = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `cloud_vector_${Date.now()}.svg`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

window.resetUpload = resetUpload;
window.clearUpload = resetUpload;
