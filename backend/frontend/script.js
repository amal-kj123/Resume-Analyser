// Global variables
let currentFile = null;
let analysisResults = null;

// File upload handling
document.getElementById('resumeInput').addEventListener('change', handleFileSelect);

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        currentFile = file;
        const fileInfo = document.getElementById('fileInfo');
        fileInfo.innerHTML = `
            <i class="fas fa-check-circle" style="color: #10b981;"></i>
            ${file.name} (${(file.size / 1024).toFixed(2)} KB)
        `;
    }
}

// Drag and drop handling
const uploadArea = document.getElementById('uploadArea');

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.background = 'rgba(99, 102, 241, 0.1)';
});

uploadArea.addEventListener('dragleave', (e) => {
    e.preventDefault();
    uploadArea.style.background = 'none';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.background = 'none';
    
    const file = e.dataTransfer.files[0];
    if (file && (file.type.includes('pdf') || file.type.includes('docx'))) {
        currentFile = file;
        document.getElementById('resumeInput').files = e.dataTransfer.files;
        document.getElementById('fileInfo').innerHTML = `
            <i class="fas fa-check-circle" style="color: #10b981;"></i>
            ${file.name} (${(file.size / 1024).toFixed(2)} KB)
        `;
    } else {
        alert('Please upload a valid PDF or DOCX file');
    }
});

// Analyze resume function
async function analyzeResume() {
    const targetRole = document.getElementById('targetRole').value || document.getElementById('customRole').value;
    
    if (!currentFile) {
        alert('Please upload your resume first');
        return;
    }
    
    if (!targetRole) {
        alert('Please select or enter your target role');
        return;
    }
    
    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('analyzeBtn').disabled = true;
    
    const formData = new FormData();
    formData.append('resume', currentFile);
    formData.append('target_role', targetRole);
    
    try {
        const response = await fetch('http://localhost:5000/analyze-resume', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            analysisResults = data;
            displayResults(data);
            document.getElementById('results').style.display = 'block';
            document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to analyze resume. Please try again.');
    } finally {
        document.getElementById('loading').style.display = 'none';
        document.getElementById('analyzeBtn').disabled = false;
    }
}

// Display results
function displayResults(data) {
    const analysis = data.analysis;
    const roadmap = data.roadmap;
    
    // Update score card
    document.getElementById('matchScore').textContent = analysis.match_percentage.toFixed(1) + '%';
    
    // Count skills
    const skillCount = Object.values(analysis.current_skills).flat().length;
    document.getElementById('skillCount').textContent = skillCount + ' Skills';
    
    // Update timeline
    document.getElementById('timeline').textContent = roadmap.timeline.total_duration;
    
    // Count skill gaps
    const gapCount = Object.values(analysis.skill_gap).flat().length;
    document.getElementById('gapCount').textContent = gapCount + ' Skills to Learn';
    
    // Display skill gaps
    displaySkillGaps(analysis.skill_gap);
    
    // Display roadmap
    displayRoadmap(roadmap.phases);
    
    // Display projects
    displayProjects(roadmap.projects);
    
    // Display resources
    displayResources(roadmap.resources);
}

function displaySkillGaps(skillGap) {
    const container = document.getElementById('skillGapList');
    container.innerHTML = '';
    
    if (Object.keys(skillGap).length === 0) {
        container.innerHTML = '<p class="no-data">Great! You have all the required skills!</p>';
        return;
    }
    
    for (const [category, skills] of Object.entries(skillGap)) {
        const card = document.createElement('div');
        card.className = 'skill-card';
        card.innerHTML = `
            <h4 class="skill-category">${category.replace('_', ' ')}</h4>
            <ul class="skill-list">
                ${skills.map(skill => `
                    <li>
                        <i class="fas fa-arrow-right"></i>
                        ${skill}
                    </li>
                `).join('')}
            </ul>
        `;
        container.appendChild(card);
    }
}

function displayRoadmap(phases) {
    const container = document.getElementById('roadmapList');
    container.innerHTML = '';
    
    phases.forEach(phase => {
        const item = document.createElement('div');
        item.className = 'timeline-item';
        item.innerHTML = `
            <div class="timeline-phase">Phase ${phase.phase}: ${phase.category}</div>
            <div class="timeline-content">
                <p>Focus on learning these skills:</p>
                <div class="timeline-skills">
                    ${phase.skills.map(skill => `
                        <span class="skill-tag">${skill}</span>
                    `).join('')}
                </div>
                <p style="margin-top: 1rem; color: var(--text-light);">
                    <i class="far fa-clock"></i> Duration: ${phase.duration}
                </p>
            </div>
        `;
        container.appendChild(item);
    });
}

function displayProjects(projects) {
    const container = document.getElementById('projectList');
    container.innerHTML = '';
    
    if (!projects || projects.length === 0) {
        container.innerHTML = '<p class="no-data">No project suggestions available</p>';
        return;
    }
    
    projects.forEach(project => {
        const card = document.createElement('div');
        card.className = 'project-card';
        card.innerHTML = `
            <div class="project-header">
                <h4>${project.name}</h4>
            </div>
            <div class="project-body">
                <div class="project-skills">
                    ${project.skills.map(skill => `
                        <span class="project-skill">${skill}</span>
                    `).join('')}
                </div>
                <div class="project-meta">
                    <span><i class="fas fa-signal"></i> ${project.difficulty}</span>
                    <span><i class="far fa-clock"></i> ${project.time}</span>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

function displayResources(resources) {
    const container = document.getElementById('resourceList');
    container.innerHTML = '';
    
    if (!resources || resources.length === 0) {
        container.innerHTML = '<p class="no-data">No resource suggestions available</p>';
        return;
    }
    
    resources.forEach(resource => {
        const item = document.createElement('div');
        item.className = 'resource-item';
        item.innerHTML = `
            <div class="resource-info">
                <h4>${resource.name}</h4>
                <p class="resource-platform">${resource.platform}</p>
            </div>
            <a href="#" class="resource-link">
                Learn More <i class="fas fa-arrow-right"></i>
            </a>
        `;
        container.appendChild(item);
    });
}

// Tab switching
function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName).classList.add('active');
}

// Download roadmap as PDF
function downloadRoadmap() {
    if (!analysisResults) return;
    
    // Create a printable version
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <html>
            <head>
                <title>Career Roadmap - ${analysisResults.analysis.target_role}</title>
                <style>
                    body { font-family: Arial, sans-serif; padding: 20px; }
                    h1 { color: #6366f1; }
                    .section { margin-bottom: 20px; }
                    .skill-list { columns: 2; }
                </style>
            </head>
            <body>
                <h1>Career Roadmap: ${analysisResults.analysis.target_role}</h1>
                <p>Match Score: ${analysisResults.analysis.match_percentage.toFixed(1)}%</p>
                
                <div class="section">
                    <h2>Skills to Learn</h2>
                    <div class="skill-list">
                        ${JSON.stringify(analysisResults.analysis.skill_gap)}
                    </div>
                </div>
                
                <div class="section">
                    <h2>Learning Roadmap</h2>
                    ${JSON.stringify(analysisResults.roadmap.phases)}
                </div>
            </body>
        </html>
    `);
    printWindow.document.close();
    printWindow.print();
}

// Share results
function shareResults() {
    if (navigator.share) {
        navigator.share({
            title: 'My Career Roadmap',
            text: `Check out my career roadmap for ${analysisResults.analysis.target_role}!`,
            url: window.location.href
        });
    } else {
        // Fallback
        navigator.clipboard.writeText(window.location.href);
        alert('Link copied to clipboard!');
    }
}

// Smooth scrolling for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});