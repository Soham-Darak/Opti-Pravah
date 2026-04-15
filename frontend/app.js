const API_BASE = "http://127.0.0.1:8000";

let map;
let trackLines = {};
let stationsData = {};
let trainMarkers = {};
let activeLiveInterval = null;
let selectedTrainId = null;

document.addEventListener("DOMContentLoaded", () => {
    initMap();
    startClock();
    document.getElementById("action-reroute").addEventListener("click", handleReroute);
});

function startClock() {
    setInterval(() => {
        const now = new Date();
        document.getElementById("clock").textContent = now.toLocaleTimeString();
    }, 1000);
}

async function initMap() {
    // Basic init
    map = L.map('map', { zoomControl: false }).setView([19.5, 76.5], 7);
    
    // Light map style, inverted via CSS to match dark theme flawlessly
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OPTI_PRAVAH'
    }).addTo(map);

    try {
        const res = await fetch(`${API_BASE}/network-topology`);
        if (!res.ok) throw new Error("Topology fetch failed");
        
        const data = await res.json();
        stationsData = data.stations;
        
        // Draw tracks
        data.edges.forEach(edge => {
            const u = data.stations[edge.source];
            const v = data.stations[edge.destination];
            if (u && v) {
                const line = L.polyline([
                    [u.lat, u.lon],
                    [v.lat, v.lon]
                ], {
                    color: '#1f2937', // dark blueish
                    weight: 2,
                    opacity: 0.8
                }).addTo(map);
                
                const key1 = `${edge.source}-${edge.destination}`;
                const key2 = `${edge.destination}-${edge.source}`;
                trackLines[key1] = line;
                trackLines[key2] = line;
            }
        });

        // Plot Stations
        Object.entries(data.stations).forEach(([id, st]) => {
            L.circleMarker([st.lat, st.lon], {
                radius: 4,
                fillColor: '#94a3b8',
                color: '#fff',
                weight: 1,
                opacity: 0.5,
                fillOpacity: 1
            }).addTo(map).bindPopup(`<b>${id}</b><br>${st.name}`);
        });

        const bounds = Object.values(data.stations).map(st => [st.lat, st.lon]);
        if (bounds.length > 0) {
            map.fitBounds(bounds, { padding: [50, 50] });
        }
        
        // Let it breathe, then launch telemetry
        setTimeout(launchTelemetry, 500);

    } catch (e) {
        console.error("Error booting map:", e);
    }
}

function launchTelemetry() {
    pollLiveStatus();
    activeLiveInterval = setInterval(pollLiveStatus, 3000);
}

async function pollLiveStatus() {
    try {
        const res = await fetch(`${API_BASE}/live-status`);
        if (!res.ok) return;
        
        const data = await res.json();
        const trains = data.live_trains;
        
        updateDashboardState(trains);
        renderTrainList(trains);
        animateMapMarkers(trains);
        
        if (selectedTrainId) {
            updateSelectionDetail(trains.find(t => t.train_id === selectedTrainId));
        }

    } catch (err) {
        console.error("Live Status Endpoint Unreachable");
    }
}

function updateDashboardState(trains) {
    document.getElementById("event-count").textContent = trains.length;
    
    let onTime = 0, delayed = 0, critical = 0;
    trains.forEach(t => {
        if (t.status === "on-time") onTime++;
        if (t.status === "delayed") delayed++;
        if (t.status === "critical") critical++;
    });
    
    document.getElementById("count-ontime").textContent = onTime;
    document.getElementById("count-delayed").textContent = delayed;
    document.getElementById("count-critical").textContent = critical;
}

function renderTrainList(trains) {
    const listEl = document.getElementById("train-list");
    
    // Convert to map to preserve interaction state efficiently
    let html = "";
    trains.forEach(t => {
        const statusClass = t.status === "on-time" ? "" : t.status;
        const statusText = t.status.replace("-", " ");
        
        let cBorder = "#22c55e"; // default
        if (statusClass === "delayed") cBorder = "#eab308";
        if (statusClass === "critical") cBorder = "#ef4444";
        
        const isSelected = selectedTrainId === t.train_id ? "background: rgba(255,255,255,0.1);" : "";
        
        html += `
            <div class="train-card" style="border-left-color: ${cBorder}; ${isSelected}" onclick="selectTrain('${t.train_id}')">
                <div class="train-header">
                    <span class="t-id">${t.train_id}</span>
                    <span class="t-status ${statusClass}">${statusText}</span>
                </div>
                <div class="t-name">${t.train_name}</div>
                <div class="t-route">${t.source} → ${t.destination}</div>
                <div class="t-metrics">
                    <span>Delay: ${Math.round(t.delay)}m</span>
                    <span>Cong: ${Math.round(t.congestion_level*100)}%</span>
                </div>
            </div>
        `;
    });
    
    listEl.innerHTML = html;
}

function animateMapMarkers(trains) {
    const activeIds = new Set(trains.map(t => t.train_id));
    
    // Clean up dead markers
    Object.keys(trainMarkers).forEach(id => {
        if (!activeIds.has(id)) {
            map.removeLayer(trainMarkers[id].marker);
            delete trainMarkers[id];
        }
    });
    
    trains.forEach(t => {
        const u = stationsData[t.source];
        const v = stationsData[t.destination];
        if (!u || !v) return;
        
        // Random progress representation for visual flair
        // In real system, would be distance calculated via live GPS
        if (!trainMarkers[t.train_id]) {
            let color = '#22c55e';
            if (t.status === 'delayed') color = '#eab308';
            if (t.status === 'critical') color = '#ef4444';
            
            const marker = L.circleMarker([u.lat, u.lon], {
                radius: 6,
                fillColor: color,
                color: '#fff',
                weight: 1.5,
                fillOpacity: 1
            }).addTo(map);
            
            // Random progress offset so they don't jump together
            const progress = Math.random(); 
            
            trainMarkers[t.train_id] = { marker, progress };
        } else {
            // update color dynamically
            let color = '#22c55e';
            if (t.status === 'delayed') color = '#eab308';
            if (t.status === 'critical') color = '#ef4444';
            trainMarkers[t.train_id].marker.setStyle({ fillColor: color });
        }
        
        const m = trainMarkers[t.train_id];
        m.progress += 0.02 * (t.speed / 100); // map visual speed
        if(m.progress > 1) m.progress = 0;
        
        const lat = u.lat + (v.lat - u.lat) * m.progress;
        const lon = u.lon + (v.lon - u.lon) * m.progress;
        m.marker.setLatLng([lat, lon]);
        
        // highlight selected on map
        if (t.train_id === selectedTrainId) {
            m.marker.setStyle({ radius: 10, weight: 3 });
        } else {
            m.marker.setStyle({ radius: 6, weight: 1.5 });
        }
    });
}

// Global scope binding for card onclick
window.selectTrain = function(tId) {
    selectedTrainId = tId;
    document.getElementById("action-reroute").style.display = "block";
    document.getElementById("route-output-msg").textContent = "";
    document.getElementById("train-detail").style.display = "block";
    
    // Clear neon paths on map
    Object.values(trackLines).forEach(line => {
        line.setStyle({color: '#1f2937', weight: 2, opacity: 0.8, dashArray: null});
    });
    
    pollLiveStatus(); // Force instant refresh for UI response
}

function updateSelectionDetail(t) {
    if (!t) return;
    document.getElementById("detail-id").textContent = t.train_id;
    document.getElementById("detail-name").textContent = `${t.train_name} [${t.source} → ${t.destination}]`;
    document.getElementById("detail-congestion").textContent = Math.round(t.congestion_level*100) + "%";
    document.getElementById("detail-weather").textContent = t.weather;
    document.getElementById("detail-passengers").textContent = t.passengers;
    document.getElementById("detail-steps").textContent = t.steps_remaining;
    
    const delayNum = Math.round(t.delay);
    document.getElementById("detail-delay").textContent = delayNum;
    const dlEl = document.getElementById("detail-delay");
    if (t.status === "on-time") dlEl.style.color = "var(--on-time)";
    else if (t.status === "delayed") dlEl.style.color = "var(--delayed)";
    else dlEl.style.color = "var(--critical)";
    
    // Keep reference in the DOM for Reroute button
    document.getElementById("action-reroute").dataset.tid = t.train_id;
    document.getElementById("action-reroute").dataset.src = t.source;
    document.getElementById("action-reroute").dataset.dest = t.destination;
    document.getElementById("action-reroute").dataset.speed = t.speed;
    document.getElementById("action-reroute").dataset.delay = t.delay;
    document.getElementById("action-reroute").dataset.weather = t.weather;
    document.getElementById("action-reroute").dataset.cong = t.congestion_level;
}

async function handleReroute() {
    const btn = document.getElementById("action-reroute");
    const msgEl = document.getElementById("route-output-msg");
    const tid = btn.dataset.tid;
    
    btn.textContent = "CALCULATING...";
    msgEl.textContent = "";

    try {
        const payload = {
            train_id: tid,
            source: btn.dataset.src,
            destination: btn.dataset.dest, // note: backend now slices this up correctly
            speed: parseFloat(btn.dataset.speed),
            congestion_level: parseFloat(btn.dataset.cong),
            weather: btn.dataset.weather,
            previous_delay: parseFloat(btn.dataset.delay),
            conflict_detected: 1, // force true to simulate necessity
            route_length: 120 
        };

        const response = await fetch(`${API_BASE}/auto-reroute`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });
        
        if (response.ok) {
            const data = await response.json();
            
            if (data.rerouted) {
                msgEl.innerHTML = `Diverted Successfully [Reason: ${data.reroute_reason}].<br>Deviation: ${(data.deviation_score*100).toFixed(1)}%`;
                msgEl.style.color = "var(--on-time)";
                
                // Neon highlight the specific new multi-stop path
                const path = data.new_path;
                for(let i = 0; i < path.length - 1; i++) {
                    const key = `${path[i]}-${path[i+1]}`;
                    const revKey = `${path[i+1]}-${path[i]}`;
                    if(trackLines[key]) {
                        trackLines[key].setStyle({ color: '#22c55e', opacity: 1, weight: 5 });
                    } else if (trackLines[revKey]) {
                        trackLines[revKey].setStyle({ color: '#22c55e', opacity: 1, weight: 5 });
                    }
                }
                
                if (data.avoided_blocks) {
                    data.avoided_blocks.forEach(bid => {
                        if (trackLines[bid]) trackLines[bid].setStyle({ color: 'orange', weight: 4 });
                    });
                }
            } else {
                msgEl.textContent = "No safe Alternate Paths Discovered.";
                msgEl.style.color = "var(--critical)";
            }
        } else {
            msgEl.textContent = "API Error computing reroute.";
            msgEl.style.color = "var(--critical)";
        }
    } catch(err) {
        msgEl.textContent = "Failed. Backend offline.";
        msgEl.style.color = "var(--critical)";
    } finally {
        btn.textContent = "EXECUTE AUTO-REROUTE";
    }
}
