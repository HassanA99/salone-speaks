// Modern Dashboard JavaScript for Salone Speaks

// API Configuration
const API_BASE_URL = window.location.hostname === 'localhost' 
    ? 'http://localhost:8081/api' 
    : `${window.location.protocol}//${window.location.hostname}:8081/api`;

// Global state
let dashboardData = {
    totalIssues: 0,
    highPriority: 0,
    regions: 4,
    avgResponseTime: 0,
    issues: [],
    filters: {
        category: '',
        region: '',
        priority: '',
        status: ''
    }
};

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    setupRealTimeUpdates();
    // Load API data after UI is initialized
    initializeDashboardWithAPI();
});

function initializeDashboard() {
    // Add modern classes
    document.body.classList.add('modern-dashboard');

    // Create main dashboard structure
    createDashboardLayout();

    // Initialize interactive elements
    initializeFilters();
    initializeMap();
    initializeCharts();
    initializeAnimations();
}

function createDashboardLayout() {
    const container = document.querySelector('.chainlit-container') || document.body;

    // Create header if not exists
    if (!document.querySelector('.dashboard-header')) {
        const header = document.createElement('div');
        header.className = 'chainlit-card dashboard-header';
        header.innerHTML = `
            <div class="header-content">
                <div class="header-text">
                    <h1>🏛️ Salone Speaks Dashboard</h1>
                    <p>Real-time citizen feedback for Sierra Leone policymakers</p>
                </div>
                <div class="header-actions">
                    <button class="chainlit-button refresh-btn" onclick="refreshDashboard()">
                        🔄 Refresh
                    </button>
                    <button class="chainlit-button export-btn" onclick="exportData()">
                        📊 Export
                    </button>
                </div>
            </div>
            <div class="last-updated">
                Last updated: <span id="last-updated-time">${new Date().toLocaleTimeString()}</span>
            </div>
        `;
        container.insertBefore(header, container.firstChild);
    }

    // Create main grid
    const mainGrid = document.createElement('div');
    mainGrid.className = 'dashboard-grid';

    // Stats cards with enhanced animations
    mainGrid.innerHTML += `
        <div class="chainlit-card stats-card" data-stat="total">
            <div class="stat-icon">📊</div>
            <h3>Total Issues</h3>
            <div class="stat-number" id="total-issues">${dashboardData.totalIssues.toLocaleString()}</div>
            <div class="stat-change positive" id="total-change">+12% this week</div>
            <div class="stat-sparkline" id="total-sparkline"></div>
        </div>
        <div class="chainlit-card stats-card" data-stat="priority">
            <div class="stat-icon">🚨</div>
            <h3>High Priority</h3>
            <div class="stat-number" id="high-priority">${dashboardData.highPriority}</div>
            <div class="stat-change negative" id="priority-change">+5% this week</div>
            <div class="stat-sparkline" id="priority-sparkline"></div>
        </div>
        <div class="chainlit-card stats-card" data-stat="regions">
            <div class="stat-icon">📍</div>
            <h3>Regions Covered</h3>
            <div class="stat-number" id="regions-covered">${dashboardData.regions}</div>
            <div class="stat-change neutral" id="regions-change">Stable</div>
            <div class="stat-sparkline" id="regions-sparkline"></div>
        </div>
        <div class="chainlit-card stats-card" data-stat="response">
            <div class="stat-icon">⏱️</div>
            <h3>Avg Response Time</h3>
            <div class="stat-number" id="avg-response">${dashboardData.avgResponseTime}h</div>
            <div class="stat-change positive" id="response-change">-8% this week</div>
            <div class="stat-sparkline" id="response-sparkline"></div>
        </div>
    `;

    // Filters with enhanced UI
    mainGrid.innerHTML += `
        <div class="chainlit-card filters-card">
            <div class="filters-header">
                <h3>🔍 Filters & Search</h3>
                <button class="chainlit-button clear-filters-btn" onclick="clearFilters()">Clear All</button>
            </div>
            <div class="filters-grid">
                <div class="filter-group">
                    <label for="category-filter">Category</label>
                    <select class="chainlit-select" id="category-filter">
                        <option value="">All Categories</option>
                        <option value="health">🏥 Health</option>
                        <option value="water">💧 Water & Sanitation</option>
                        <option value="roads">🛣️ Roads & Transport</option>
                        <option value="education">📚 Education</option>
                        <option value="electricity">⚡ Electricity</option>
                        <option value="security">🛡️ Security</option>
                        <option value="agriculture">🌾 Agriculture</option>
                        <option value="other">📋 Other</option>
                    </select>
                </div>
                <div class="filter-group">
                    <label for="region-filter">Region</label>
                    <select class="chainlit-select" id="region-filter">
                        <option value="">All Regions</option>
                        <option value="western">Western Area</option>
                        <option value="northern">Northern Province</option>
                        <option value="southern">Southern Province</option>
                        <option value="eastern">Eastern Province</option>
                        <option value="northwest">North West</option>
                    </select>
                </div>
                <div class="filter-group">
                    <label for="priority-filter">Priority</label>
                    <select class="chainlit-select" id="priority-filter">
                        <option value="">All Priorities</option>
                        <option value="high">🔴 High</option>
                        <option value="medium">🟡 Medium</option>
                        <option value="low">🟢 Low</option>
                    </select>
                </div>
                <div class="filter-group">
                    <label for="time-filter">Time Period</label>
                    <select class="chainlit-select" id="time-filter">
                        <option value="24h">Last 24 Hours</option>
                        <option value="7d">Last 7 Days</option>
                        <option value="30d">Last 30 Days</option>
                        <option value="all">All Time</option>
                    </select>
                </div>
            </div>
            <div class="search-group">
                <input type="text" class="chainlit-input" id="search-input" placeholder="Search issues...">
                <button class="chainlit-button search-btn" onclick="performSearch()">Search</button>
            </div>
        </div>
    `;

    // Map with enhanced features
    mainGrid.innerHTML += `
        <div class="chainlit-card map-card">
            <div class="card-header">
                <h3>🗺️ Issue Map</h3>
                <div class="map-controls">
                    <button class="map-control-btn active" data-view="issues">Issues</button>
                    <button class="map-control-btn" data-view="heatmap">Heatmap</button>
                    <button class="map-control-btn" data-view="clusters">Clusters</button>
                </div>
            </div>
            <div class="map-container">
                <div class="map-placeholder">
                    <div class="map-icon">🗺️</div>
                    <p>Interactive map integration</p>
                    <small>Real-time issue locations & density visualization</small>
                    <div class="map-loading">Loading map data...</div>
                </div>
            </div>
        </div>
    `;

    // Recent Issues with enhanced features
    mainGrid.innerHTML += `
        <div class="chainlit-card issues-card">
            <div class="card-header">
                <h3>📋 Recent Issues</h3>
                <div class="issues-controls">
                    <button class="issues-control-btn active" data-sort="newest">Newest</button>
                    <button class="issues-control-btn" data-sort="priority">Priority</button>
                    <button class="issues-control-btn" data-sort="region">Region</button>
                </div>
            </div>
            <div class="issues-list" id="issues-list">
                <!-- Issues will be populated here -->
            </div>
            <div class="issues-footer">
                <button class="chainlit-button load-more-btn" onclick="loadMoreIssues()">Load More Issues</button>
                <span class="issues-count">Showing 1-10 of 1247 issues</span>
            </div>
        </div>
    `;

    // Trends Chart
    mainGrid.innerHTML += `
        <div class="chainlit-card trends-card">
            <div class="card-header">
                <h3>📈 Trends & Analytics</h3>
                <div class="chart-controls">
                    <button class="chart-control-btn active" data-chart="issues">Issues Over Time</button>
                    <button class="chart-control-btn" data-chart="categories">By Category</button>
                    <button class="chart-control-btn" data-chart="regions">By Region</button>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="trends-chart" width="400" height="200"></canvas>
                <div class="chart-placeholder">
                    <div class="chart-icon">📊</div>
                    <p>Interactive charts and analytics</p>
                    <small>Issue trends, category breakdowns, and regional insights</small>
                </div>
            </div>
        </div>
    `;

    container.appendChild(mainGrid);

    // Populate initial issues
    populateIssuesList();
    initializeSparklines();
}

function populateIssuesList() {
    const issuesList = document.getElementById('issues-list');
    if (!issuesList) return;

    // Sample issues data - in real app, this would come from API
    const sampleIssues = [
        {
            id: 1,
            category: 'health',
            priority: 'high',
            title: 'Clinic in Kenema running out of essential medicines',
            description: 'The main clinic in Kenema is critically low on antibiotics and pain medication. Patients are being turned away.',
            location: 'Kenema',
            timeAgo: '2 hours ago',
            status: 'active'
        },
        {
            id: 2,
            category: 'water',
            priority: 'medium',
            title: 'Water supply interrupted in Bo district',
            description: 'Main water pipeline in Bo district has burst, affecting thousands of residents. Repair work needed urgently.',
            location: 'Bo',
            timeAgo: '4 hours ago',
            status: 'in-progress'
        },
        {
            id: 3,
            category: 'roads',
            priority: 'high',
            title: 'Major road blocked by landslide in Kailahun',
            description: 'Landslide on the main road to Kailahun has completely blocked access. Emergency services cannot reach the area.',
            location: 'Kailahun',
            timeAgo: '6 hours ago',
            status: 'critical'
        },
        {
            id: 4,
            category: 'education',
            priority: 'low',
            title: 'School in Makeni needs textbooks',
            description: 'Makeni Secondary School is missing mathematics and science textbooks for grades 9-12.',
            location: 'Makeni',
            timeAgo: '1 day ago',
            status: 'pending'
        },
        {
            id: 5,
            category: 'electricity',
            priority: 'medium',
            title: 'Power outages in Freetown suburbs',
            description: 'Several suburbs in Freetown experiencing rolling power outages lasting 4-6 hours each day.',
            location: 'Freetown',
            timeAgo: '8 hours ago',
            status: 'active'
        }
    ];

    issuesList.innerHTML = sampleIssues.map(issue => `
        <div class="issue-item" data-id="${issue.id}" onclick="viewIssueDetails(${issue.id})">
            <div class="issue-header">
                <span class="issue-category ${issue.category}">${getCategoryIcon(issue.category)} ${issue.category.charAt(0).toUpperCase() + issue.category.slice(1)}</span>
                <span class="issue-priority ${issue.priority}">🔴 ${issue.priority.charAt(0).toUpperCase() + issue.priority.slice(1)}</span>
            </div>
            <h4 class="issue-title">${issue.title}</h4>
            <p class="issue-description">${issue.description}</p>
            <div class="issue-footer">
                <small class="issue-meta">📍 ${issue.location} • 🕒 ${issue.timeAgo}</small>
                <span class="issue-status status-${issue.status}">${issue.status.replace('-', ' ')}</span>
            </div>
        </div>
    `).join('');
}

function getCategoryIcon(category) {
    const icons = {
        health: '🏥',
        water: '💧',
        roads: '🛣️',
        education: '📚',
        electricity: '⚡',
        security: '🛡️',
        agriculture: '🌾',
        other: '📋'
    };
    return icons[category] || '📋';
}

function initializeFilters() {
    const filters = ['category', 'region', 'priority', 'time'];
    filters.forEach(filter => {
        const select = document.getElementById(`${filter}-filter`);
        if (select) {
            select.addEventListener('change', function() {
                dashboardData.filters[filter] = this.value;
                applyFilters();
            });
        }
    });

    // Search functionality
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                performSearch();
            }, 300);
        });
    }
}

function applyFilters() {
    console.log('Applying filters:', dashboardData.filters);
    // In a real implementation, this would filter the issues list and map
    // For now, we'll just add a loading state and simulate filtering
    const issuesList = document.getElementById('issues-list');
    if (issuesList) {
        issuesList.classList.add('loading');
        setTimeout(() => {
            issuesList.classList.remove('loading');
            // Here you would filter and re-render the issues
        }, 500);
    }
}

function performSearch() {
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    console.log('Searching for:', searchTerm);
    // Implement search logic here
}

function clearFilters() {
    const filters = ['category', 'region', 'priority', 'time'];
    filters.forEach(filter => {
        const select = document.getElementById(`${filter}-filter`);
        if (select) select.value = '';
        dashboardData.filters[filter] = '';
    });
    document.getElementById('search-input').value = '';
    applyFilters();
}

function initializeMap() {
    // Initialize map controls
    const mapControls = document.querySelectorAll('.map-control-btn');
    mapControls.forEach(btn => {
        btn.addEventListener('click', function() {
            mapControls.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            switchMapView(this.dataset.view);
        });
    });
}

function switchMapView(view) {
    console.log('Switching map view to:', view);
    // Implement map view switching logic
}

function initializeCharts() {
    // Initialize chart controls
    const chartControls = document.querySelectorAll('.chart-control-btn');
    chartControls.forEach(btn => {
        btn.addEventListener('click', function() {
            chartControls.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            switchChartView(this.dataset.chart);
        });
    });
}

function switchChartView(chart) {
    console.log('Switching chart view to:', chart);
    // Implement chart switching logic
}

function initializeSparklines() {
    // Simple sparkline implementation
    const sparklines = document.querySelectorAll('.stat-sparkline');
    sparklines.forEach(sparkline => {
        const data = generateSparklineData();
        sparkline.innerHTML = createSparklineSVG(data);
    });
}

function generateSparklineData() {
    // Generate random data points for demo
    return Array.from({length: 20}, () => Math.floor(Math.random() * 100));
}

function createSparklineSVG(data) {
    const width = 80;
    const height = 20;
    const max = Math.max(...data);
    const min = Math.min(...data);
    const range = max - min || 1;

    const points = data.map((value, index) => {
        const x = (index / (data.length - 1)) * width;
        const y = height - ((value - min) / range) * height;
        return `${x},${y}`;
    }).join(' ');

    return `
        <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
            <polyline
                fill="none"
                stroke="var(--primary-color)"
                stroke-width="1.5"
                points="${points}"
            />
        </svg>
    `;
}

function initializeAnimations() {
    // Add intersection observer for scroll animations
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animationDelay = '0s';
                entry.target.classList.add('animate-in');
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.chainlit-card').forEach(card => {
        observer.observe(card);
    });
}

function setupRealTimeUpdates() {
    // Simulate real-time updates
    setInterval(() => {
        updateDashboardStats();
        document.getElementById('last-updated-time').textContent = new Date().toLocaleTimeString();
    }, 30000); // Update every 30 seconds
}

function updateDashboardStats() {
    // Simulate stat updates
    const totalChange = document.getElementById('total-change');
    const priorityChange = document.getElementById('priority-change');

    // Random small changes for demo
    if (Math.random() > 0.7) {
        dashboardData.totalIssues += Math.floor(Math.random() * 3);
        document.getElementById('total-issues').textContent = dashboardData.totalIssues.toLocaleString();
        totalChange.className = 'stat-change positive';
        totalChange.textContent = `+${Math.floor(Math.random() * 5) + 1}% this week`;
    }

    if (Math.random() > 0.8) {
        dashboardData.highPriority += Math.floor(Math.random() * 2) - 1;
        document.getElementById('high-priority').textContent = Math.max(0, dashboardData.highPriority);
    }
}

function refreshDashboard() {
    const refreshBtn = document.querySelector('.refresh-btn');
    refreshBtn.classList.add('loading');
    refreshBtn.textContent = '🔄 Refreshing...';

    setTimeout(() => {
        refreshBtn.classList.remove('loading');
        refreshBtn.textContent = '🔄 Refresh';
        updateDashboardStats();
        populateIssuesList();
        console.log('Dashboard refreshed');
    }, 2000);
}

function exportData() {
    // Simulate data export
    console.log('Exporting dashboard data...');
    alert('Data export feature would be implemented here');
}

function loadMoreIssues() {
    const loadMoreBtn = document.querySelector('.load-more-btn');
    loadMoreBtn.classList.add('loading');
    loadMoreBtn.textContent = 'Loading...';

    setTimeout(() => {
        loadMoreBtn.classList.remove('loading');
        loadMoreBtn.textContent = 'Load More Issues';
        // In real implementation, load more issues from API
        console.log('Loaded more issues');
    }, 1500);
}

function viewIssueDetails(issueId) {
    console.log('Viewing issue details for ID:', issueId);
    // In real implementation, open modal or navigate to issue detail page
    alert(`Issue details for issue #${issueId} would be shown here`);
}

// Add enhanced CSS for new elements
const additionalStyles = `
<style>
.modern-dashboard .dashboard-header {
    text-align: center;
    margin-bottom: 30px;
}

.header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
}

.header-text {
    flex: 1;
}

.header-actions {
    display: flex;
    gap: 10px;
}

.last-updated {
    font-size: 0.8rem;
    opacity: 0.7;
    text-align: center;
}

.stats-card {
    position: relative;
    overflow: hidden;
}

.stat-icon {
    font-size: 2rem;
    margin-bottom: 10px;
}

.stat-sparkline {
    margin-top: 10px;
    opacity: 0.7;
}

.filters-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.filters-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 15px;
    margin-bottom: 20px;
}

.filter-group label {
    display: block;
    margin-bottom: 5px;
    font-weight: 600;
    color: var(--text-secondary);
    font-size: 0.9rem;
}

.search-group {
    display: flex;
    gap: 10px;
}

.search-group .chainlit-input {
    flex: 1;
    margin-bottom: 0;
}

.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.map-controls, .chart-controls, .issues-controls {
    display: flex;
    gap: 5px;
}

.map-control-btn, .chart-control-btn, .issues-control-btn {
    padding: 6px 12px;
    border: 1px solid var(--border-color);
    background: var(--card-background);
    border-radius: 6px;
    font-size: 0.8rem;
    cursor: pointer;
    transition: all 0.2s ease;
}

.map-control-btn.active, .chart-control-btn.active, .issues-control-btn.active {
    background: var(--primary-color);
    color: white;
    border-color: var(--primary-color);
}

.map-placeholder {
    text-align: center;
    width: 100%;
}

.map-icon {
    font-size: 3rem;
    margin-bottom: 10px;
}

.map-loading {
    margin-top: 10px;
    font-size: 0.8rem;
    opacity: 0.6;
}

.issues-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 20px;
    padding-top: 15px;
    border-top: 1px solid var(--border-color);
}

.issues-count {
    font-size: 0.8rem;
    color: var(--text-secondary);
}

.issue-title {
    margin: 10px 0;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-color);
}

.issue-description {
    margin: 0 0 10px 0;
    color: var(--text-secondary);
    line-height: 1.4;
}

.issue-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.issue-meta {
    color: var(--text-secondary);
    font-size: 0.8rem;
}

.issue-status {
    padding: 3px 8px;
    border-radius: 12px;
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
}

.status-active { background: rgba(52, 168, 83, 0.1); color: var(--secondary-color); }
.status-in-progress { background: rgba(251, 188, 4, 0.1); color: var(--warning-color); }
.status-critical { background: rgba(234, 67, 53, 0.1); color: var(--accent-color); }
.status-pending { background: rgba(95, 99, 104, 0.1); color: var(--text-secondary); }

.chart-container {
    position: relative;
    height: 200px;
}

.chart-placeholder {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
}

.chart-icon {
    font-size: 2rem;
    margin-bottom: 5px;
}

.animate-in {
    animation: slideInUp 0.6s ease-out;
}

@keyframes slideInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.clear-filters-btn {
    padding: 8px 16px;
    font-size: 0.9rem;
}

.refresh-btn, .export-btn {
    padding: 10px 20px;
    font-size: 0.9rem;
}

.load-more-btn {
    width: 100%;
    margin-bottom: 10px;
}

/* Responsive adjustments */
@media (max-width: 768px) {
    .header-content {
        flex-direction: column;
        gap: 15px;
    }

    .header-actions {
        width: 100%;
        justify-content: center;
    }

    .filters-grid {
        grid-template-columns: 1fr;
    }

    .card-header {
        flex-direction: column;
        align-items: flex-start;
        gap: 10px;
    }

    .issues-footer {
        flex-direction: column;
        gap: 10px;
        align-items: center;
    }
}
</style>
`;

document.head.insertAdjacentHTML('beforeend', additionalStyles);

// ========== API Integration Functions ==========

/**
 * Fetch issues from the Policymaker API
 */
async function fetchIssuesFromAPI() {
    try {
        const params = new URLSearchParams();
        if (dashboardData.filters.category) params.append('category', dashboardData.filters.category);
        if (dashboardData.filters.region) params.append('location', dashboardData.filters.region);
        if (dashboardData.filters.priority) params.append('priority', dashboardData.filters.priority);
        if (dashboardData.filters.status) params.append('status', dashboardData.filters.status);

        const response = await fetch(`${API_BASE_URL}/issues?${params}`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        dashboardData.issues = data.data || [];
        return dashboardData.issues;
    } catch (error) {
        console.error('Error fetching issues:', error);
        // Fall back to sample data if API is unavailable
        return [];
    }
}

/**
 * Fetch statistics from the Policymaker API
 */
async function fetchStatisticsFromAPI() {
    try {
        const response = await fetch(`${API_BASE_URL}/statistics`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        const stats = data.data || {};
        
        // Update dashboard with real data
        dashboardData.totalIssues = stats.total_issues || 0;
        dashboardData.highPriority = stats.high_priority_count || 0;
        dashboardData.avgResponseTime = stats.avg_response_time || 0;
        
        // Update UI
        document.getElementById('total-issues').textContent = dashboardData.totalIssues.toLocaleString();
        document.getElementById('high-priority').textContent = dashboardData.highPriority;
        document.getElementById('avg-response').textContent = dashboardData.avgResponseTime.toFixed(1) + 'h';
        
        return stats;
    } catch (error) {
        console.error('Error fetching statistics:', error);
        return null;
    }
}

/**
 * Fetch available categories
 */
async function fetchCategoriesFromAPI() {
    try {
        const response = await fetch(`${API_BASE_URL}/categories`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        return data.data || [];
    } catch (error) {
        console.error('Error fetching categories:', error);
        return ['healthcare', 'infrastructure', 'education', 'water_sanitation', 'electricity', 'agriculture', 'security', 'governance'];
    }
}

/**
 * Fetch available regions
 */
async function fetchRegionsFromAPI() {
    try {
        const response = await fetch(`${API_BASE_URL}/regions`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        return data.data || [];
    } catch (error) {
        console.error('Error fetching regions:', error);
        return ['Western Area', 'Northern Province', 'Southern Province', 'Eastern Province'];
    }
}

/**
 * Submit policymaker response to an issue
 */
async function submitPolicymakerResponse(issueId, responderId, responseText) {
    try {
        const response = await fetch(`${API_BASE_URL}/issues/${issueId}/respond`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                responder_id: responderId,
                response_text: responseText
            })
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        console.log('Response submitted successfully:', data);
        return data;
    } catch (error) {
        console.error('Error submitting response:', error);
        throw error;
    }
}

/**
 * Update issue status
 */
async function updateIssueStatusAPI(issueId, newStatus) {
    try {
        const response = await fetch(`${API_BASE_URL}/issues/${issueId}/status`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                new_status: newStatus
            })
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        console.log('Status updated successfully:', data);
        return data;
    } catch (error) {
        console.error('Error updating status:', error);
        throw error;
    }
}

/**
 * Initialize dashboard with API data
 */
async function initializeDashboardWithAPI() {
    console.log('Initializing dashboard with API data...');
    
    // Fetch statistics
    await fetchStatisticsFromAPI();
    
    // Fetch and populate issues
    const issues = await fetchIssuesFromAPI();
    if (issues && issues.length > 0) {
        populateIssuesListFromAPI(issues);
    }
}

/**
 * Populate issues list from API data
 */
function populateIssuesListFromAPI(issues) {
    const issuesList = document.getElementById('issues-list');
    if (!issuesList) return;

    issuesList.innerHTML = issues.map(issue => `
        <div class="issue-item" data-id="${issue.id}" onclick="viewIssueDetails('${issue.id}')">
            <div class="issue-header">
                <span class="issue-category ${issue.category}">${getCategoryIcon(issue.category)} ${issue.category.charAt(0).toUpperCase() + issue.category.slice(1)}</span>
                <span class="issue-priority ${issue.priority || 'medium'}">🔴 ${(issue.priority || 'medium').charAt(0).toUpperCase() + (issue.priority || 'medium').slice(1)}</span>
            </div>
            <h4 class="issue-title">${issue.title || issue.description || 'No title'}</h4>
            <p class="issue-description">${issue.description || issue.title || 'No description'}</p>
            <div class="issue-footer">
                <small class="issue-meta">📍 ${issue.location || 'Unknown'} • 🕒 ${issue.created_at ? new Date(issue.created_at).toLocaleDateString() : 'Unknown'}</small>
                <span class="issue-status status-${issue.status || 'pending'}">${(issue.status || 'pending').replace('-', ' ')}</span>
            </div>
        </div>
    `).join('');
    
    const issuesCount = document.querySelector('.issues-count');
    if (issuesCount) {
        issuesCount.textContent = `Showing 1-${Math.min(10, issues.length)} of ${issues.length} issues`;
    }
}