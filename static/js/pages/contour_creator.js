/*
ContourCreator — Interactive Segmentation, Brush Refinement, and Multi-Format Export

Overview:
    Provides image upload with real upload progress, adaptive Flood Fill
    contour extraction with adjustable tolerance, scaled brush refinement,
    equidistant contour resampling, live geometric metrics, workspace project
    persistence (.mgfd), multi-format export, and direct handoff to CloudGenerator.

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

// Canvas and image state
let currentImage       = null;                                                                                                         // Loaded HTMLImageElement
let currentFilename    = null;                                                                                                         // Server filename of uploaded image
let canvas             = null;                                                                                                         // Main canvas element
let ctx                = null;                                                                                                         // 2D canvas context
let detectedRegions    = [];                                                                                                           // Confirmed region contours
const regionColors     = ['#FF0000', '#00AA00', '#0066CC', '#D97706', '#CC00CC', '#0891B2', '#EA580C', '#7C3AED', '#059669', '#DB2777'];
let currentRegionIndex = 0;                                                                                                            // Sequential region counter
let tempRegion         = null;                                                                                                         // Pending region prior to confirmation

// Zoom and pan state
let zoomLevel          = 1;                                                                                                            // Current zoom scale
let panX               = 0;                                                                                                            // Horizontal canvas offset
let panY               = 0;                                                                                                            // Vertical canvas offset
let isDragging         = false;                                                                                                        // Active pan drag flag
let hasDragged         = false;                                                                                                        // Distinguishes click from drag
let lastMouseX         = 0;                                                                                                            // Previous pointer X
let lastMouseY         = 0;                                                                                                            // Previous pointer Y
const minZoom          = 1;                                                                                                            // Minimum zoom factor
const maxZoom          = 5;                                                                                                            // Maximum zoom factor
const dragThreshold    = 3;                                                                                                            // Minimum pixels for drag detection

// Upload DOM references
let uploadZone         = null;                                                                                                         // Dropzone container
let fileInput          = null;                                                                                                         // Image file input
let uploadContent      = null;                                                                                                         // Default prompt wrapper
let uploadIcon         = null;                                                                                                         // Prompt icon
let uploadTitle        = null;                                                                                                         // Prompt heading
let uploadSubtitle     = null;                                                                                                         // Prompt subtitle
let clearButton        = null;                                                                                                         // Clear image button
let dragCounter        = 0;                                                                                                            // Nested dragenter balance counter

// Refine brush state
let isRefineMode       = false;                                                                                                        // Active brush refinement mode
let brushSize          = 10;                                                                                                           // Canvas-pixel brush diameter
let brushStrokes       = [];                                                                                                           // Pending strokes before applying
let isDrawing          = false;                                                                                                        // Active pointer stroke flag
let currentStroke      = null;                                                                                                         // In-progress stroke polyline
let currentBrushMode   = 'add';                                                                                                        // 'add' or 'remove'

const SUPPORTED_FORMATS = {                                                                                                            // Accepted MIME types
    'image/jpeg': 'JPG',
    'image/jpg':  'JPG',
    'image/png':  'PNG',
    'image/gif':  'GIF',
    'image/webp': 'WEBP',
    'image/bmp':  'BMP',
};
const SUPPORTED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp'];                                                             // Fallback extension check
const MAX_FILE_SIZE        = 16 * 1024 * 1024;                                                                                         // 16 MB upload limit matching backend

document.addEventListener('DOMContentLoaded', () => {                                                                                    // Initialize canvas, upload, and controls
    initCanvas();                                                                                                                      // Setup canvas listeners
    setupEnhancedDragAndDrop();                                                                                                        // Setup image dropzone
    setupToleranceAndProjectControls();                                                                                                // Bind tolerance slider and .mgfd loader
});

/*
setupToleranceAndProjectControls
Wire Flood Fill tolerance slider readout and .mgfd project file loader.

Input:
    None

Output:
    None
*/
function setupToleranceAndProjectControls() {
    const tolSlider = document.getElementById('toleranceSlider');                                                                      // Locate tolerance range input
    const tolValue  = document.getElementById('toleranceValue');                                                                       // Locate numeric readout
    if (tolSlider && tolValue) {                                                                                                       // Sync readout on slide
        tolSlider.addEventListener('input', () => {                                                                                    // Update numeric display
            tolValue.textContent = tolSlider.value;                                                                                    // Render integer value
        });
    }

    const projectInput = document.getElementById('projectFileInput');                                                                  // Locate hidden project file input
    if (projectInput) {                                                                                                                // Load .mgfd JSON on selection
        projectInput.addEventListener('change', (e) => {                                                                               // Handle chosen file
            if (e.target.files && e.target.files.length > 0) {                                                                         // Ensure file selected
                loadProject(e.target.files[0]);                                                                                        // Parse and restore project
                e.target.value = '';                                                                                                   // Allow reloading same file
            }
        });
    }
}

/*
initCanvas
Configure HTML5 canvas interaction listeners for detection, zoom, pan, and brush refinement.

Input:
    None

Output:
    None
*/
function initCanvas() {
    canvas = document.getElementById('imageCanvas');                                                                                   // Locate canvas element
    if (!canvas) return;                                                                                                               // Guard missing element
    ctx = canvas.getContext('2d');                                                                                                     // Request 2D context

    canvas.addEventListener('click', handleCanvasClick);                                                                               // Region detection click
    canvas.addEventListener('wheel', handleWheel, { passive: false });                                                                 // Ctrl+Wheel zoom
    canvas.addEventListener('mousedown', handleMouseDown);                                                                             // Pan start
    canvas.addEventListener('mousemove', handleMouseMove);                                                                             // Pan move
    canvas.addEventListener('mouseup', handleMouseUp);                                                                                 // Pan end
    canvas.addEventListener('mouseleave', handleMouseUp);                                                                              // Pan cancel

    initRefineEventListeners();                                                                                                        // Attach brush refinement listeners
}

/*
setupEnhancedDragAndDrop
Configure drag-and-drop and browse selection for image uploads.

Input:
    None

Output:
    None
*/
function setupEnhancedDragAndDrop() {
    uploadZone     = document.getElementById('uploadZone');                                                                            // Locate dropzone
    fileInput      = document.getElementById('fileInput');                                                                             // Locate hidden file input
    uploadContent  = document.getElementById('uploadContent');                                                                         // Locate prompt content
    uploadIcon     = document.getElementById('uploadIcon');                                                                            // Locate prompt icon
    uploadTitle    = document.getElementById('uploadTitle');                                                                           // Locate prompt title
    uploadSubtitle = document.getElementById('uploadSubtitle');                                                                        // Locate prompt subtitle
    clearButton    = document.getElementById('clearButton');                                                                           // Locate clear button

    if (!uploadZone || !fileInput) return;                                                                                             // Guard missing DOM elements

    uploadZone.addEventListener('dragenter', handleDragEnter);                                                                         // Drag enter visual feedback
    uploadZone.addEventListener('dragover', handleDragOver);                                                                           // Drag over copy cursor
    uploadZone.addEventListener('dragleave', handleDragLeave);                                                                         // Drag leave reset
    uploadZone.addEventListener('drop', handleDrop);                                                                                   // Drop handler

    uploadZone.addEventListener('click', () => {                                                                                       // Trigger file picker on click
        if (!uploadZone.classList.contains('uploading')) {                                                                             // Ignore clicks during active upload
            fileInput.click();                                                                                                         // Open browser dialog
        }
    });

    fileInput.addEventListener('change', handleFileSelect);                                                                            // Handle chosen image file
    document.addEventListener('dragover', (e) => e.preventDefault());                                                                  // Prevent browser file open
    document.addEventListener('drop', (e) => e.preventDefault());                                                                      // Prevent browser file open
}

function handleDragEnter(e) {
    e.preventDefault();                                                                                                                // Suppress default browser drop
    dragCounter++;                                                                                                                     // Track nested enter events
    if (dragCounter === 1) {                                                                                                           // Activate hover state once
        uploadZone.classList.add('drag-over');                                                                                         // Add highlight class
        updateUploadContent('drag-over');                                                                                              // Update prompt copy
    }
}

function handleDragOver(e) {
    e.preventDefault();                                                                                                                // Allow drop target
    e.dataTransfer.dropEffect = 'copy';                                                                                                // Show copy cursor
}

function handleDragLeave(e) {
    e.preventDefault();                                                                                                                // Suppress default browser action
    dragCounter--;                                                                                                                     // Decrement nesting counter
    if (dragCounter === 0) {                                                                                                           // Reset when pointer leaves zone
        uploadZone.classList.remove('drag-over');                                                                                      // Remove highlight class
        updateUploadContent('default');                                                                                                // Restore prompt copy
    }
}

function handleDrop(e) {
    e.preventDefault();                                                                                                                // Suppress default drop open
    dragCounter = 0;                                                                                                                   // Reset nesting counter
    uploadZone.classList.remove('drag-over');                                                                                          // Clear hover class
    const files = e.dataTransfer.files;                                                                                                // Read dropped files
    if (files.length > 0) processFile(files[0]);                                                                                       // Validate and upload first file
}

function handleFileSelect(e) {
    const files = e.target.files;                                                                                                      // Read selected files
    if (files.length > 0) processFile(files[0]);                                                                                       // Validate and upload first file
}

function updateUploadContent(state) {
    if (!uploadTitle || !uploadSubtitle) return;                                                                                       // Guard missing prompt nodes
    if (state === 'drag-over') {                                                                                                       // Hovering with file
        uploadTitle.textContent    = window.I18N.dropImageHere || 'Drop your image here';                                              // Update heading
        uploadSubtitle.textContent = window.I18N.processImmediately || 'We will process your file immediately';                        // Update subtitle
    } else {                                                                                                                           // Default idle prompt
        uploadTitle.textContent    = window.I18N.dropImageHere || 'Drop your image here';                                              // Restore heading
        uploadSubtitle.textContent = window.I18N.clickToBrowse || 'or click to browse files';                                          // Restore subtitle
    }
}

/*
processFile
Validate image type and size, then upload directly to /upload with live progress.

Input:
    file        File            Selected raster image File object.

Output:
    None
*/
function processFile(file) {
    const ext         = (file.name.split('.').pop() || '').toLowerCase();                                                              // Extract file extension fallback
    const validType   = Boolean(SUPPORTED_FORMATS[file.type]) || SUPPORTED_EXTENSIONS.includes(ext);                                   // Validate MIME type or extension

    if (!validType) {                                                                                                                  // Reject unsupported image types
        Utils.showUploadError(
            uploadZone,
            uploadContent,
            window.I18N.unsupportedFormat || 'Unsupported file format',
            `PNG, JPG, GIF, WEBP, BMP`
        );
        return;
    }

    if (file.size > MAX_FILE_SIZE) {                                                                                                   // Reject files over 16 MB
        Utils.showUploadError(
            uploadZone,
            uploadContent,
            window.I18N.fileTooLarge || 'File too large',
            Utils.formatFileSize(MAX_FILE_SIZE)
        );
        return;
    }

    uploadFile(file);                                                                                                                  // Upload immediately with real XHR progress
}

function setProgressRing(pct) {
    const progressText   = document.getElementById('progressText');                                                                    // Locate numeric percentage
    const progressCircle = document.querySelector('.progress-ring-circle');                                                            // Locate SVG ring stroke
    if (progressText) progressText.textContent = `${Math.round(pct)}%`;                                                                // Update percentage text
    if (progressCircle) {                                                                                                              // Update SVG stroke offset
        const circumference                   = 2 * Math.PI * 36;                                                                      // Circle circumference for r=36
        progressCircle.style.strokeDashoffset = circumference - (pct / 100) * circumference;                                           // Map percentage to arc
    }
}

function showUploadProgress(file) {
    uploadZone.classList.add('uploading');                                                                                             // Mark active upload
    uploadZone.classList.remove('success', 'error');                                                                                   // Clear prior status

    const contentEl  = document.getElementById('uploadContent');                                                                       // Locate default prompt
    const progressEl = document.getElementById('uploadProgress');                                                                      // Locate progress block
    const successEl  = document.getElementById('uploadSuccess');                                                                       // Locate success block
    const errorEl    = document.getElementById('uploadError');                                                                         // Locate error block
    const msgEl      = document.getElementById('progressMessage');                                                                     // Locate status message

    if (contentEl) contentEl.classList.add('hidden');                                                                                  // Hide prompt
    if (successEl) { successEl.classList.add('hidden'); successEl.classList.remove('flex'); }                                          // Hide success
    if (errorEl) { errorEl.classList.add('hidden'); errorEl.classList.remove('flex'); }                                                // Hide error
    if (progressEl) { progressEl.classList.remove('hidden'); progressEl.classList.add('flex'); }                                       // Reveal progress ring

    setProgressRing(0);                                                                                                                // Reset progress ring
    if (msgEl) {                                                                                                                       // Display localized upload message
        msgEl.textContent = (window.I18N.uploadingFile || 'Uploading {filename}...').replace('{filename}', file.name);
    }
}

function showUploadSuccess(file) {
    uploadZone.classList.remove('uploading', 'error');                                                                                 // Clear active upload state
    uploadZone.classList.add('success');                                                                                               // Mark success

    const progressEl = document.getElementById('uploadProgress');                                                                      // Locate progress block
    const successEl  = document.getElementById('uploadSuccess');                                                                       // Locate success block
    const fileNameEl = document.getElementById('uploadedFileName');                                                                    // Locate filename label

    if (progressEl) { progressEl.classList.add('hidden'); progressEl.classList.remove('flex'); }                                       // Hide progress ring
    if (successEl) { successEl.classList.remove('hidden'); successEl.classList.add('flex'); }                                          // Reveal success badge
    if (fileNameEl) fileNameEl.textContent = `${file.name} (${Utils.formatFileSize(file.size)})`;                                      // Show filename and size
}

function resetUpload() {
    if (uploadZone) uploadZone.classList.remove('uploading', 'success', 'error', 'drag-over');                                         // Clear dropzone state classes

    const contentEl  = document.getElementById('uploadContent');                                                                       // Locate default prompt
    const progressEl = document.getElementById('uploadProgress');                                                                      // Locate progress block
    const successEl  = document.getElementById('uploadSuccess');                                                                       // Locate success block
    const errorEl    = document.getElementById('uploadError');                                                                         // Locate error block

    if (contentEl) contentEl.classList.remove('hidden');                                                                               // Restore default prompt
    if (progressEl) { progressEl.classList.add('hidden'); progressEl.classList.remove('flex'); }                                       // Hide progress
    if (successEl) { successEl.classList.add('hidden'); successEl.classList.remove('flex'); }                                          // Hide success
    if (errorEl) { errorEl.classList.add('hidden'); errorEl.classList.remove('flex'); }                                                // Hide error

    if (fileInput) fileInput.value = '';                                                                                               // Reset input selection
    if (clearButton) clearButton.classList.add('hidden');                                                                              // Hide clear button

    updateUploadContent('default');                                                                                                    // Restore prompt strings
    dragCounter = 0;                                                                                                                   // Reset drag counter
}

/*
clearUpload
Reset workspace completely back to the image upload dropzone.

Input:
    None

Output:
    None
*/
function clearUpload() {
    if (isRefineMode) exitRefineMode();                                                                                                // Exit refinement if active
    resetUpload();                                                                                                                     // Reset dropzone state

    detectedRegions    = [];                                                                                                           // Clear confirmed regions
    tempRegion         = null;                                                                                                         // Clear pending region
    currentRegionIndex = 0;                                                                                                            // Reset region numbering
    currentImage       = null;                                                                                                         // Drop loaded image
    currentFilename    = null;                                                                                                         // Clear server filename

    if (canvas && ctx) ctx.clearRect(0, 0, canvas.width, canvas.height);                                                               // Clear canvas surface

    const uploadSection = document.getElementById('uploadSection');                                                                    // Locate upload workspace
    const imageSection  = document.getElementById('imageSection');                                                                     // Locate editor workspace
    if (uploadSection) {                                                                                                               // Show upload section
        uploadSection.style.display = '';                                                                                              // Clear inline display
        uploadSection.classList.remove('hidden');                                                                                      // Reveal section
    }
    if (imageSection) imageSection.classList.add('hidden');                                                                            // Hide editor workspace

    updateRegionsList();                                                                                                               // Hide regions display
    updateActionButtonsState();                                                                                                        // Disable workspace action buttons
}

function updateActionButtonsState() {
    const hasTemp    = Boolean(tempRegion && tempRegion.contour_points && tempRegion.contour_points.length > 0);                       // Pending region present
    const hasRegions = detectedRegions.length > 0;                                                                                     // Confirmed regions present

    const addBtn     = document.getElementById('addRegionBtn');                                                                        // Confirm region button
    const refineBtn  = document.getElementById('refineModeToggle');                                                                    // Brush refine toggle
    const clearBtn   = document.getElementById('clearBtn');                                                                            // Clear all button
    const saveBtn    = document.getElementById('saveBtn');                                                                             // Export all button
    const sendBtn    = document.getElementById('sendToCloudBtn');                                                                      // Pipeline handoff button
    const projectBtn = document.getElementById('saveProjectBtn');                                                                      // Save .mgfd project button

    if (addBtn) addBtn.disabled = !hasTemp;                                                                                            // Enable when temp region exists
    if (refineBtn) refineBtn.disabled = !hasTemp && !isRefineMode;                                                                     // Require active temp region to refine
    if (clearBtn) clearBtn.disabled = !hasRegions && !hasTemp;                                                                         // Enable if anything to clear
    if (saveBtn) saveBtn.disabled = !hasRegions;                                                                                       // Enable export when regions exist
    if (sendBtn) sendBtn.disabled = !hasRegions;                                                                                       // Enable handoff when regions exist
    if (projectBtn) projectBtn.disabled = !hasRegions;                                                                                 // Enable project export when regions exist
}

/*
uploadFile
Transmit the selected image to /upload using real progress tracking.

Input:
    file        File            Optional File object (defaults to #fileInput selection).

Output:
    None
*/
async function uploadFile(file) {
    const targetFile = file || (fileInput && fileInput.files[0]);                                                                      // Resolve file reference
    if (!targetFile) {                                                                                                                 // Guard missing selection
        showAlert(window.I18N.pleaseSelectFile || 'Please select a file', 'error');                                                    // Warn user
        return;
    }

    showUploadProgress(targetFile);                                                                                                    // Show progress indicator

    const formData = new FormData();                                                                                                   // Build multipart payload
    formData.append('file', targetFile);                                                                                               // Attach image file

    try {                                                                                                                              // Upload with real progress callback
        const data = await Utils.uploadWithProgress(`${BASE_URL}/upload`, formData, setProgressRing);                                  // Await server response
        if (data.success) {                                                                                                            // Handle successful upload
            currentFilename = data.filename;                                                                                           // Save server filename
            showUploadSuccess(targetFile);                                                                                             // Briefly show success badge
            if (clearButton) clearButton.classList.remove('hidden');                                                                   // Enable clear link
            loadImage(data.url);                                                                                                       // Load image into canvas workspace
            showAlert(window.I18N.imageUploadedSuccessfully || 'Image uploaded successfully', 'success');                              // Notify user

            const uploadSection = document.getElementById('uploadSection');                                                            // Locate upload section
            if (uploadSection) uploadSection.classList.add('hidden');                                                                  // Hide upload section once workspace opens
        } else {                                                                                                                       // Surface server validation failure
            Utils.showUploadError(uploadZone, uploadContent, window.I18N.errorTitle || 'Error', data.error || 'Upload failed');
            showAlert(data.error || 'Upload failed', 'error');
        }
    } catch (error) {                                                                                                                  // Surface network or 413 errors
        const msg = `${window.I18N.errorUploadingFile || 'Error uploading file:'} ${error.message}`;                                   // Format error text
        Utils.showUploadError(uploadZone, uploadContent, window.I18N.errorTitle || 'Error', error.message);                            // Update dropzone error UI
        showAlert(msg, 'error');                                                                                                       // Show toast alert
    }
}

/*
loadImage
Load an uploaded image URL into the interactive workspace canvas.

Input:
    url         string          URL of the uploaded image resource.

Output:
    None
*/
function loadImage(url) {
    const img  = new Image();                                                                                                          // Create image loader
    img.onload = function () {                                                                                                         // Fit canvas once dimensions arrive
        currentImage    = img;                                                                                                         // Store loaded image
        const maxWidth  = 800;                                                                                                         // Maximum display width
        const maxHeight = 600;                                                                                                         // Maximum display height
        let { width, height } = img;                                                                                                   // Initial natural dimensions

        if (width > maxWidth || height > maxHeight) {                                                                                  // Downscale proportionally inside workspace
            const ratio = Math.min(maxWidth / width, maxHeight / height);                                                              // Aspect-preserving ratio
            width      *= ratio;                                                                                                       // Scaled width
            height     *= ratio;                                                                                                       // Scaled height
        }

        canvas.width  = width;                                                                                                         // Resize canvas backing buffer
        canvas.height = height;                                                                                                        // Resize canvas backing buffer

        zoomLevel = 1;                                                                                                                 // Reset zoom
        centerImage();                                                                                                                 // Center image
        updateZoomDisplay();                                                                                                           // Update zoom readout
        redrawCanvas();                                                                                                                // Paint image and regions

        const imageSection = document.getElementById('imageSection');                                                                  // Locate workspace section
        if (imageSection) imageSection.classList.remove('hidden');                                                                     // Reveal workspace
        updateActionButtonsState();                                                                                                    // Sync toolbar button states
    };
    img.src = url;                                                                                                                     // Start image fetch
}

// Zoom and pan handlers
function handleWheel(event) {
    if (!event.ctrlKey) return;                                                                                                        // Require Ctrl+Wheel to zoom
    event.preventDefault();                                                                                                            // Suppress page scroll

    const rect          = canvas.getBoundingClientRect();                                                                              // Query canvas screen bounds
    const mouseX        = event.clientX - rect.left;                                                                                   // Pointer X relative to canvas
    const mouseY        = event.clientY - rect.top;                                                                                    // Pointer Y relative to canvas
    const wheel         = event.deltaY < 0 ? 1 : -1;                                                                                   // Zoom direction
    const zoom          = Math.exp(wheel * 0.1);                                                                                       // Exponential zoom factor
    const newZoom       = zoomLevel * zoom;                                                                                            // Candidate zoom level
    if (newZoom < minZoom || newZoom > maxZoom) return;                                                                                // Enforce zoom bounds

    panX      = mouseX - (mouseX - panX) * zoom;                                                                                       // Keep zoom anchored under pointer
    panY      = mouseY - (mouseY - panY) * zoom;                                                                                       // Keep zoom anchored under pointer
    zoomLevel = newZoom;                                                                                                               // Commit zoom level

    applyPanLimits();                                                                                                                  // Clamp pan inside canvas
    updateZoomDisplay();                                                                                                               // Update zoom readout
    redrawCanvas();                                                                                                                    // Repaint canvas
}

function handleMouseDown(event) {
    if (event.ctrlKey || event.button === 1) {                                                                                         // Start pan on Ctrl+Drag or middle button
        isDragging          = true;                                                                                                    // Enable drag state
        hasDragged          = false;                                                                                                   // Reset movement tracker
        lastMouseX          = event.clientX;                                                                                           // Record start X
        lastMouseY          = event.clientY;                                                                                           // Record start Y
        canvas.style.cursor = 'grabbing';                                                                                              // Show grabbing cursor
        event.preventDefault();                                                                                                        // Suppress selection
    }
}

function handleMouseMove(event) {
    if (isDragging) {                                                                                                                  // Update pan offset while dragging
        const deltaX = event.clientX - lastMouseX;                                                                                     // Horizontal delta
        const deltaY = event.clientY - lastMouseY;                                                                                     // Vertical delta
        if (Math.hypot(deltaX, deltaY) > dragThreshold) hasDragged = true;                                                             // Mark intentional drag

        panX       += deltaX;                                                                                                          // Apply pan delta
        panY       += deltaY;                                                                                                          // Apply pan delta
        applyPanLimits();                                                                                                              // Clamp pan bounds
        lastMouseX  = event.clientX;                                                                                                   // Update last X
        lastMouseY  = event.clientY;                                                                                                   // Update last Y
        redrawCanvas();                                                                                                                // Repaint canvas
    }
}

function handleMouseUp() {
    if (isDragging) {                                                                                                                  // End active pan drag
        isDragging          = false;                                                                                                   // Clear drag flag
        canvas.style.cursor = 'crosshair';                                                                                             // Restore crosshair cursor
        setTimeout(() => { hasDragged = false; }, 50);                                                                                 // Delay reset past click event
    }
}

function zoomIn() {
    const newZoom = zoomLevel * 1.2;                                                                                                   // Step up zoom
    if (newZoom <= maxZoom) {                                                                                                          // Enforce upper bound
        zoomLevel = newZoom;                                                                                                           // Commit zoom
        if (Math.abs(zoomLevel - 1) < 0.01) centerImage(); else applyPanLimits();                                                      // Clamp pan
        updateZoomDisplay();                                                                                                           // Update readout
        redrawCanvas();                                                                                                                // Repaint
    }
}

function zoomOut() {
    const newZoom = zoomLevel / 1.2;                                                                                                   // Step down zoom
    if (newZoom >= minZoom) {                                                                                                          // Enforce lower bound
        zoomLevel = newZoom;                                                                                                           // Commit zoom
        if (Math.abs(zoomLevel - 1) < 0.01) centerImage(); else applyPanLimits();                                                      // Clamp pan
        updateZoomDisplay();                                                                                                           // Update readout
        redrawCanvas();                                                                                                                // Repaint
    }
}

function resetZoom() {
    zoomLevel = 1;                                                                                                                     // Reset to 100%
    centerImage();                                                                                                                     // Re-center image
    updateZoomDisplay();                                                                                                               // Update readout
    redrawCanvas();                                                                                                                    // Repaint
}

function centerImage() {
    if (!currentImage) return;                                                                                                         // Guard missing image
    const imageAspect  = currentImage.width / currentImage.height;                                                                     // Source aspect ratio
    const canvasAspect = canvas.width / canvas.height;                                                                                 // Canvas aspect ratio
    let imageDisplayWidth, imageDisplayHeight;                                                                                         // Fitted dimensions

    if (imageAspect > canvasAspect) {                                                                                                  // Fit by width
        imageDisplayWidth  = canvas.width;
        imageDisplayHeight = canvas.width / imageAspect;
    } else {                                                                                                                           // Fit by height
        imageDisplayHeight = canvas.height;
        imageDisplayWidth  = canvas.height * imageAspect;
    }

    panX = (canvas.width - imageDisplayWidth * zoomLevel) / 2;                                                                         // Center horizontally
    panY = (canvas.height - imageDisplayHeight * zoomLevel) / 2;                                                                       // Center vertically
    applyPanLimits();                                                                                                                  // Clamp pan bounds
}

function updateZoomDisplay() {
    const zoomEl = document.getElementById('zoomLevel');                                                                               // Locate zoom readout
    if (zoomEl) zoomEl.textContent = Math.round(zoomLevel * 100) + '%';                                                                // Render percentage
}

function applyPanLimits() {
    if (!currentImage) return;                                                                                                         // Guard missing image
    const imageAspect  = currentImage.width / currentImage.height;                                                                     // Source aspect ratio
    const canvasAspect = canvas.width / canvas.height;                                                                                 // Canvas aspect ratio
    let imageDisplayWidth, imageDisplayHeight;                                                                                         // Fitted dimensions

    if (imageAspect > canvasAspect) {                                                                                                  // Fit by width
        imageDisplayWidth  = canvas.width;
        imageDisplayHeight = canvas.width / imageAspect;
    } else {                                                                                                                           // Fit by height
        imageDisplayHeight = canvas.height;
        imageDisplayWidth  = canvas.height * imageAspect;
    }

    const scaledWidth  = imageDisplayWidth * zoomLevel;                                                                                // Scaled display width
    const scaledHeight = imageDisplayHeight * zoomLevel;                                                                               // Scaled display height
    let minPanX, maxPanX, minPanY, maxPanY;                                                                                            // Pan clamp bounds

    if (scaledWidth <= canvas.width) {                                                                                                 // Center horizontally when smaller
        minPanX = maxPanX = (canvas.width - scaledWidth) / 2;
    } else {                                                                                                                           // Clamp inside scaled image width
        maxPanX = 0;
        minPanX = canvas.width - scaledWidth;
    }

    if (scaledHeight <= canvas.height) {                                                                                               // Center vertically when smaller
        minPanY = maxPanY = (canvas.height - scaledHeight) / 2;
    } else {                                                                                                                           // Clamp inside scaled image height
        maxPanY = 0;
        minPanY = canvas.height - scaledHeight;
    }

    panX = Math.max(minPanX, Math.min(maxPanX, panX));                                                                                 // Clamp X offset
    panY = Math.max(minPanY, Math.min(maxPanY, panY));                                                                                 // Clamp Y offset
}

// Canvas rendering
function redrawCanvas() {
    if (!currentImage) return;                                                                                                         // Guard unloaded canvas
    drawAllRegions();                                                                                                                  // Paint image and confirmed regions
    if (tempRegion) drawTempRegion(tempRegion);                                                                                        // Paint active unconfirmed contour
    if (isRefineMode) drawRefineElements();                                                                                            // Paint pending brush strokes
}

function drawAllRegions() {
    if (!currentImage) return;                                                                                                         // Guard unloaded canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);                                                                                  // Clear frame

    ctx.save();                                                                                                                        // Push transform stack
    ctx.translate(panX, panY);                                                                                                         // Apply pan offset
    ctx.scale(zoomLevel, zoomLevel);                                                                                                   // Apply zoom scale

    ctx.drawImage(currentImage, 0, 0, canvas.width, canvas.height);                                                                    // Draw raster backdrop

    const scaleX = canvas.width;                                                                                                       // Normalized X multiplier
    const scaleY = canvas.height;                                                                                                      // Normalized Y multiplier

    detectedRegions.forEach((region) => {                                                                                              // Render visible confirmed contours
        if (!region.visible || !region.contour_points || region.contour_points.length === 0) return;                                   // Skip hidden or empty regions

        ctx.beginPath();                                                                                                               // Begin polygon path
        ctx.strokeStyle = region.color;                                                                                                // Assign region color
        ctx.lineWidth   = 2 / zoomLevel;                                                                                               // Maintain consistent screen stroke width

        region.contour_points.forEach((point, i) => {                                                                                  // Trace polygon vertices
            const x = point.x * scaleX;                                                                                                // Convert to canvas X
            const y = point.y * scaleY;                                                                                                // Convert to canvas Y
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);                                                                      // Move or draw segment
        });

        ctx.closePath();                                                                                                               // Close contour loop
        ctx.stroke();                                                                                                                  // Stroke contour
    });

    ctx.restore();                                                                                                                     // Pop transform stack
}

function drawTempRegion(data) {
    if (!currentImage || !data || !data.contour_points || data.contour_points.length === 0) return;                                    // Guard missing temporary contour

    ctx.save();                                                                                                                        // Push transform stack
    ctx.translate(panX, panY);                                                                                                         // Apply pan offset
    ctx.scale(zoomLevel, zoomLevel);                                                                                                   // Apply zoom scale

    ctx.beginPath();                                                                                                                   // Begin temporary contour path
    ctx.strokeStyle = data.color;                                                                                                      // Use assigned region color
    ctx.lineWidth   = 3 / zoomLevel;                                                                                                   // Emphasize unconfirmed contour
    ctx.setLineDash([5 / zoomLevel, 5 / zoomLevel]);                                                                                   // Dashed line preview

    data.contour_points.forEach((point, i) => {                                                                                        // Trace temporary vertices
        const x = point.x * canvas.width;                                                                                              // Convert to canvas X
        const y = point.y * canvas.height;                                                                                             // Convert to canvas Y
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);                                                                          // Move or draw segment
    });

    ctx.closePath();                                                                                                                   // Close loop
    ctx.stroke();                                                                                                                      // Draw dashed contour
    ctx.setLineDash([]);                                                                                                               // Reset dash state
    ctx.restore();                                                                                                                     // Pop transform stack
}

// Region detection and management
function handleCanvasClick(event) {
    if (isRefineMode) {                                                                                                                // Suppress Flood Fill detection during brush mode
        handleRefineCanvasClick(event);                                                                                                // Delegate modifier update
        return;
    }
    if (!currentImage || !currentFilename || isDragging || hasDragged) return;                                                         // Ignore clicks while panning

    const rect    = canvas.getBoundingClientRect();                                                                                    // Locate canvas bounds
    const canvasX = event.clientX - rect.left;                                                                                         // Canvas click X
    const canvasY = event.clientY - rect.top;                                                                                          // Canvas click Y
    const imageX  = (canvasX - panX) / zoomLevel;                                                                                      // Un-pan and un-zoom X
    const imageY  = (canvasY - panY) / zoomLevel;                                                                                      // Un-pan and un-zoom Y
    const x       = Math.floor(imageX * (currentImage.width / canvas.width));                                                          // Map to original pixel X
    const y       = Math.floor(imageY * (currentImage.height / canvas.height));                                                        // Map to original pixel Y

    if (x >= 0 && x < currentImage.width && y >= 0 && y < currentImage.height) {                                                       // Ensure seed inside image bounds
        detectRegion(x, y);                                                                                                            // Request Flood Fill segmentation
    }
}

/*
detectRegion
Request single-click adaptive Flood Fill contour detection from /detect_region.

Input:
    x           number          Pixel X seed coordinate.
    y           number          Pixel Y seed coordinate.

Output:
    None
*/
function detectRegion(x, y) {
    const tolEl     = document.getElementById('toleranceSlider');                                                                      // Read tolerance slider
    const tolerance = tolEl ? parseInt(tolEl.value, 10) || 30 : 30;                                                                    // Fallback to 30 if absent

    if (window.showGlobalLoading) window.showGlobalLoading(window.I18N.detectingRegions || 'Detecting regions...');                    // Show loading spinner

    fetch(`${BASE_URL}/detect_region`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
            filename:  currentFilename,
            x:         x,
            y:         y,
            tolerance: tolerance,
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();                                                                  // Hide loading spinner
            if (data.success) {                                                                                                        // Store detected temporary contour
                tempRegion                         = data;
                tempRegion.color                   = regionColors[currentRegionIndex % regionColors.length];
                tempRegion.id                      = Date.now();
                tempRegion.name                    = `${window.I18N.regionPrefix || 'Region'} ${currentRegionIndex + 1}`;
                tempRegion.targetPointsCount       = tempRegion.contour_points.length;
                tempRegion.original_contour_points = [...tempRegion.contour_points];
                tempRegion.smoothing               = 100;

                redrawCanvas();                                                                                                        // Paint dashed preview
                updateActionButtonsState();                                                                                            // Enable Add Region & Refine
                showAlert(
                    (window.I18N.tempRegionDetected || 'Temporary region detected with {count} points. Click "Add Region" to confirm.')
                        .replace('{count}', data.contour_points.length),
                    'success'
                );
            } else {                                                                                                                   // Report detection failure
                showAlert(data.error || 'Could not detect region', 'error');
            }
        })
        .catch((error) => {                                                                                                            // Handle network error
            if (window.hideGlobalLoading) window.hideGlobalLoading();                                                                  // Hide loading spinner
            showAlert(`${window.I18N.errorDetecting || 'Error detecting region:'} ${error.message}`, 'error');
        });
}

function addRegion() {
    if (!tempRegion) return;                                                                                                           // Require pending region

    tempRegion.visible                 = true;                                                                                         // Visible by default
    tempRegion.original_contour_points = [...tempRegion.contour_points];                                                               // Preserve full-resolution vertices
    tempRegion.targetPointsCount       = tempRegion.contour_points.length;                                                             // Sync target count
    tempRegion.smoothing               = 100;                                                                                          // 100% initial retention
    const addedName                    = tempRegion.name;                                                                              // Capture name for notification

    detectedRegions.push(tempRegion);                                                                                                  // Store confirmed region
    currentRegionIndex++;                                                                                                              // Advance region index
    tempRegion = null;                                                                                                                 // Clear temporary selection

    if (isRefineMode) {                                                                                                                // Exit refinement mode cleanly after confirming
        exitRefineMode();
        showFloatingNotification(
            (window.I18N.regionAddedExited || 'Region "{name}" added successfully! Exited refinement mode to detect new regions.').replace('{name}', addedName),
            'success'
        );
    } else {
        showFloatingNotification(
            (window.I18N.regionAdded || 'Region "{name}" added successfully!').replace('{name}', addedName),
            'success'
        );
    }

    updateRegionsList();                                                                                                               // Rebuild region cards
    redrawCanvas();                                                                                                                    // Repaint confirmed regions
    updateActionButtonsState();                                                                                                        // Sync toolbar buttons
}

/*
calculateRegionMetrics
Compute area, closed perimeter, and centroid of a region using normalized coordinates.

Input:
    region      Object          Region descriptor with contour_points array.

Output:
    metrics     Object          { area, perimeter, centroidX, centroidY }.
*/
function calculateRegionMetrics(region) {
    const pts = region && region.contour_points ? region.contour_points : [];                                                          // Extract contour vertices
    const n   = pts.length;                                                                                                            // Vertex count
    if (n < 3) {                                                                                                                       // Guard degenerate contours
        return { area: 0, perimeter: 0, centroidX: 0, centroidY: 0 };                                                                  // Return zeroed metrics
    }

    let signedSum = 0;                                                                                                                 // Twice signed shoelace area
    let perimeter = 0;                                                                                                                 // Closed perimeter accumulator
    let cxSum     = 0;                                                                                                                 // Centroid X numerator
    let cySum     = 0;                                                                                                                 // Centroid Y numerator

    for (let i = 0; i < n; i++) {                                                                                                      // Sum edge terms
        const p0    = pts[i];                                                                                                          // Current vertex
        const p1    = pts[(i + 1) % n];                                                                                                // Next vertex
        const y0    = 1.0 - p0.y;                                                                                                      // Convert to Cartesian Y-up
        const y1    = 1.0 - p1.y;                                                                                                      // Convert to Cartesian Y-up
        const cross = p0.x * y1 - p1.x * y0;                                                                                           // Cross product term
        perimeter  += Math.hypot(p1.x - p0.x, y1 - y0);                                                                                // Accumulate Euclidean edge length
        signedSum  += cross;                                                                                                           // Accumulate area term
        cxSum      += (p0.x + p1.x) * cross;                                                                                           // Accumulate X moment
        cySum      += (y0 + y1) * cross;                                                                                               // Accumulate Y moment
    }

    const area = Math.abs(signedSum) * 0.5;                                                                                            // Polygon area
    let cx     = 0;                                                                                                                    // Centroid X
    let cy     = 0;                                                                                                                    // Centroid Y
    if (Math.abs(signedSum) > 1e-12) {                                                                                                 // Non-degenerate centroid
        cx = cxSum / (3.0 * signedSum);
        cy = cySum / (3.0 * signedSum);
    } else {                                                                                                                           // Mean vertex fallback
        cx = pts.reduce((acc, p) => acc + p.x, 0) / n;
        cy = pts.reduce((acc, p) => acc + (1.0 - p.y), 0) / n;
    }

    return { area, perimeter, centroidX: cx, centroidY: cy };                                                                          // Return computed summary
}

function updateRegionsList() {
    const regionsList    = document.getElementById('regionsList');                                                                     // Locate cards grid
    const regionsDisplay = document.getElementById('regionsDisplay');                                                                  // Locate regions section
    if (!regionsList || !regionsDisplay) return;                                                                                       // Guard missing DOM elements

    if (detectedRegions.length === 0) {                                                                                                // Hide panel when no regions exist
        regionsDisplay.classList.add('hidden');                                                                                        // Collapse section
        regionsList.innerHTML = '';                                                                                                    // Clear cards
        return;
    }

    regionsDisplay.classList.remove('hidden');                                                                                         // Show regions panel

    regionsList.innerHTML = detectedRegions.map((region, index) => {                                                                   // Render Light/Dark aware region cards
        const pointCount    = region.contour_points ? region.contour_points.length : 0;                                                // Active vertex count
        const maxPts        = region.original_contour_points ? region.original_contour_points.length : pointCount;                     // Original vertex count
        const smoothingPct  = (region.smoothing !== undefined ? region.smoothing : 100).toFixed(2);                                    // Retention percentage
        const safeName      = Utils.escapeHtml(region.name);                                                                           // Escape region label
        const metrics       = calculateRegionMetrics(region);                                                                          // Live geometric metrics
        const toggleTitle   = Utils.escapeHtml(region.visible ? (window.I18N.hideRegion || 'Hide region') : (window.I18N.showRegion || 'Show region'));
        const exportTitle   = Utils.escapeHtml(window.I18N.exportRegion || 'Export region');
        const deleteTitle   = Utils.escapeHtml(window.I18N.deleteRegion || 'Delete region');

        return `
            <div class="bg-slate-50 dark:bg-surface-darkCard rounded-2xl border ${region.visible ? 'border-slate-200 dark:border-slate-700' : 'border-slate-200/60 dark:border-slate-800 opacity-60'} overflow-hidden shadow-md dark:shadow-xl hover:border-sky-400/50 transition-all flex flex-col h-full group">
                <!-- Header -->
                <div class="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-white dark:bg-surface-darkElevated">
                    <div class="flex items-center gap-3 min-w-0">
                        <div class="w-3 h-3 rounded-full shrink-0" style="background: ${region.color}; box-shadow: 0 0 10px ${region.color}80;"></div>
                        <h4 class="font-bold text-slate-900 dark:text-white truncate max-w-[140px] md:max-w-[180px]" title="${safeName}">${safeName}</h4>
                    </div>
                    <span class="text-xs font-mono bg-slate-100 dark:bg-surface-darkCard border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 px-2.5 py-1 rounded-md shrink-0">${pointCount} pts</span>
                </div>

                <!-- Body -->
                <div class="p-4 flex-1 space-y-4">
                    <div>
                        <div class="flex items-center justify-between mb-3 text-sm">
                            <span class="text-slate-600 dark:text-slate-400 font-medium"><i class="fas fa-compress-arrows-alt text-sky-600 dark:text-sky-400/80 mr-1.5" aria-hidden="true"></i> ${Utils.escapeHtml(window.I18N.nodeRetention || 'Node Retention')}</span>
                            <span id="smoothing-val-${index}" class="font-mono text-sky-700 dark:text-sky-300 bg-sky-100 dark:bg-sky-500/10 px-2 py-0.5 rounded">${smoothingPct}%</span>
                        </div>

                        <div class="flex items-center gap-4">
                            <input type="range" id="regionDensity_${index}" class="flex-1 accent-sky-600 dark:accent-sky-400 h-1.5 bg-slate-200 dark:bg-slate-700 rounded-lg appearance-none cursor-pointer"
                                min="1" max="100" step="0.01" value="${region.smoothing || 100}"
                                oninput="document.getElementById('smoothing-val-${index}').textContent = parseFloat(this.value).toFixed(2) + '%'"
                                onchange="applyRegionSmoothingPercentage(${index}, this.value)">

                            <div class="flex items-center gap-1.5 bg-white dark:bg-surface-darkCanvas px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-700">
                                <input type="number" id="regionDensityExact_${index}"
                                    class="w-14 bg-transparent text-center text-slate-900 dark:text-white font-mono text-sm outline-none [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
                                    min="3" max="${maxPts}"
                                    value="${region.targetPointsCount || pointCount}"
                                    onchange="applyRegionSmoothingExact(${index}, this.value)">
                                <span class="text-xs text-slate-500 font-medium">${Utils.escapeHtml(window.I18N.nodesText || 'nodes')}</span>
                            </div>
                        </div>
                    </div>

                    <!-- Live Geometric Metrics -->
                    <div class="grid grid-cols-3 gap-2 pt-3 border-t border-slate-200 dark:border-slate-800 text-center font-mono text-[11px]">
                        <div class="rounded-lg bg-white dark:bg-surface-darkCanvas p-2 border border-slate-200 dark:border-slate-800">
                            <div class="text-[10px] text-slate-500 uppercase">${Utils.escapeHtml(window.I18N.areaLabel || 'Area')}</div>
                            <div class="text-slate-900 dark:text-white font-semibold mt-0.5">${metrics.area.toFixed(4)}</div>
                        </div>
                        <div class="rounded-lg bg-white dark:bg-surface-darkCanvas p-2 border border-slate-200 dark:border-slate-800">
                            <div class="text-[10px] text-slate-500 uppercase">${Utils.escapeHtml(window.I18N.perimeterLabel || 'Perimeter')}</div>
                            <div class="text-slate-900 dark:text-white font-semibold mt-0.5">${metrics.perimeter.toFixed(4)}</div>
                        </div>
                        <div class="rounded-lg bg-white dark:bg-surface-darkCanvas p-2 border border-slate-200 dark:border-slate-800">
                            <div class="text-[10px] text-slate-500 uppercase">${Utils.escapeHtml(window.I18N.centroidLabel || 'Centroid')}</div>
                            <div class="text-slate-900 dark:text-white font-semibold mt-0.5">${metrics.centroidX.toFixed(2)}, ${metrics.centroidY.toFixed(2)}</div>
                        </div>
                    </div>
                </div>

                <!-- Actions -->
                <div class="grid grid-cols-3 divide-x divide-slate-200 dark:divide-slate-800 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-surface-darkElevated">
                    <button type="button" class="py-3 flex items-center justify-center text-slate-500 hover:text-slate-900 dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5 transition-colors ${region.visible ? 'text-sky-600 dark:text-sky-400' : ''}"
                        onclick="toggleRegion(${index})" title="${toggleTitle}" aria-label="${toggleTitle}">
                        <i class="fas ${region.visible ? 'fa-eye' : 'fa-eye-slash'}" aria-hidden="true"></i>
                    </button>
                    <button type="button" class="py-3 flex items-center justify-center text-slate-500 hover:text-teal-600 dark:hover:text-teal-400 hover:bg-teal-50 dark:hover:bg-teal-400/10 transition-colors"
                        onclick="exportSingleRegion(${index})" title="${exportTitle}" aria-label="${exportTitle}">
                        <i class="fas fa-download" aria-hidden="true"></i>
                    </button>
                    <button type="button" class="py-3 flex items-center justify-center text-slate-500 hover:text-red-600 dark:hover:text-red-400 hover:bg-red-50 dark:hover:bg-red-400/10 transition-colors"
                        onclick="deleteRegion(${index})" title="${deleteTitle}" aria-label="${deleteTitle}">
                        <i class="fas fa-trash-alt" aria-hidden="true"></i>
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

function applyRegionSmoothingPercentage(index, percentage) {
    if (index < 0 || index >= detectedRegions.length) return;                                                                          // Guard invalid index
    const region           = detectedRegions[index];                                                                                   // Target region
    const targetPercentage = parseFloat(percentage);                                                                                   // Target percentage
    const maxPoints        = region.original_contour_points ? region.original_contour_points.length : region.contour_points.length;

    region.smoothing         = parseFloat(targetPercentage.toFixed(2));                                                                // Save percentage
    region.targetPointsCount = Math.max(3, Math.floor(maxPoints * (targetPercentage / 100)));                                          // Compute target count

    if (targetPercentage < 100) {                                                                                                      // Resample contour uniformly
        region.contour_points = simplifyRegionContour(region.original_contour_points, region.targetPointsCount);
    } else {                                                                                                                           // Restore original vertices
        region.contour_points = [...region.original_contour_points];
    }

    updateRegionsList();                                                                                                               // Refresh cards and metrics
    redrawCanvas();                                                                                                                    // Repaint contour
}

function applyRegionSmoothingExact(index, exactValue) {
    if (index < 0 || index >= detectedRegions.length) return;                                                                          // Guard invalid index
    const region    = detectedRegions[index];                                                                                          // Target region
    const maxPoints = region.original_contour_points ? region.original_contour_points.length : region.contour_points.length;

    let targetPoints = parseInt(exactValue, 10);                                                                                       // Parse node count
    if (isNaN(targetPoints) || targetPoints < 3) targetPoints = 3;                                                                     // Floor at 3 vertices
    if (targetPoints > maxPoints) targetPoints = maxPoints;                                                                            // Cap at original count

    region.targetPointsCount = targetPoints;                                                                                           // Save exact node count
    region.smoothing         = parseFloat(((targetPoints / maxPoints) * 100).toFixed(2));                                              // Sync percentage

    if (targetPoints < maxPoints) {                                                                                                    // Resample uniformly
        region.contour_points = simplifyRegionContour(region.original_contour_points, region.targetPointsCount);
    } else {                                                                                                                           // Restore original vertices
        region.contour_points = [...region.original_contour_points];
    }

    updateRegionsList();                                                                                                               // Refresh cards and metrics
    redrawCanvas();                                                                                                                    // Repaint contour
}

function toggleRegion(index) {
    if (index >= 0 && index < detectedRegions.length) {                                                                                // Toggle visibility flag
        detectedRegions[index].visible = !detectedRegions[index].visible;
        updateRegionsList();
        redrawCanvas();
    }
}

function deleteRegion(index) {
    if (index >= 0 && index < detectedRegions.length) {                                                                                // Remove region from list
        const regionName = detectedRegions[index].name;
        detectedRegions.splice(index, 1);
        updateRegionsList();
        redrawCanvas();
        updateActionButtonsState();
        showFloatingNotification((window.I18N.regionDeleted || 'Region "{name}" deleted.').replace('{name}', regionName), 'info');
    }
}

function clearAllRegions() {
    detectedRegions    = [];                                                                                                           // Clear region array
    tempRegion         = null;                                                                                                         // Clear pending selection
    currentRegionIndex = 0;                                                                                                            // Reset numbering
    if (isRefineMode) exitRefineMode();                                                                                                // Close refine toolbar if open

    updateRegionsList();                                                                                                               // Hide cards panel
    redrawCanvas();                                                                                                                    // Repaint clean image
    updateActionButtonsState();                                                                                                        // Disable toolbar actions
    showFloatingNotification(window.I18N.allRegionsCleared || 'All regions have been cleared.', 'info');
}

// Export and pipeline handoff
function getSelectedExportFormat() {
    const formatEl = document.getElementById('exportFormat');                                                                          // Locate export format selector
    return formatEl ? formatEl.value : 'csv';                                                                                          // Default to CSV
}

function triggerFileDownload(filename) {
    const link    = document.createElement('a');                                                                                       // Create temporary anchor
    link.href     = `${BASE_URL}/download/${encodeURIComponent(filename)}`;                                                            // Target download endpoint
    link.download = filename;                                                                                                          // Suggest filename
    document.body.appendChild(link);                                                                                                   // Attach to DOM
    link.click();                                                                                                                      // Trigger download
    document.body.removeChild(link);                                                                                                   // Clean up DOM
}

function exportSingleRegion(index) {
    if (index < 0 || index >= detectedRegions.length) {                                                                                // Validate index
        showFloatingNotification(window.I18N.invalidRegion || 'Invalid region index', 'error');
        return;
    }

    const region = detectedRegions[index];                                                                                             // Target region
    if (!region.contour_points || region.contour_points.length === 0) {                                                                // Guard empty region
        showFloatingNotification(window.I18N.noPointsExport || 'No contour points to export', 'error');
        return;
    }

    const normalizeSetting = getNormalizeSetting();                                                                                    // Read normalization flag
    const exportFormat     = getSelectedExportFormat();                                                                                // Read target format

    showFloatingNotification(window.I18N.exportingRegion || 'Exporting region...', 'info', 2000);

    fetch(`${BASE_URL}/export_single_region`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
            contour_points: region.contour_points,
            region_name:    region.name,
            filename:       currentFilename,
            normalize:      normalizeSetting,
            format:         exportFormat,
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.success) {
                triggerFileDownload(data.filename);
                showFloatingNotification(
                    (window.I18N.regionExported || 'Region "{name}" exported successfully!').replace('{name}', region.name),
                    'success'
                );
            } else {
                showFloatingNotification(data.error || 'Error exporting region', 'error');
            }
        })
        .catch((error) => {
            showFloatingNotification(`${window.I18N.errorExporting || 'Error exporting region:'} ${error.message}`, 'error');
        });
}

function saveAllCoordinates() {
    if (detectedRegions.length === 0) {                                                                                                // Guard empty region list
        showFloatingNotification(window.I18N.noRegionsSave || 'No regions to save', 'error');
        return;
    }

    const normalizeSetting = getNormalizeSetting();                                                                                    // Read normalization flag
    const exportFormat     = getSelectedExportFormat();                                                                                // Read selected format
    const regionsData      = detectedRegions.map((r) => ({                                                                             // Serialize regions payload
        name:           r.name,
        contour_points: r.contour_points,
    }));

    showFloatingNotification(window.I18N.savingAll || 'Saving all regions...', 'info', 2000);

    fetch(`${BASE_URL}/save_all_coordinates`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
            regions:   regionsData,
            filename:  currentFilename,
            normalize: normalizeSetting,
            format:    exportFormat,
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.success) {
                triggerFileDownload(data.filename);
                showFloatingNotification(
                    (window.I18N.allRegionsSaved || 'All regions saved successfully! ({count} regions)').replace('{count}', detectedRegions.length),
                    'success'
                );
            } else {
                showFloatingNotification(data.error || 'Error saving regions', 'error');
            }
        })
        .catch((error) => {
            showFloatingNotification(`${window.I18N.errorSaving || 'Error saving regions:'} ${error.message}`, 'error');
        });
}

/*
sendToCloudGenerator
Export all regions as CSV on the server and redirect directly into CloudGenerator.

Input:
    None

Output:
    None
*/
function sendToCloudGenerator() {
    if (detectedRegions.length === 0) {                                                                                                // Require at least one confirmed region
        showFloatingNotification(window.I18N.noRegionsSave || 'No regions to save', 'error');
        return;
    }

    if (window.showGlobalLoading) {                                                                                                    // Show transition spinner
        window.showGlobalLoading(window.I18N.sendingToCloudGenerator || 'Preparing contour for CloudGenerator...');
    }

    const regionsData = detectedRegions.map((r) => ({                                                                                  // Package regions payload
        name:           r.name,
        contour_points: r.contour_points,
    }));

    fetch(`${BASE_URL}/save_all_coordinates`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
            regions:   regionsData,
            filename:  currentFilename,
            normalize: getNormalizeSetting(),
            format:    'csv',
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            if (data.success && data.filename) {                                                                                       // Navigate with generated CSV query parameter
                window.location.href = `${BASE_URL}/cloud_generator?csv=${encodeURIComponent(data.filename)}`;
            } else {
                showFloatingNotification(data.error || 'Error saving regions', 'error');
            }
        })
        .catch((error) => {
            if (window.hideGlobalLoading) window.hideGlobalLoading();
            showFloatingNotification(`${window.I18N.errorSaving || 'Error saving regions:'} ${error.message}`, 'error');
        });
}

/*
saveProject / loadProject
Persist or restore ContourCreator regions and settings as a .mgfd JSON workspace file.
*/
function saveProject() {
    if (detectedRegions.length === 0) {                                                                                                // Require regions to save
        showFloatingNotification(window.I18N.noRegionsSave || 'No regions to save', 'warning');
        return;
    }

    const project = {                                                                                                                  // Build portable workspace JSON
        version:   '2.4.0',
        filename:  currentFilename,
        normalize: getNormalizeSetting(),
        regions:   detectedRegions,
    };

    const blob = new Blob([JSON.stringify(project, null, 2)], { type: 'application/json' });                                           // Create JSON blob
    const url  = URL.createObjectURL(blob);                                                                                            // Create object URL
    const stem = currentFilename ? currentFilename.replace(/\.[^.]+$/, '') : 'contour_project';                                        // Derive filename stem
    const link = document.createElement('a');                                                                                          // Create download anchor
    link.href     = url;
    link.download = `${stem}.mgfd`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);                                                                                                          // Release blob URL
    showFloatingNotification(window.I18N.projectSaved || 'Project exported successfully.', 'success');
}

function loadProject(file) {
    const reader  = new FileReader();                                                                                                  // Read .mgfd JSON file
    reader.onload = (e) => {
        try {
            const parsed = JSON.parse(e.target.result);                                                                                // Parse JSON workspace
            if (!parsed || !Array.isArray(parsed.regions)) {                                                                           // Validate schema
                throw new Error('Invalid project structure');
            }

            detectedRegions    = parsed.regions.map((r, idx) => ({                                                                     // Normalize loaded regions
                id:                      r.id || Date.now() + idx,
                name:                    r.name || `${window.I18N.regionPrefix || 'Region'} ${idx + 1}`,
                color:                   r.color || regionColors[idx % regionColors.length],
                visible:                 r.visible !== false,
                smoothing:               r.smoothing !== undefined ? r.smoothing : 100,
                contour_points:          r.contour_points || [],
                original_contour_points: r.original_contour_points || r.contour_points || [],
                targetPointsCount:       r.targetPointsCount || (r.contour_points ? r.contour_points.length : 0),
            }));
            currentRegionIndex = detectedRegions.length;                                                                               // Advance region counter

            const normCb = document.getElementById('normalizeCoords');                                                                 // Restore normalization checkbox
            if (normCb && typeof parsed.normalize === 'boolean') normCb.checked = parsed.normalize;

            updateRegionsList();                                                                                                       // Render cards
            redrawCanvas();                                                                                                            // Paint regions on canvas
            updateActionButtonsState();                                                                                                // Enable export and handoff
            showFloatingNotification(
                (window.I18N.projectLoaded || 'Project loaded ({count} regions).').replace('{count}', detectedRegions.length),
                'success'
            );
        } catch (err) {
            showFloatingNotification(window.I18N.invalidProjectFile || 'Invalid project file format.', 'error');
        }
    };
    reader.readAsText(file);                                                                                                           // Start file read
}

// Unified toast notification bridge
function showAlert(message, type) {
    if (typeof window.showToast === 'function') {                                                                                      // Route to safe global toast component
        const i18n = window.I18N || {};
        let title  = i18n.notificationTitle || 'Notification';
        if (type === 'success') title = i18n.successTitle || 'Success';
        else if (type === 'error') title = i18n.errorTitle || 'Error';
        else if (type === 'warning') title = i18n.warningTitle || 'Warning';
        window.showToast(title, message, type);
    } else {
        console.log(`[${type}] ${message}`);
    }
}

function showFloatingNotification(message, type = 'info', duration = 4000) {
    if (typeof window.showToast === 'function') {                                                                                      // Route all floating notices to global toast
        const i18n = window.I18N || {};
        let title  = i18n.notificationTitle || 'Notification';
        if (type === 'success') title = i18n.successTitle || 'Success';
        else if (type === 'error') title = i18n.errorTitle || 'Error';
        else if (type === 'warning') title = i18n.warningTitle || 'Warning';
        window.showToast(title, message, type, duration);
    } else {
        console.log(`[${type}] ${message}`);
    }
}

// Interactive brush refinement
function toggleRefineMode() {
    isRefineMode         = !isRefineMode;                                                                                              // Flip mode flag
    const refineControls = document.getElementById('refineControls');                                                                  // Locate brush bar
    const toggleBtn      = document.getElementById('refineModeToggle');                                                                // Locate toggle button

    if (isRefineMode) {                                                                                                                // Activate brush refinement
        if (refineControls) refineControls.classList.remove('hidden');                                                                 // Reveal brush controls
        if (toggleBtn) {
            toggleBtn.classList.add('active');
            toggleBtn.innerHTML = `<i class="fas fa-edit"></i><span>${Utils.escapeHtml(window.I18N.exitRefinement || 'Exit Refinement')}</span>`;
        }
        if (canvas) canvas.style.cursor = 'crosshair';
        showFloatingNotification(
            window.I18N.refineActivated || 'Refinement mode activated. Click and drag to add/remove areas. Use Ctrl+Wheel for zoom and Ctrl+Drag to move the image.',
            'info'
        );

        const refineText = document.querySelector('.refine-instructions .refine-text');                                                // Update inline instruction text
        if (refineText) {
            refineText.innerHTML = `<i class="fas fa-info-circle text-blue-600 dark:text-blue-400 mr-1"></i> ${Utils.escapeHtml(window.I18N.refineInstructions || 'Click to add areas (+) or hold Shift to remove (-).')}`;
        }
    } else {                                                                                                                           // Deactivate brush refinement
        if (refineControls) refineControls.classList.add('hidden');                                                                    // Hide brush controls
        if (toggleBtn) {
            toggleBtn.classList.remove('active');
            toggleBtn.innerHTML = `<i class="fas fa-edit"></i><span>${Utils.escapeHtml(window.I18N.refineSelection || 'Refine Selection')}</span>`;
        }
        if (canvas) canvas.style.cursor = 'crosshair';
        resetRefineState();                                                                                                            // Clear pending brush strokes
        showFloatingNotification(window.I18N.refineDeactivated || 'Refinement mode deactivated.', 'info');
    }
    updateActionButtonsState();                                                                                                        // Sync button enabled states
}

function updateBrushSize(size) {
    brushSize   = parseInt(size, 10) || 10;                                                                                            // Update canvas brush diameter
    const valEl = document.getElementById('brushSizeValue');                                                                           // Locate pixel readout
    if (valEl) valEl.textContent = brushSize + 'px';                                                                                   // Display updated size
}

function undoLastStroke() {
    if (brushStrokes.length > 0) {                                                                                                     // Pop most recent stroke
        brushStrokes.pop();
        redrawCanvas();
        updateRefineButtons();
        showFloatingNotification(window.I18N.lastStrokeUndone || 'Last stroke undone.', 'info');
    }
}

function clearAllRefinements() {
    brushStrokes = [];                                                                                                                 // Drop all pending strokes
    redrawCanvas();
    updateRefineButtons();
    showFloatingNotification(window.I18N.allRefinementsCleared || 'All refinements cleared.', 'info');
}

function updateRefineButtons() {
    const applyBtn    = document.getElementById('applyRefineBtn');                                                                     // Locate Apply button
    const undoLastBtn = document.getElementById('undoLastBtn');                                                                        // Locate Undo button
    const hasStrokes  = brushStrokes.length > 0;                                                                                       // Check pending stroke count
    if (applyBtn) applyBtn.disabled = !hasStrokes;
    if (undoLastBtn) undoLastBtn.disabled = !hasStrokes;
}

function handleRefineCanvasClick(event) {
    if (!isRefineMode) return false;                                                                                                   // Ignore outside refine mode
    currentBrushMode = event.shiftKey ? 'remove' : 'add';                                                                              // Set add/erase mode
    return true;
}

function handleBrushStart(event) {
    if (!isRefineMode || event.ctrlKey) return;                                                                                        // Ignore when panning or inactive
    event.preventDefault();                                                                                                            // Suppress drag artifacts
    isDrawing        = true;                                                                                                           // Start drawing stroke
    currentBrushMode = event.shiftKey ? 'remove' : 'add';                                                                              // Select add vs erase

    const rect    = canvas.getBoundingClientRect();                                                                                    // Query canvas bounds
    const x       = (event.clientX - rect.left - panX) / zoomLevel;                                                                    // Un-zoomed X
    const y       = (event.clientY - rect.top - panY) / zoomLevel;                                                                     // Un-zoomed Y
    currentStroke = {                                                                                                                  // Initialize normalized stroke
        points: [{ x: x / canvas.width, y: y / canvas.height }],
        mode:   currentBrushMode,
        size:   brushSize,
    };

    canvas.style.cursor = currentBrushMode === 'add' ? 'crosshair' : 'not-allowed';                                                    // Reflect brush mode cursor
    redrawCanvas();                                                                                                                    // Paint canvas + temporary stroke
    drawBrushStroke(currentStroke, true);                                                                                              // Render active dot preview
}

function handleBrushMove(event) {
    if (!isRefineMode || !isDrawing || event.ctrlKey) return;                                                                          // Guard active stroke state
    event.preventDefault();                                                                                                            // Suppress scroll/selection

    const rect = canvas.getBoundingClientRect();                                                                                       // Query canvas bounds
    const x    = (event.clientX - rect.left - panX) / zoomLevel;                                                                       // Un-zoomed X
    const y    = (event.clientY - rect.top - panY) / zoomLevel;                                                                        // Un-zoomed Y
    currentStroke.points.push({ x: x / canvas.width, y: y / canvas.height });                                                          // Append normalized vertex

    redrawCanvas();                                                                                                                    // Repaint backdrop
    drawBrushStroke(currentStroke, true);                                                                                              // Render active stroke
}

function handleBrushEnd(event) {
    if (!isRefineMode || !isDrawing) return;                                                                                           // Guard active drawing state
    if (event.ctrlKey) {                                                                                                               // Cancel stroke if panning began
        isDrawing     = false;
        currentStroke = null;
        return;
    }

    event.preventDefault();
    isDrawing = false;

    if (currentStroke && currentStroke.points.length >= 1) {                                                                           // Record both click dots and drag strokes
        brushStrokes.push(currentStroke);
        updateRefineButtons();
        showFloatingNotification(
            currentBrushMode === 'add' ? (window.I18N.areaAdded || 'Area added.') : (window.I18N.areaRemoved || 'Area removed.'),
            'success'
        );
    }

    currentStroke       = null;                                                                                                        // Clear stroke buffer
    canvas.style.cursor = 'crosshair';                                                                                                 // Restore cursor
    redrawCanvas();                                                                                                                    // Repaint confirmed strokes
}

function drawBrushStroke(stroke, isTemporary = false) {
    const oldAlpha    = ctx.globalAlpha;                                                                                               // Preserve canvas alpha
    ctx.globalAlpha   = isTemporary ? 0.8 : 0.6;                                                                                       // Distinguish live stroke
    ctx.strokeStyle   = stroke.mode === 'add' ? '#10b981' : '#ef4444';                                                                 // Green for add, red for erase
    ctx.lineWidth     = stroke.size * zoomLevel;                                                                                       // Scale width with zoom
    ctx.lineCap       = 'round';                                                                                                       // Round stroke caps
    ctx.lineJoin      = 'round';                                                                                                       // Round stroke joins

    if (stroke.points.length > 1) {                                                                                                    // Draw continuous polyline
        ctx.beginPath();
        stroke.points.forEach((point, i) => {
            const x = (point.x * canvas.width * zoomLevel) + panX;
            const y = (point.y * canvas.height * zoomLevel) + panY;
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.stroke();
    } else if (stroke.points.length === 1) {                                                                                           // Draw single-click dot
        const point = stroke.points[0];
        const x     = (point.x * canvas.width * zoomLevel) + panX;
        const y     = (point.y * canvas.height * zoomLevel) + panY;
        ctx.beginPath();
        ctx.arc(x, y, (stroke.size * zoomLevel) / 2, 0, 2 * Math.PI);
        ctx.fillStyle = stroke.mode === 'add' ? '#10b981' : '#ef4444';
        ctx.fill();
    }

    ctx.globalAlpha = oldAlpha;                                                                                                        // Restore canvas alpha
}

/*
applyRefinements
Send scaled brush strokes to /refine_with_brush and update the temporary region contour.

Input:
    None

Output:
    None
*/
async function applyRefinements() {
    if (!currentFilename || brushStrokes.length === 0) {                                                                               // Guard missing strokes
        showFloatingNotification(window.I18N.noRefinementsApply || 'No refinements to apply.', 'warning');
        return;
    }

    const applyBtn        = document.getElementById('applyRefineBtn');                                                                 // Locate Apply button
    const originalContent = applyBtn ? applyBtn.innerHTML : '';                                                                        // Save original markup
    if (applyBtn) {
        applyBtn.disabled  = true;
        applyBtn.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${Utils.escapeHtml(window.I18N.applying || 'Applying...')}`;
    }

    try {
        if (window.showGlobalLoading) {
            window.showGlobalLoading(window.I18N.applyingRefinement || 'Applying brush refinement...');
        }

        const scaleFactor   = currentImage ? (currentImage.width / canvas.width) : 1;                                                  // Scale brush width to source image pixels
        const scaledStrokes = brushStrokes.map((s) => ({                                                                               // Map stroke sizes to image resolution
            points: s.points,
            mode:   s.mode,
            size:   Math.max(1, Math.round(s.size * scaleFactor)),
        }));

        const tolEl   = document.getElementById('toleranceSlider');                                                                    // Read Flood Fill tolerance
        const payload = {
            filename:        currentFilename,
            brush_strokes:   scaledStrokes,
            current_contour: tempRegion ? tempRegion.contour_points : [],
            tolerance:       tolEl ? parseInt(tolEl.value, 10) || 30 : 30,
        };

        const response = await fetch(`${BASE_URL}/refine_with_brush`, {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify(payload),
        });
        const result   = await response.json();

        if (window.hideGlobalLoading) window.hideGlobalLoading();

        if (result.success) {                                                                                                          // Update or create temporary region
            if (!tempRegion) {
                tempRegion = {
                    color: regionColors[currentRegionIndex % regionColors.length],
                    id:    Date.now(),
                    name:  `${window.I18N.regionPrefix || 'Region'} ${currentRegionIndex + 1}`,
                };
            }
            tempRegion.contour_points          = result.contour_points;
            tempRegion.original_contour_points = [...result.contour_points];
            tempRegion.targetPointsCount       = result.contour_points.length;
            tempRegion.smoothing               = 100;
            tempRegion.algorithm               = 'Brush Refinement';

            brushStrokes = [];                                                                                                         // Clear applied strokes
            updateRefineButtons();
            updateActionButtonsState();
            redrawCanvas();
            showAlert(window.I18N.refinementApplied || 'Refinement applied successfully.', 'success');
        } else {
            showAlert(`${window.I18N.errorApplying || 'Error applying refinement.'} ${result.error || ''}`, 'error');
        }
    } catch (error) {
        if (window.hideGlobalLoading) window.hideGlobalLoading();
        console.error('Error applying refinements:', error);
        showFloatingNotification(window.I18N.errorApplying || 'Error applying refinement.', 'error');
    } finally {
        if (applyBtn) {
            applyBtn.disabled  = false;
            applyBtn.innerHTML = originalContent;
        }
    }
}

function exitRefineMode() {
    if (!isRefineMode) return;                                                                                                         // Guard already exited
    resetRefineState();                                                                                                                // Clear pending strokes
    toggleRefineMode();                                                                                                                // Toggle UI state off
}

function resetRefineState() {
    brushStrokes     = [];                                                                                                             // Clear stroke history
    isDrawing        = false;                                                                                                          // Reset active draw flag
    currentStroke    = null;                                                                                                           // Clear partial stroke
    currentBrushMode = 'add';                                                                                                          // Restore default add mode
    updateRefineButtons();                                                                                                             // Disable Apply/Undo
    redrawCanvas();                                                                                                                    // Redraw without strokes
}

function initRefineEventListeners() {
    if (!canvas) return;                                                                                                               // Guard missing canvas

    canvas.addEventListener('mousedown', (event) => { if (isRefineMode) handleBrushStart(event); });
    canvas.addEventListener('mousemove', (event) => { if (isRefineMode) handleBrushMove(event); });
    canvas.addEventListener('mouseup', (event) => { if (isRefineMode) handleBrushEnd(event); });
    canvas.addEventListener('contextmenu', (event) => {
        if (isRefineMode || event.ctrlKey) event.preventDefault();
    });

    document.addEventListener('keydown', (event) => {
        if (isRefineMode && event.key === 'Shift' && canvas) canvas.style.cursor = 'not-allowed';
    });
    document.addEventListener('keyup', (event) => {
        if (isRefineMode && event.key === 'Shift' && canvas) canvas.style.cursor = 'crosshair';
    });
}

/*
simplifyRegionContour
Resample a closed contour using equidistant arc-length interpolation.

Input:
    points               Array       Original array of {x, y} contour vertices.
    targetPointsCount    number      Desired vertex count after resampling.

Output:
    newPoints            Array       Uniformly resampled contour points.
*/
function simplifyRegionContour(points, targetPointsCount) {
    if (targetPointsCount >= points.length || points.length <= 3) return points;                                                       // Keep original when target >= source

    let totalLength      = 0;                                                                                                          // Total perimeter length
    const segmentLengths = [];                                                                                                         // Per-edge length cache
    for (let i = 0; i < points.length; i++) {                                                                                          // Measure closed contour segments
        const p1  = points[i];
        const p2  = points[(i + 1) % points.length];
        const len = Math.hypot(p2.x - p1.x, p2.y - p1.y);
        segmentLengths.push(len);
        totalLength += len;
    }

    if (totalLength === 0) return points;                                                                                              // Guard zero-length contours

    const stepSize  = totalLength / targetPointsCount;                                                                                 // Uniform arc-length interval
    const newPoints = [];                                                                                                              // Output vertex accumulator
    let currentDist = 0;                                                                                                               // Cumulative arc position
    let nextTarget  = 0;                                                                                                               // Next sample target

    for (let i = 0; i < points.length; i++) {                                                                                          // Interpolate along segments
        const p1     = points[i];
        const p2     = points[(i + 1) % points.length];
        const segLen = segmentLengths[i];

        while (nextTarget <= currentDist + segLen && newPoints.length < targetPointsCount) {                                           // Sample points within current edge
            const t = segLen === 0 ? 0 : (nextTarget - currentDist) / segLen;
            newPoints.push({
                x: p1.x + t * (p2.x - p1.x),
                y: p1.y + t * (p2.y - p1.y),
            });
            nextTarget += stepSize;
        }
        currentDist += segLen;
    }

    return newPoints;                                                                                                                  // Return equidistant contour
}

function getNormalizeSetting() {
    const cb = document.getElementById('normalizeCoords');                                                                             // Locate normalization toggle
    return cb ? cb.checked : true;                                                                                                     // Default to normalized [0, 1]
}
