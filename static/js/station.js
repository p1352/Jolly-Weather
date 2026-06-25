/* /home/romain/Python/StationMeteo/static/js/station.js */

// ==========================================================================
// 1. SERVICES ET CONSTANTES D'AFFICHAGE (ICÔNES SVG)
// ==========================================================================

const WEATHER_ICONS_SVG = {
    "clear": `
        <svg viewBox="0 0 64 64" class="sun-spin">
            <circle cx="32" cy="32" r="12" fill="#FFD700" filter="drop-shadow(0 0 6px #FFD700)"/>
            <g stroke="#FFD700" stroke-width="3" stroke-linecap="round">
                <line x1="32" y1="8" x2="32" y2="14" />
                <line x1="32" y1="50" x2="32" y2="56" />
                <line x1="8" y1="32" x2="14" y2="32" />
                <line x1="50" y1="32" x2="56" y2="32" />
                <line x1="15" y1="15" x2="19.2" y2="19.2" />
                <line x1="44.8" y1="44.8" x2="49" y2="44.8" />
                <line x1="15" y1="49" x2="19.2" y2="44.8" />
                <line x1="44.8" y1="19.2" x2="49" y2="15" />
            </g>
        </svg>`,
    
    "mostly_clear": `
        <svg viewBox="0 0 64 64">
            <g class="sun-spin">
                <circle cx="24" cy="24" r="9" fill="#FFD700"/>
                <g stroke="#FFD700" stroke-width="2.5" stroke-linecap="round">
                    <line x1="24" y1="6" x2="24" y2="10"/>
                    <line x1="24" y1="38" x2="24" y2="42"/>
                    <line x1="6" y1="24" x2="10" y2="24"/>
                    <line x1="38" y1="24" x2="42" y2="24"/>
                </g>
            </g>
            <path class="cloud-drift" d="M46,42a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,57H46a9,9,0,0,0,0-18Z" fill="#888" stroke="#333" stroke-width="2"/>
        </svg>`,
        
    "partly_cloudy": `
        <svg viewBox="0 0 64 64">
            <g class="sun-spin">
                <circle cx="22" cy="22" r="9" fill="#FFD700"/>
                <g stroke="#FFD700" stroke-width="2" stroke-linecap="round">
                    <line x1="22" y1="6" x2="22" y2="10"/>
                    <line x1="22" y1="34" x2="22" y2="38"/>
                    <line x1="6" y1="22" x2="10" y2="22"/>
                    <line x1="38" y1="22" x2="42" y2="22"/>
                </g>
            </g>
            <path class="cloud-drift" d="M46,40a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,55H46a9,9,0,0,0,0-18Z" fill="#AAAAAA" stroke="#333" stroke-width="2"/>
        </svg>`,
        
    "mostly_cloudy": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,38a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,53H46a9,9,0,0,0,0-15Z" fill="#BBBBBB" stroke="#333" stroke-width="2"/>
            <g class="sun-spin" style="opacity:0.6;">
                <circle cx="18" cy="18" r="6" fill="#FFD700"/>
            </g>
        </svg>`,
        
    "overcast": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,38a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,53H46a9,9,0,0,0,0-15Z" fill="#555555" stroke="#222" stroke-width="2"/>
            <path class="cloud-drift" d="M36,28a9,9,0,0,0-17.5-2.5,7,7,0,0,0-5,6.5,8,8,0,0,0,8,8h14.5a7,7,0,0,0,0-12Z" fill="#777777" style="opacity:0.8;"/>
        </svg>`,
        
    "fog": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#555" opacity="0.7"/>
            <g stroke="#AAAAAA" stroke-width="3" stroke-linecap="round" class="fog-drift">
                <line x1="16" y1="50" x2="48" y2="50" />
                <line x1="12" y1="55" x2="44" y2="55" />
                <line x1="20" y1="45" x2="52" y2="45" />
            </g>
        </svg>`,
        
    "light_fog": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#666" opacity="0.6"/>
            <g stroke="#888" stroke-width="2.5" stroke-linecap="round" class="fog-drift">
                <line x1="16" y1="50" x2="48" y2="50" />
                <line x1="18" y1="55" x2="42" y2="55" />
            </g>
        </svg>`,
        
    "drizzle": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,34a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,49H46a9,9,0,0,0,0-15Z" fill="#555"/>
            <g stroke="#00BFFF" stroke-width="2" stroke-linecap="round" class="rain-fall">
                <line x1="22" y1="52" x2="18" y2="58" />
                <line x1="32" y1="52" x2="28" y2="58" />
                <line x1="42" y1="52" x2="38" y2="58" />
            </g>
        </svg>`,
        
    "rain": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#444"/>
            <g stroke="#00BFFF" stroke-width="3" stroke-linecap="round" class="rain-fall">
                <line x1="22" y1="50" x2="18" y2="59" />
                <line x1="32" y1="50" x2="28" y2="59" />
                <line x1="42" y1="50" x2="38" y2="59" />
                <line x1="18" y1="53" x2="14" y2="62" opacity="0.5"/>
                <line x1="46" y1="53" x2="42" y2="62" opacity="0.5"/>
            </g>
        </svg>`,
        
    "light_rain": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#555"/>
            <g stroke="#00BFFF" stroke-width="2" stroke-linecap="round" class="rain-fall">
                <line x1="22" y1="50" x2="18" y2="58" />
                <line x1="36" y1="50" x2="32" y2="58" />
            </g>
        </svg>`,
        
    "moderate_rain": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#444"/>
            <g stroke="#00BFFF" stroke-width="3" stroke-linecap="round" class="rain-fall">
                <line x1="22" y1="50" x2="18" y2="59" />
                <line x1="32" y1="50" x2="28" y2="59" />
                <line x1="42" y1="50" x2="38" y2="59" />
            </g>
        </svg>`,
        
    "heavy_rain": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#222"/>
            <g stroke="#00BFFF" stroke-width="3.5" stroke-linecap="round" class="rain-fall-heavy">
                <line x1="20" y1="48" x2="15" y2="60" />
                <line x1="28" y1="48" x2="23" y2="60" />
                <line x1="36" y1="48" x2="31" y2="60" />
                <line x1="44" y1="48" x2="39" y2="60" />
            </g>
        </svg>`,
        
    "freezing_rain": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#444"/>
            <g stroke="#E0FFFF" stroke-width="2.5" stroke-linecap="round" class="rain-fall">
                <line x1="22" y1="50" x2="18" y2="58" />
                <line x1="42" y1="50" x2="38" y2="58" />
            </g>
            <circle cx="32" cy="54" r="2.5" fill="#E0FFFF" class="snow-fall"/>
        </svg>`,
        
    "snow": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#444"/>
            <g fill="#FFFFFF" class="snow-fall">
                <circle cx="22" cy="50" r="3" />
                <circle cx="32" cy="54" r="3" />
                <circle cx="42" cy="50" r="3" />
                <circle cx="16" cy="56" r="2" opacity="0.6"/>
                <circle cx="48" cy="56" r="2" opacity="0.6"/>
            </g>
        </svg>`,
        
    "light_snow": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#555"/>
            <g fill="#FFFFFF" class="snow-fall">
                <circle cx="24" cy="50" r="2.5" />
                <circle cx="38" cy="53" r="2.5" />
            </g>
        </svg>`,
        
    "heavy_snow": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#333"/>
            <g fill="#FFFFFF" class="snow-fall-heavy">
                <circle cx="20" cy="49" r="3.5" />
                <circle cx="28" cy="53" r="3.5" />
                <circle cx="36" cy="49" r="3.5" />
                <circle cx="44" cy="53" r="3.5" />
                <circle cx="15" cy="56" r="2.5" />
                <circle cx="49" cy="56" r="2.5" />
            </g>
        </svg>`,
        
    "thunderstorm": `
        <svg viewBox="0 0 64 64">
            <path class="cloud-drift" d="M46,32a12,12,0,0,0-23.4-3.4,9,9,0,0,0-6.6,8.7A10,10,0,0,0,26,47H46a9,9,0,0,0,0-15Z" fill="#222"/>
            <polygon points="32,44 24,53 31,53 28,62 38,51 31,51" fill="#FFD700" class="lightning-flash"/>
        </svg>`,
        
    "tornado": `
        <svg viewBox="0 0 64 64" class="tornado-spin">
            <g stroke="#888" stroke-width="3" stroke-linecap="round">
                <ellipse cx="32" cy="16" rx="20" ry="4" fill="none" />
                <ellipse cx="32" cy="24" rx="16" ry="3.5" fill="none" />
                <ellipse cx="32" cy="32" rx="12" ry="3" fill="none" />
                <ellipse cx="32" cy="40" rx="8" ry="2.5" fill="none" />
                <ellipse cx="32" cy="48" rx="4" ry="2" fill="none" />
                <line x1="32" y1="48" x2="32" y2="56" />
            </g>
        </svg>`
};

// Obtenir l'icône de secours si un code n'est pas géré explicitement
function getWeatherIconSvg(code) {
    if (code === undefined || code === null) return WEATHER_ICONS_SVG["clear"];
    const lower = String(code).toLowerCase();
    
    if (WEATHER_ICONS_SVG[lower]) {
        return WEATHER_ICONS_SVG[lower];
    }
    
    if (lower.includes("partly_sunny")) {
        return WEATHER_ICONS_SVG["partly_cloudy"];
    }
    
    // Groupements génériques
    if (lower.includes("rain_shower") || lower.includes("shower")) {
        return WEATHER_ICONS_SVG["rain"];
    }
    if (lower.includes("rain") || lower.includes("drizzle")) {
        return WEATHER_ICONS_SVG["rain"];
    }
    if (lower.includes("snow")) {
        return WEATHER_ICONS_SVG["snow"];
    }
    if (lower.includes("thunderstorm")) {
        return WEATHER_ICONS_SVG["thunderstorm"];
    }
    if (lower.includes("fog")) {
        return WEATHER_ICONS_SVG["fog"];
    }
    if (lower.includes("cloudy")) {
        return WEATHER_ICONS_SVG["mostly_cloudy"];
    }
    if (lower.includes("clear") || lower.includes("sunny")) {
        return WEATHER_ICONS_SVG["clear"];
    }
    
    return WEATHER_ICONS_SVG["clear"]; // fallback par défaut
}


// ==========================================================================
// 2. GESTION DU HORLOGE ET DE LA DATE (TEMPS RÉEL JS)
// ==========================================================================

let userTimezone = "Europe/Paris"; // Valeur par défaut

function initClock() {
    setInterval(updateClock, 1000);
    updateClock(); // Appel immédiat
}

function updateClock() {
    const hoursMinsElement = document.getElementById("clock-hours-mins");
    const secondsElement = document.getElementById("clock-seconds");
    const lcdDateElement = document.getElementById("lcd-date");
    const fullDateElement = document.getElementById("full-date");

    if (!hoursMinsElement || !secondsElement) return;

    const now = new Date();
    
    // Lire le format d'heure (12h vs 24h) stocké localement
    const timeFormat = localStorage.getItem("time_format") || "24h";
    
    // Options pour l'heure selon le fuseau horaire utilisateur
    const timeOptions = {
        timeZone: userTimezone,
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: timeFormat === "12h"
    };

    try {
        const timeFormatter = new Intl.DateTimeFormat('fr-FR', timeOptions);
        const parts = timeFormatter.formatToParts(now);
        
        let hour = "";
        let minute = "";
        let second = "";
        let dayPeriod = ""; // AM/PM

        parts.forEach(part => {
            if (part.type === "hour") hour = part.value;
            else if (part.type === "minute") minute = part.value;
            else if (part.type === "second") second = part.value;
            else if (part.type === "dayPeriod") dayPeriod = ` ${part.value.toUpperCase()}`;
        });

        // Séparateur ":" clignotant
        const sep = now.getSeconds() % 2 === 0 ? ":" : "<span class='blink'>:</span>";
        
        hoursMinsElement.innerHTML = `${hour}${sep}${minute}${dayPeriod}`;
        secondsElement.innerHTML = `:${second}`;

        // Options pour la date
        const dateOptions = {
            timeZone: userTimezone,
            weekday: 'short',
            day: '2-digit',
            month: '2-digit',
            year: 'numeric'
        };
        const dateFormatter = new Intl.DateTimeFormat('fr-FR', dateOptions);
        const dateParts = dateFormatter.formatToParts(now);
        
        let weekday = "";
        let day = "";
        let month = "";
        let year = "";

        dateParts.forEach(part => {
            if (part.type === "weekday") weekday = part.value.toUpperCase();
            else if (part.type === "day") day = part.value;
            else if (part.type === "month") month = part.value;
            else if (part.type === "year") year = part.value;
        });

        // Format LCD Date : ex: "SAM. 13 / 07"
        if (lcdDateElement) {
            // Nettoyer les éventuels points du weekday fr (ex: "sam." -> "SAM")
            const cleanWeekday = weekday.replace(".", "");
            lcdDateElement.innerHTML = `${cleanWeekday} ${day} / ${month}`;
        }

        // Format complet textuel : ex: "Samedi 13 Juillet 2026"
        if (fullDateElement) {
            const longDateOptions = {
                timeZone: userTimezone,
                weekday: 'long',
                day: 'numeric',
                month: 'long',
                year: 'numeric'
            };
            const longDateFormatter = new Intl.DateTimeFormat('fr-FR', longDateOptions);
            fullDateElement.innerText = longDateFormatter.format(now);
        }

    } catch (e) {
        console.error("Erreur mise à jour horloge locale:", e);
    }
}


// ==========================================================================
// 3. DESSIN DE LA ROSE DES VENTS (HTML5 CANVAS)
// ==========================================================================

let currentWindAngle = 0; // Direction actuelle de l'aiguille

function drawWindRose(degrees, speedText) {
    const canvas = document.getElementById("wind-rose-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const width = canvas.width;
    const height = canvas.height;
    const cx = width / 2;
    const cy = height / 2;
    const radius = cx - 10;

    // Transition d'angle fluide vers le nouveau degré (en radians)
    const targetRad = (degrees * Math.PI) / 180;
    
    // Animation d'aiguille simplifiée
    currentWindAngle = targetRad; 

    // Effacer le canvas
    ctx.clearRect(0, 0, width, height);

    // 1. Cercle extérieur de fond (vert sombre LCD)
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, 2 * Math.PI);
    ctx.fillStyle = "#011c08"; // fond vert sombre
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = "#00FF7F"; // bordure verte brillante
    ctx.stroke();

    // 2. Cercles concentriques d'aide de lecture
    ctx.beginPath();
    ctx.arc(cx, cy, radius - 15, 0, 2 * Math.PI);
    ctx.strokeStyle = "rgba(0, 255, 127, 0.15)";
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(cx, cy, radius - 35, 0, 2 * Math.PI);
    ctx.stroke();

    // 3. Dessiner les points cardinaux (N, S, E, O / W)
    ctx.font = "900 13px 'Orbitron', sans-serif";
    ctx.fillStyle = "#00FF7F";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    // Nord
    ctx.fillText("N", cx, cy - radius + 10);
    // Sud
    ctx.fillText("S", cx, cy + radius - 10);
    // Est
    ctx.fillText("E", cx + radius - 10, cy);
    // Ouest (O pour Français)
    ctx.fillText("O", cx - radius + 10, cy);

    // Dessiner de petites graduations tous les 30 degrés
    ctx.strokeStyle = "rgba(0, 255, 127, 0.3)";
    ctx.lineWidth = 1;
    for (let angle = 0; angle < 360; angle += 30) {
        if (angle % 90 === 0) continue; // passer les cardinaux
        const rad = (angle * Math.PI) / 180;
        const startX = cx + (radius - 8) * Math.sin(rad);
        const startY = cy - (radius - 8) * Math.cos(rad);
        const endX = cx + radius * Math.sin(rad);
        const endY = cy - radius * Math.cos(rad);
        ctx.beginPath();
        ctx.moveTo(startX, startY);
        ctx.lineTo(endX, endY);
        ctx.stroke();
    }

    // 4. Dessiner l'aiguille directionnelle rotative (style boussole)
    // Sauvegarder l'état
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(currentWindAngle); // Rotation vers la direction du vent

    // Dessiner la flèche pointant vers d'où vient le vent (ou vers où il va)
    // Traditionnellement, l'aiguille pointe d'où vient le vent.
    // Tête de flèche (Verte brillante, pointe vers le haut)
    ctx.beginPath();
    ctx.moveTo(0, -radius + 18); // pointe
    ctx.lineTo(-7, -radius + 35); // gauche
    ctx.lineTo(7, -radius + 35); // droite
    ctx.closePath();
    ctx.fillStyle = "#FFD700"; // Jaune d'or pour la tête d'aiguille critique
    ctx.fill();

    // Corps de l'aiguille
    ctx.beginPath();
    ctx.moveTo(-1.5, -radius + 35);
    ctx.lineTo(-1.5, radius - 20);
    ctx.lineTo(1.5, radius - 20);
    ctx.lineTo(1.5, -radius + 35);
    ctx.closePath();
    ctx.fillStyle = "#00FF7F";
    ctx.fill();

    // Contrepoids arrière
    ctx.beginPath();
    ctx.arc(0, radius - 20, 4, 0, 2 * Math.PI);
    ctx.fillStyle = "#00FF7F";
    ctx.fill();

    ctx.restore();

    // 5. Masquer le centre de rotation avec un disque vide (pour laisser l'info en texte HTML)
    // On dessine l'ombre interne du hub central
    ctx.beginPath();
    ctx.arc(cx, cy, 35, 0, 2 * Math.PI);
    ctx.fillStyle = "#000000";
    ctx.fill();
    ctx.strokeStyle = "#1a1a1a";
    ctx.lineWidth = 1;
    ctx.stroke();
}


// ==========================================================================
// 4. RENDU DES DONNÉES MÉTÉO SUR L'INTERFACE
// ==========================================================================

function updateWeatherUI(data) {
    if (!data || !data.current) return;
    
    const cur = data.current;
    
    // Configurer le fuseau horaire de l'utilisateur
    if (cur.timezone) {
        userTimezone = cur.timezone;
    }
    
    // --- PANNEAU GAUCHE ---
    // Température et Ressenti
    const tempVal = cur.temperature !== undefined ? cur.temperature.toFixed(1) : "--.-";
    const tempEl = document.getElementById("ext-temp");
    if (tempEl) {
        tempEl.innerText = tempVal;
        // Effet glow pulsant en cas de canicule
        if (cur.temperature > 35) {
            tempEl.classList.add("pulse-glow-critical");
        } else {
            tempEl.classList.remove("pulse-glow-critical");
        }
    }
    
    const feelEl = document.getElementById("feel-temp");
    if (feelEl && cur.apparent_temperature !== undefined) {
        feelEl.innerText = `${cur.apparent_temperature.toFixed(1)} °C`;
    }

    // Humidité et Confort
    if (document.getElementById("ext-humidity")) {
        document.getElementById("ext-humidity").innerText = cur.humidity !== undefined ? cur.humidity : "--";
    }
    
    const comfortIndicator = document.getElementById("comfort-indicator");
    if (comfortIndicator && cur.comfort) {
        comfortIndicator.querySelector(".comfort-icon").innerText = cur.comfort.icon || "😐";
        comfortIndicator.querySelector(".comfort-text").innerText = cur.comfort.label || "ACCEPTABLE";
    }

    // Pluie
    // Récupérer la pluie accumulée ou la probabilité
    const rainAmount = (cur.precipitation && cur.precipitation.intensity !== undefined) ? cur.precipitation.intensity : 0.0;
    const rainValEl = document.getElementById("rain-value");
    if (rainValEl) {
        rainValEl.innerText = `${rainAmount.toFixed(2)} mm`;
    }
    
    const rainProgress = document.getElementById("rain-progress-bar");
    if (rainProgress) {
        // Hypothèse de progression max sur 20mm de pluie/jour
        const percent = Math.min((rainAmount / 20) * 100, 100);
        rainProgress.style.width = `${percent}%`;
    }

    // Pression
    const pressureEl = document.getElementById("pressure-value");
    if (pressureEl && cur.pressure !== undefined) {
        pressureEl.innerText = `${Math.round(cur.pressure)} hPa`;
    }
    
    // UV Index
    const uvValEl = document.getElementById("uv-value");
    const uvProgress = document.getElementById("uv-progress-bar");
    const uvRiskBadge = document.getElementById("uv-risk-badge");
    if (cur.uv_index !== undefined) {
        const uvIndex = parseFloat(cur.uv_index);
        let riskLabel = "FAIBLE";
        let riskClass = "low";
        if (uvIndex >= 11) {
            riskLabel = "EXTRÊME";
            riskClass = "extreme";
        } else if (uvIndex >= 8) {
            riskLabel = "TRÈS ÉLEVÉ";
            riskClass = "very-high";
        } else if (uvIndex >= 6) {
            riskLabel = "ÉLEVÉ";
            riskClass = "high";
        } else if (uvIndex >= 3) {
            riskLabel = "MODÉRÉ";
            riskClass = "moderate";
        }

        if (uvValEl) {
            uvValEl.innerText = uvIndex.toFixed(1);
            uvValEl.className = "uv-value lcd-text text-green";
            if (uvIndex >= 8) {
                uvValEl.classList.add("uv-extreme");
            } else if (uvIndex >= 6) {
                uvValEl.classList.add("uv-high");
            }
        }
        if (uvRiskBadge) {
            uvRiskBadge.innerText = riskLabel;
            uvRiskBadge.className = "uv-risk-badge " + riskClass;
        }
        if (uvProgress) {
            const uvPercent = Math.min((uvIndex / 11) * 100, 100);
            uvProgress.style.width = `${uvPercent}%`;
            // Changer la couleur de la barre selon dangerosité
            if (uvIndex >= 6) {
                uvProgress.className = "progress-bar progress-orange";
            } else {
                uvProgress.className = "progress-bar progress-green";
            }
        }
    }

    // Luminosité (Meteosource peut renvoyer la radiation globale, on l'estime)
    const luxEl = document.getElementById("lux-value");
    if (luxEl) {
        // La radiation solaire est renvoyée en W/m2, estimation en Lux (kLux) : ~ 1 W/m2 ≈ 0.12 kLux
        const radiation = cur.irradiance !== undefined ? cur.uv_index * 120 : 150; // Approximation de repli ou valeur réelle
        const kLux = (radiation * 0.12) / 10;
        luxEl.innerText = `${kLux.toFixed(1)} kLux`;
    }

    // --- PANNEAU CENTRAL ---
    const wind = cur.wind || {};
    const windSpeed = wind.speed_kmh !== undefined ? Math.round(wind.speed_kmh) : 0;
    const windSpeedEl = document.getElementById("wind-speed");
    if (windSpeedEl) {
        windSpeedEl.innerText = windSpeed;
        if (windSpeed > 60) {
            windSpeedEl.classList.add("pulse-glow-critical");
        } else {
            windSpeedEl.classList.remove("pulse-glow-critical");
        }
    }
    
    // Direction précise en degrés avec calcul de secours si wind.angle est manquant
    let windAngleDegrees = 0;
    const cardinalAnglesFallback = {
        "N": 0, "NNE": 22.5, "NE": 45, "ENE": 67.5, "E": 90, "ESE": 112.5,
        "SE": 135, "SSE": 157.5, "S": 180, "SSW": 202.5, "SW": 225, "WSW": 247.5,
        "W": 270, "WNW": 292.5, "NW": 315, "NNW": 337.5
    };

    if (wind.angle !== undefined && wind.angle !== null) {
        windAngleDegrees = parseFloat(wind.angle);
    } else if (wind.dir) {
        const dirUpper = wind.dir.toUpperCase();
        if (cardinalAnglesFallback[dirUpper] !== undefined) {
            windAngleDegrees = cardinalAnglesFallback[dirUpper];
        }
    }
    
    if (document.getElementById("wind-dir-deg")) {
        document.getElementById("wind-dir-deg").innerText = `${Math.round(windAngleDegrees)}°`;
    }
    if (document.getElementById("wind-dir-cardinal")) {
        document.getElementById("wind-dir-cardinal").innerText = wind.dir_translated || "---";
    }

    // Échelle de Beaufort
    const beaufort = wind.beaufort || {};
    if (document.getElementById("beaufort-label")) {
        document.getElementById("beaufort-label").innerText = beaufort.label || "Calme";
    }
    const beaufortProgress = document.getElementById("beaufort-progress-bar");
    if (beaufortProgress) {
        const classVal = beaufort.class !== undefined ? beaufort.class : 0;
        const bPercent = (classVal / 12) * 100;
        beaufortProgress.style.width = `${bPercent}%`;
        if (classVal >= 8) {
            beaufortProgress.className = "progress-bar progress-orange";
        } else {
            beaufortProgress.className = "progress-bar progress-green";
        }
    }

    // Dessin de la rose des vents orientée avec l'angle précis
    drawWindRose(windAngleDegrees, `${windSpeed}`);

    // Icône météo principale
    const iconSvgContainer = document.getElementById("weather-icon-svg");
    if (iconSvgContainer) {
        iconSvgContainer.innerHTML = getWeatherIconSvg(cur.icon);
    }
    
    if (document.getElementById("weather-description")) {
        document.getElementById("weather-description").innerText = cur.summary_translated || "Dégagé";
    }

    // --- PANNEAU DROIT & INFOS ---
    // Ville
    if (document.getElementById("station-city")) {
        // Récupérer le nom de la ville de l'utilisateur
        const userCity = document.getElementById("current-city-name") ? document.getElementById("current-city-name").innerText : "";
        document.getElementById("station-city").innerText = userCity || "STATION MÉTÉO";
    }

    // Statut MAJ
    const lastUpdateEl = document.getElementById("last-update-time");
    if (lastUpdateEl && data.fetched_at_formatted) {
        lastUpdateEl.innerText = `Dernière MAJ: ${data.fetched_at_formatted}`;
    }

    // Gestion du compte à rebours de la prochaine mise à jour
    if (data.expires_at_timestamp) {
        nextUpdateTimestamp = data.expires_at_timestamp;
        startCountdown();
    }

    // --- PRÉVISIONS 5 JOURS ---
    render5DaysForecast(data.daily);

    // --- PRÉVISIONS HORAIRES ---
    renderHourlyForecast(data.hourly);
}

// Rendu du widget 5 jours
function render5DaysForecast(dailyList) {
    const container = document.getElementById("forecast-days-list");
    if (!container) return;

    if (!dailyList || dailyList.length === 0) {
        container.innerHTML = `<div class="sensor-row p-10 font-12 color-label">Aucune prévision.</div>`;
        return;
    }

    container.innerHTML = "";
    // On n'affiche que les 5 premiers jours
    dailyList.slice(0, 5).forEach(day => {
        const maxT = day.all_day && day.all_day.temperature_max !== undefined ? Math.round(day.all_day.temperature_max) : "--";
        const minT = day.all_day && day.all_day.temperature_min !== undefined ? Math.round(day.all_day.temperature_min) : "--";
        
        // Lever/Coucher de soleil basé sur le jour courant (aujourd'hui = index 0)
        // On le configure si c'est aujourd'hui
        const todayStr = new Date().toISOString().split("T")[0];
        if (day.day === todayStr || container.children.length === 0) {
            const astro = day.astro || {};
            if (document.getElementById("sunrise-time")) {
                document.getElementById("sunrise-time").innerText = astro.sunrise_formatted || "--:--";
            }
            if (document.getElementById("sunset-time")) {
                document.getElementById("sunset-time").innerText = astro.sunset_formatted || "--:--";
            }
        }

        const card = document.createElement("div");
        card.className = "forecast-mini-card";
        card.innerHTML = `
            <span class="forecast-day-name">${day.day_short || day.day}</span>
            <span class="forecast-mini-icon">${getWeatherIconSvg(day.weather || day.icon)}</span>
            <div class="forecast-mini-temps">
                <span class="temp-max">${maxT}°</span>
                <span class="temp-min">${minT}°</span>
            </div>
        `;
        container.appendChild(card);
    });
}

// Rendu du widget horaire bas
function renderHourlyForecast(hourlyList) {
    const carousel = document.getElementById("hourly-forecast-carousel");
    if (!carousel) return;

    if (!hourlyList || hourlyList.length === 0) {
        carousel.innerHTML = `<div class="hourly-item font-12">Aucune donnée horaire.</div>`;
        return;
    }

    carousel.innerHTML = "";
    hourlyList.forEach(hour => {
        const temp = hour.temperature !== undefined ? hour.temperature.toFixed(1) : "--.-";
        const windS = hour.wind && hour.wind.speed_kmh !== undefined ? Math.round(hour.wind.speed_kmh) : 0;
        
        const item = document.createElement("div");
        item.className = "hourly-item";
        item.innerHTML = `
            <span class="hourly-time">${hour.time_formatted || hour.date}</span>
            <span class="hourly-icon">${getWeatherIconSvg(hour.weather || hour.icon)}</span>
            <span class="hourly-temp">${temp}°C</span>
            <span class="hourly-wind">💨 ${windS} km/h</span>
        `;
        carousel.appendChild(item);
    });
}


// ==========================================================================
// 5. INTÉGRATION TEMPS RÉEL (SSE / SERVER-SENT EVENTS & POLLING FALLBACK)
// ==========================================================================

let eventSource = null;
let sseReconnectTimer = null;
let nextUpdateTimestamp = null;
let countdownInterval = null;
let sseAliveTimeout = null;
let ssePollingFallback = false;
let sseErrorCount = 0;
const SSE_ALIVE_TIMEOUT_MS = 30000; // Basculer sur polling si aucun message SSE en 30s
const SSE_MAX_ERRORS = 2; // Nombre d'erreurs consécutives avant de basculer sur polling

function startCountdown() {
    if (countdownInterval) {
        clearInterval(countdownInterval);
    }
    
    const countdownEl = document.getElementById("next-update-countdown");
    if (!countdownEl) return;
    
    function updateTimer() {
        if (!nextUpdateTimestamp) return;
        const nowSeconds = Date.now() / 1000;
        const remaining = Math.max(0, Math.floor(nextUpdateTimestamp - nowSeconds));
        
        const minutes = Math.floor(remaining / 60);
        const seconds = remaining % 60;
        
        countdownEl.innerText = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        if (remaining === 0) {
            countdownEl.innerText = "Imminente...";
        }
    }
    
    updateTimer();
    countdownInterval = setInterval(updateTimer, 1000);
}

function ensureAuthOrRedirect() {
    const token = localStorage.getItem("access_token");
    if (!token) {
        console.warn("Aucun token d'accès trouvé. Redirection vers /login.");
        window.location.replace("/login");
        return false;
    }
    return true;
}

function initRealtimeUpdate() {
    if (!ensureAuthOrRedirect()) return;
    
    if (typeof(EventSource) !== "undefined") {
        connectSSE();
    } else {
        console.warn("SSE non supporté. Fallback vers le polling classique (5 mins).");
        startPollingFallback();
    }
}

function connectSSE() {
    if (eventSource) {
        eventSource.close();
    }

    if (ssePollingFallback) {
        // On est déjà passé en mode polling (O2switch/Passenger incompatible SSE)
        return;
    }

    const token = localStorage.getItem("access_token");
    const streamUrl = token ? `/weather/stream?token=${encodeURIComponent(token)}` : "/weather/stream";
    eventSource = new EventSource(streamUrl);

    // Si aucun message n'arrive dans les 30s, on considère que SSE ne fonctionne pas
    // (cas O2switch / Passenger WSGI) et on bascule sur le polling.
    function resetAliveTimer() {
        if (sseAliveTimeout) clearTimeout(sseAliveTimeout);
        sseAliveTimeout = setTimeout(() => {
            console.warn("Aucun message SSE reçu depuis 30s : bascule sur le polling.");
            switchToPollingFallback();
        }, SSE_ALIVE_TIMEOUT_MS);
    }

    function switchToPollingFallback() {
        if (ssePollingFallback) return;
        console.warn("Bascule définitive sur le polling (SSE incompatible avec cet hébergement).");
        ssePollingFallback = true;
        if (eventSource) {
            eventSource.close();
            eventSource = null;
        }
        if (sseAliveTimeout) {
            clearTimeout(sseAliveTimeout);
            sseAliveTimeout = null;
        }
        if (sseReconnectTimer) {
            clearTimeout(sseReconnectTimer);
            sseReconnectTimer = null;
        }
        startPollingFallback();
    }

    eventSource.addEventListener("weather_update", (e) => {
        try {
            const data = JSON.parse(e.data);
            updateWeatherUI(data);
            // Réinitialiser le compteur d'erreurs à chaque message reçu
            sseErrorCount = 0;
            resetAliveTimer();
        } catch (err) {
            console.error("Erreur de lecture du message SSE:", err);
        }
    });

    eventSource.onopen = () => {
        console.log("Flux SSE connecté avec succès.");
        sseErrorCount = 0;
        if (sseReconnectTimer) {
            clearTimeout(sseReconnectTimer);
            sseReconnectTimer = null;
        }
        resetAliveTimer();
    };

    eventSource.onerror = (err) => {
        sseErrorCount++;
        console.error(`Erreur de connexion SSE #${sseErrorCount}, tentative de reconnexion...`, err);
        eventSource.close();
        
        // O2switch/Apache retourne souvent 421 (Misdirected Request) sur SSE.
        // Après 2 erreurs consécutives sans message, on bascule sur le polling.
        if (sseErrorCount >= SSE_MAX_ERRORS) {
            switchToPollingFallback();
            return;
        }
        
        // Planifier une reconnexion après 10 secondes
        if (!sseReconnectTimer && !ssePollingFallback) {
            sseReconnectTimer = setTimeout(() => {
                sseReconnectTimer = null;
                connectSSE();
            }, 10000);
        }
    };
}

function startPollingFallback() {
    // Charger immédiatement
    fetchWeatherDataDirect();
    
    // Polling toutes les 5 minutes
    setInterval(fetchWeatherDataDirect, 5 * 60 * 1000);
}

// Headers d'autorisation pour les requêtes API (contourne les problèmes de cookies)
// Certains hébergeurs (O2switch/Passenger) suppriment le header Authorization standard,
// on envoie donc aussi des headers alternatifs pour être robuste.
function getAuthHeaders() {
    const headers = {};
    const token = localStorage.getItem("access_token");
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
        headers["X-Authorization"] = `Bearer ${token}`;
        headers["X-Access-Token"] = token;
    }
    return headers;
}

async function fetchWeatherDataDirect() {
    try {
        const authHeaders = getAuthHeaders();

        // Charger la météo actuelle
        const resCurrent = await fetch("/weather/current", { headers: authHeaders });
        if (resCurrent.status === 401 || resCurrent.status === 403) {
            console.warn("Session expirée ou invalide. Redirection vers /login.");
            localStorage.removeItem("access_token");
            localStorage.removeItem("refresh_token");
            window.location.replace("/login");
            return;
        }
        if (!resCurrent.ok) throw new Error("Erreur de chargement météo");
        const curData = await resCurrent.json();
        
        if (curData.error) {
            console.warn("Configuration incomplète détectée via API.");
            return;
        }

        // Charger les prévisions horaires
        const resHourly = await fetch("/weather/forecast/hourly", { headers: authHeaders });
        const hourlyData = resHourly.ok ? await resHourly.json() : [];

        // Charger les prévisions quotidiennes
        const resDaily = await fetch("/weather/forecast/daily", { headers: authHeaders });
        const dailyData = resDaily.ok ? await resDaily.json() : [];

        // Uniformiser au format SSE pour réutiliser updateWeatherUI
        const payload = {
            current: curData.current,
            hourly: hourlyData,
            daily: dailyData,
            fetched_at: curData.fetched_at,
            fetched_at_formatted: curData.fetched_at_formatted,
            expires_at_timestamp: curData.expires_at_timestamp,
            is_cached: curData.is_cached
        };
        
        updateWeatherUI(payload);
    } catch (e) {
        console.error("Erreur polling direct:", e);
        const countdownEl = document.getElementById("next-update-countdown");
        if (countdownEl) {
            countdownEl.innerText = "CONNEXION PERDUE";
            countdownEl.style.color = "#ff3333";
        }
    }
}


// ==========================================================================
// 6. SÉCURITÉ WAKE LOCK (EMPÊCHER LA TABLETTE DE S'ÉTEINDRE)
// ==========================================================================

let wakeLock = null;

async function requestWakeLock() {
    if ('wakeLock' in navigator) {
        try {
            wakeLock = await navigator.wakeLock.request('screen');
            console.log("Wake Lock écran activé : la tablette restera allumée !");
            
            // Écouter la libération automatique en cas de changement d'onglet
            wakeLock.addEventListener('release', () => {
                console.log('Wake Lock libéré.');
                wakeLock = null;
            });
        } catch (err) {
            console.warn(`Impossible d'activer le Wake Lock (${err.name}): ${err.message}`);
        }
    } else {
        console.log("Wake Lock API non supportée sur ce navigateur.");
    }
}

// Réactiver le Wake Lock quand la page redevient visible (ex: retour sur l'onglet)
document.addEventListener('visibilitychange', async () => {
    if (wakeLock !== null && document.visibilityState === 'visible') {
        await requestWakeLock();
    }
});


// ==========================================================================
// 7. ZOOM RESPONSIVE (conserver le visuel exact de la station)
// ==========================================================================

const STATION_REF_WIDTH = 1440;
const STATION_REF_HEIGHT = 900;

function applyStationZoom() {
    const wrapper = document.getElementById("station-zoom-wrapper");
    if (!wrapper) return;

    // Calculer le facteur de zoom pour que la station tienne entièrement dans la fenêtre
    const scaleX = window.innerWidth / STATION_REF_WIDTH;
    const scaleY = window.innerHeight / STATION_REF_HEIGHT;
    const scale = Math.min(scaleX, scaleY);

    // Positionner le wrapper au centre de l'écran en calculant explicitement les offsets.
    // Cela évite les décalages liés à transform-origin/top:50% selon les navigateurs.
    const offsetX = (window.innerWidth - STATION_REF_WIDTH * scale) / 2;
    const offsetY = (window.innerHeight - STATION_REF_HEIGHT * scale) / 2;
    wrapper.style.left = `${Math.max(0, offsetX)}px`;
    wrapper.style.top = `${Math.max(0, offsetY)}px`;

    // Certains navigateurs supportent la propriété CSS non standard 'zoom' qui donne un rendu net
    // (les éléments canvas sont rendus à la résolution du zoom). Sinon on utilise transform:scale.
    if ("zoom" in wrapper.style && typeof wrapper.style.zoom !== "undefined") {
        wrapper.style.zoom = scale;
        wrapper.style.transform = "none";
    } else {
        wrapper.style.zoom = "";
        wrapper.style.transform = `scale(${scale})`;
    }
}

// ==========================================================================
// 8. INITIALISATION GÉNÉRALE (DOM CONTENT LOADED)
// ==========================================================================

document.addEventListener("DOMContentLoaded", () => {
    // 1. Démarrer l'horloge
    initClock();

    // 2. Démarrer la rose des vents à 0°
    drawWindRose(0, "0");

    // 3. Lancer la récupération temps réel (SSE / EventSource)
    initRealtimeUpdate();

    // 4. Activer le Wake Lock d'affichage permanent de l'écran
    requestWakeLock();

    // 5. Appliquer le zoom responsive et le réajuster à chaque redimensionnement
    applyStationZoom();
    window.addEventListener("resize", applyStationZoom);

    // Observer les changements de taille du conteneur (plus fiable que resize seul)
    if (typeof ResizeObserver !== "undefined") {
        const resizeObserver = new ResizeObserver(() => {
            applyStationZoom();
        });
        resizeObserver.observe(document.body);
    }

    // Réappliquer une fois le DOM complètement rendu (polices, images...)
    requestAnimationFrame(() => {
        applyStationZoom();
    });
});
