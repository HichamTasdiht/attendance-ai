// ===== State =====
let selectedFile = null;
let extractedData = null;
let detectedExcelFile = null;

// ===== DOM Elements =====
const uploadZone = document.getElementById('upload-zone');
const fileInput = document.getElementById('file-input');
const fileInfo = document.getElementById('file-info');
const fileName = document.getElementById('file-name');
const btnRemove = document.getElementById('btn-remove');
const btnProcess = document.getElementById('btn-process');

const uploadSection = document.getElementById('upload-section');
const processingSection = document.getElementById('processing-section');
const resultsSection = document.getElementById('results-section');
const errorSection = document.getElementById('error-section');
const successSection = document.getElementById('success-section');
const interventionSection = document.getElementById('intervention-section');

const metadataGrid = document.getElementById('metadata-grid');
const excelDetection = document.getElementById('excel-detection');
const attendanceBody = document.getElementById('attendance-body');
const errorMessage = document.getElementById('error-message');
const successMessage = document.getElementById('success-message');
const successDetails = document.getElementById('success-details');
const interventionList = document.getElementById('intervention-list');

// ===== Section Management =====
function showSection(section) {
    [uploadSection, processingSection, resultsSection, errorSection, successSection, interventionSection]
        .forEach(s => s.style.display = 'none');
    section.style.display = 'block';
}

function resetToUpload() {
    selectedFile = null;
    extractedData = null;
    detectedExcelFile = null;
    fileInfo.style.display = 'none';
    btnProcess.disabled = true;
    showSection(uploadSection);
}

// ===== File Upload Handling =====
uploadZone.addEventListener('click', () => fileInput.click());

uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
    uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

function handleFileSelect(file) {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
        showError('Veuillez sélectionner un fichier PDF.');
        return;
    }

    selectedFile = file;
    fileName.textContent = file.name;
    fileInfo.style.display = 'flex';
    btnProcess.disabled = false;
}

btnRemove.addEventListener('click', () => {
    selectedFile = null;
    fileInput.value = '';
    fileInfo.style.display = 'none';
    btnProcess.disabled = true;
});

// ===== Process Document =====
btnProcess.addEventListener('click', async () => {
    if (!selectedFile) return;

    showSection(processingSection);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (!response.ok || result.error) {
            throw new Error(result.error || 'Erreur lors du traitement');
        }

        extractedData = result.data;
        detectedExcelFile = result.excel_file;

        renderResults(result);
        showSection(resultsSection);

    } catch (error) {
        showError(error.message);
    }
});

// ===== Render Results =====
function renderResults(result) {
    const metadata = result.data.metadata;
    const attendance = result.data.attendance;

    // Render metadata
    metadataGrid.innerHTML = `
        <div class="metadata-item">
            <div class="metadata-label">Année Scolaire</div>
            <div class="metadata-value">${metadata.annee_scolaire || '-'}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Niveau</div>
            <div class="metadata-value">${metadata.niveau || '-'}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Matière</div>
            <div class="metadata-value">${metadata.matiere || '-'}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Enseignant</div>
            <div class="metadata-value">${metadata.enseignant || '-'}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Mois</div>
            <div class="metadata-value">${metadata.mois || '-'}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Nombre d'Étudiants</div>
            <div class="metadata-value">${metadata.nombre_etudiants || attendance.length}</div>
        </div>
    `;

    // Render Excel detection status
    if (result.excel_detected) {
        excelDetection.className = 'excel-detection detected';
        excelDetection.innerHTML = `
            <span class="icon">📗</span>
            <div class="text">
                <div class="label">Fichier Excel détecté</div>
                <div class="value">${result.excel_file}</div>
            </div>
        `;
    } else {
        excelDetection.className = 'excel-detection not-detected';
        excelDetection.innerHTML = `
            <span class="icon">⚠️</span>
            <div class="text">
                <div class="label">Fichier Excel</div>
                <div class="value">Non détecté - Intervention manuelle requise</div>
            </div>
        `;
    }

    // Render attendance table
    attendanceBody.innerHTML = attendance.map((student, index) => {
        const statuses = student.status.map(s => {
            if (s === 'Present') return '<td class="status-present">P</td>';
            if (s === 'Absent') return '<td class="status-absent">A</td>';
            return '<td class="status-null">-</td>';
        }).join('');

        return `
            <tr>
                <td>${index + 1}</td>
                <td>${student.Last_name}</td>
                <td>${student.First_name}</td>
                ${statuses}
            </tr>
        `;
    }).join('');
}

// ===== Update Excel =====
document.getElementById('btn-update-excel').addEventListener('click', async () => {
    if (!extractedData || !detectedExcelFile) {
        showError('Aucun fichier Excel détecté. Intervention manuelle requise.');
        return;
    }

    showSection(processingSection);
    document.querySelector('.processing-card h3').textContent = 'Mise à jour en cours...';
    document.querySelector('.processing-text').textContent = 'Écriture dans le fichier Excel';

    try {
        const response = await fetch('/api/update-excel', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                excel_file: detectedExcelFile,
                extracted_data: extractedData
            })
        });

        const result = await response.json();

        if (result.errors && result.errors.length > 0) {
            showIntervention(result);
        }

        if (result.success || result.updated_count > 0) {
            showSuccess(result);
        } else if (!result.errors || result.errors.length === 0) {
            throw new Error(result.message || 'Échec de la mise à jour');
        }

    } catch (error) {
        showError(error.message);
    }
});

// ===== Show Messages =====
function showError(message) {
    errorMessage.textContent = message;
    showSection(errorSection);
}

function showSuccess(result) {
    successMessage.textContent = result.message;
    successDetails.innerHTML = `
        <p><strong>Étudiants mis à jour:</strong> ${result.updated_count}</p>
        <p><strong>Fichier:</strong> ${detectedExcelFile}</p>
    `;
    showSection(successSection);
}

function showIntervention(result) {
    interventionList.innerHTML = result.errors.map(err =>
        `<li>${err.message}</li>`
    ).join('');
    interventionSection.style.display = 'block';
}

// ===== Button Event Listeners =====
document.getElementById('btn-retry').addEventListener('click', resetToUpload);
document.getElementById('btn-new').addEventListener('click', resetToUpload);
document.getElementById('btn-done').addEventListener('click', resetToUpload);
document.getElementById('btn-close-intervention').addEventListener('click', () => {
    interventionSection.style.display = 'none';
});
document.getElementById('btn-ignore').addEventListener('click', () => {
    interventionSection.style.display = 'none';
    showSection(resultsSection);
});
