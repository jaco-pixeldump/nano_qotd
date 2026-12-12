/**
 * ============================================================================
 * Nano QOTD WebApp & Web Serial Bridge
 * ============================================================================
 * - Seeks Quote of the Day (400 Curated Historical Masters: Renaissance to 20th c.)
 * - Multilingual support (Italiano & English)
 * - Seeks Author portrait (Local Cache / Wikipedia REST API)
 * - Renders 240x240 circular layout for GC9A01 LCD (4x Supersampled anti-aliased)
 * - Converts to RGB565 and streams block-by-block (240 bytes) with flow-control
 * - Listens for physical button presses (BTN:PRESS) from Arduino Nano
 * ============================================================================
 */

// Application State
let port = null;
let reader = null;
let writer = null;
let readableStreamClosed = null;
let readLoopPromise = null;
let isConnected = false;
let isStreaming = false;
let isReconnecting = false;
let abortTransfer = false;
let currentBaud = 115200;
let currentLang = 'it';
let ackResolver = null;
let ackRejecter = null;
let ackTimer = null;
let pongResolver = null;
let baudAckResolver = null;
let currentWaitingBlock = -1;
const SUPPORTED_BAUD_RATES = [115200, 250000, 500000];
const STORAGE_KEY_SERIAL_AUTO = 'nano_qotd_serial_auto_sync';
const STORAGE_KEY_LAST_BAUD = 'nano_qotd_serial_last_baud';

function normalizeBaudRate(rate) {
    const n = parseInt(rate, 10);
    if (n === 230400) return 250000; // 230400 has -3.5% error on 16 MHz AVR; 250000 has 0.0% error
    return SUPPORTED_BAUD_RATES.includes(n) ? n : 115200;
}

function setSerialAutoSync(enabled) {
    try {
        localStorage.setItem(STORAGE_KEY_SERIAL_AUTO, enabled ? '1' : '0');
    } catch (e) {}
}

function isSerialAutoSyncAllowed() {
    try {
        return localStorage.getItem(STORAGE_KEY_SERIAL_AUTO) !== '0';
    } catch (e) {
        return true;
    }
}

function rememberConnectedBaud(baud) {
    const normalized = normalizeBaudRate(baud);
    try {
        localStorage.setItem(STORAGE_KEY_LAST_BAUD, String(normalized));
    } catch (e) {}
}

function getLastConnectedBaud() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY_LAST_BAUD);
        if (!raw) return null;
        const n = parseInt(raw, 10);
        return SUPPORTED_BAUD_RATES.includes(n) ? n : null;
    } catch (e) {
        return null;
    }
}

// Config & Timer State
let appConfig = {
    serial: {
        port: '/dev/ttyUSB0',
        baud_rate: 115200,
        auto_detect: true,
        timeout_seconds: 2.0
    },
    timer: {
        enabled: true,
        interval_minutes: 60,
        no_repeat_window: 20
    },
    behavior: {
        fetch_on_startup: true,
        button_trigger_enabled: true,
        auto_refresh_minutes: 60,
        retry_attempts: 3,
        language: 'it'
    },
    display: {
        width: 240,
        height: 240,
        block_size: 240,
        damask_mode: 'always',
        damask_opacity: 0.09
    },
    quote_source: {
        qotd_folder: 'qotd',
        include_historical: true,
        include_cinema: true,
        include_music_art: true,
        include_music_mainstream: true,
        include_literature: true,
        overall_random: true,
        historical_mode: true,
        era: 'renaissance_to_20th_century',
        only_deceased: true,
        language: 'it',
        local_database: 'historical_quotes.json',
        cinema_database: 'cinema_quotes.json',
        music_art_database: 'music_art_quotes.json',
        music_mainstream_database: 'music_mainstream_quotes.json',
        literature_database: 'literature_quotes.json',
        use_fallback_if_offline: true
    }
};

const CATEGORY_ICONS = {
    historical: '📚',
    cinema: '🎬',
    music_art: '🎼',
    music_mainstream: '🎸',
    literature: '✒️'
};

const loadedQuoteDbs = {
    historical: null,
    cinema: null,
    music_art: null,
    music_mainstream: null,
    literature: null
};

let portraitManifest = {
    by_id: {},
    by_author: {},
    by_wiki: {}
};

async function loadPortraitManifest() {
    try {
        const resp = await fetch('misc/imgs/portraits/manifest.json');
        if (resp.ok) {
            const data = await resp.json();
            if (data && typeof data === 'object') {
                portraitManifest = {
                    by_id: data.by_id || {},
                    by_author: data.by_author || {},
                    by_wiki: data.by_wiki || {}
                };
            }
        }
    } catch (e) {
        // Silently fall back to canonical {wikiTitle}.png when opened offline via file://
    }
}

function resolvePortraitFile(entryOrAuthor, fallbackFile = null) {
    const id = (entryOrAuthor && typeof entryOrAuthor === 'object') ? entryOrAuthor.id : null;
    const author = (entryOrAuthor && typeof entryOrAuthor === 'object') ? (entryOrAuthor.author || '') : (entryOrAuthor || '');
    const wiki = (entryOrAuthor && typeof entryOrAuthor === 'object') ? (entryOrAuthor.wikiTitle || '') : '';
    const pfile = fallbackFile || ((entryOrAuthor && typeof entryOrAuthor === 'object') ? entryOrAuthor.portrait_file : null);

    if (id !== null && id !== undefined && portraitManifest.by_id[String(id)]) {
        return portraitManifest.by_id[String(id)];
    }
    if (wiki && portraitManifest.by_wiki[wiki]) {
        return portraitManifest.by_wiki[wiki];
    }
    if (author && portraitManifest.by_author[author]) {
        return portraitManifest.by_author[author];
    }
    // Case-insensitive match on author name (handy for Custom Quote input)
    if (author) {
        const lower = author.trim().toLowerCase();
        for (const [k, v] of Object.entries(portraitManifest.by_author)) {
            if (k.toLowerCase() === lower) return v;
        }
    }
    if (pfile) {
        // Strip legacy "{id}_" prefix if present
        return pfile.replace(/^\d+_/, '');
    }
    if (wiki) return `${wiki}.png`;
    if (author) return `${author.trim().replace(/\s+/g, '_')}.png`;
    return 'Leonardo_da_Vinci.png';
}

async function loadQuoteDatabasesFromQotdFolder() {
    const qs = appConfig.quote_source || {};
    const folder = (qs.qotd_folder || 'qotd').replace(/^\/+|\/+$/g, '');
    const entries = [
        ['historical', qs.local_database || 'historical_quotes.json'],
        ['cinema', qs.cinema_database || 'cinema_quotes.json'],
        ['music_art', qs.music_art_database || 'music_art_quotes.json'],
        ['music_mainstream', qs.music_mainstream_database || 'music_mainstream_quotes.json'],
        ['literature', qs.literature_database || 'literature_quotes.json']
    ];

    let fetchedAny = false;
    await Promise.all(entries.map(async ([cat, file]) => {
        try {
            const resp = await fetch(`../res/${folder}/${file}`);
            if (resp.ok) {
                const data = await resp.json();
                if (Array.isArray(data) && data.length > 0) {
                    loadedQuoteDbs[cat] = data.map(q => q.category ? q : { ...q, category: cat });
                    fetchedAny = true;
                }
            }
        } catch (e) {
            // Silently fall back to embedded JS globals (e.g. file:// offline mode)
        }
    }));

    if (fetchedAny && typeof refreshAuthorDirectory === 'function') {
        refreshAuthorDirectory();
    }
}

function getHistoricalQuotes() {
    if (Array.isArray(loadedQuoteDbs.historical)) return loadedQuoteDbs.historical;
    if (typeof FALLBACK_QUOTES === 'undefined' || !Array.isArray(FALLBACK_QUOTES)) return [];
    return FALLBACK_QUOTES.map(q => q.category ? q : { ...q, category: 'historical' });
}

function getCinemaQuotes() {
    if (Array.isArray(loadedQuoteDbs.cinema)) return loadedQuoteDbs.cinema;
    if (typeof CINEMA_QUOTES === 'undefined' || !Array.isArray(CINEMA_QUOTES)) return [];
    return CINEMA_QUOTES.map(q => q.category ? q : { ...q, category: 'cinema' });
}

function getMusicArtQuotes() {
    if (Array.isArray(loadedQuoteDbs.music_art)) return loadedQuoteDbs.music_art;
    if (typeof MUSIC_ART_QUOTES === 'undefined' || !Array.isArray(MUSIC_ART_QUOTES)) return [];
    return MUSIC_ART_QUOTES.map(q => q.category ? q : { ...q, category: 'music_art' });
}

function getMusicMainstreamQuotes() {
    if (Array.isArray(loadedQuoteDbs.music_mainstream)) return loadedQuoteDbs.music_mainstream;
    if (typeof MUSIC_MAINSTREAM_QUOTES === 'undefined' || !Array.isArray(MUSIC_MAINSTREAM_QUOTES)) return [];
    return MUSIC_MAINSTREAM_QUOTES.map(q => q.category ? q : { ...q, category: 'music_mainstream' });
}

function getLiteratureQuotes() {
    if (Array.isArray(loadedQuoteDbs.literature)) return loadedQuoteDbs.literature;
    if (typeof LITERATURE_QUOTES === 'undefined' || !Array.isArray(LITERATURE_QUOTES)) return [];
    return LITERATURE_QUOTES.map(q => q.category ? q : { ...q, category: 'literature' });
}

function getAllQuotes() {
    return [
        ...getHistoricalQuotes(),
        ...getCinemaQuotes(),
        ...getMusicArtQuotes(),
        ...getMusicMainstreamQuotes(),
        ...getLiteratureQuotes()
    ];
}

function getActiveQuotePool(qsOverride = null) {
    const qs = qsOverride || appConfig.quote_source || {};
    const includeHistorical = (qs.include_historical ?? qs.historical_mode ?? true) !== false;
    const includeCinema = (qs.include_cinema ?? true) !== false;
    const includeMusicArt = (qs.include_music_art ?? true) !== false;
    const includeMusicMainstream = (qs.include_music_mainstream ?? true) !== false;
    const includeLiterature = (qs.include_literature ?? true) !== false;
    const overallRandom = (qs.overall_random ?? true) !== false;

    const hist = getHistoricalQuotes();
    const cin = getCinemaQuotes();
    const mArt = getMusicArtQuotes();
    const mMain = getMusicMainstreamQuotes();
    const lit = getLiteratureQuotes();

    const enabledBuckets = [];
    if (includeHistorical && hist.length > 0) enabledBuckets.push({ key: 'historical', label: 'Historical', items: hist });
    if (includeCinema && cin.length > 0) enabledBuckets.push({ key: 'cinema', label: 'Cinema', items: cin });
    if (includeMusicArt && mArt.length > 0) enabledBuckets.push({ key: 'music_art', label: 'Art/Jazz Music', items: mArt });
    if (includeMusicMainstream && mMain.length > 0) enabledBuckets.push({ key: 'music_mainstream', label: 'Mainstream Music', items: mMain });
    if (includeLiterature && lit.length > 0) enabledBuckets.push({ key: 'literature', label: 'Literature & Poetry', items: lit });

    let fallbackUsed = false;
    if (enabledBuckets.length === 0) {
        fallbackUsed = true;
        if (hist.length > 0) enabledBuckets.push({ key: 'historical', label: 'Historical', items: hist });
        if (cin.length > 0) enabledBuckets.push({ key: 'cinema', label: 'Cinema', items: cin });
        if (mArt.length > 0) enabledBuckets.push({ key: 'music_art', label: 'Art/Jazz Music', items: mArt });
        if (mMain.length > 0) enabledBuckets.push({ key: 'music_mainstream', label: 'Mainstream Music', items: mMain });
        if (lit.length > 0) enabledBuckets.push({ key: 'literature', label: 'Literature & Poetry', items: lit });
    }

    const pool = enabledBuckets.reduce((acc, b) => acc.concat(b.items), []);

    return {
        pool,
        enabledBuckets,
        fallbackUsed,
        includeHistorical,
        includeCinema,
        includeMusicArt,
        includeMusicMainstream,
        includeLiterature,
        overallRandom
    };
}

function updateActivePoolIndicator(qsOverride = null) {
    const { pool, enabledBuckets, fallbackUsed, overallRandom } = getActiveQuotePool(qsOverride);
    const activePoolLabel = document.getElementById('activePoolLabel');
    const cfgPoolSummary = document.getElementById('cfgPoolSummary');

    const names = enabledBuckets.map(b => b.label).join(' + ');
    let shortLabel = `Overall (${pool.length})`;
    let fullSummary = `Active random pool: ${pool.length} quotes`;

    if (fallbackUsed) {
        shortLabel = `All Fallback (${pool.length})`;
        fullSummary = `All unchecked — falling back to all ${pool.length} quotes (Overall Random)`;
    } else if (enabledBuckets.length === 1) {
        shortLabel = `${enabledBuckets[0].label} (${pool.length})`;
        fullSummary = `Active random pool: ${pool.length} quotes (${enabledBuckets[0].label} only)`;
    } else {
        shortLabel = overallRandom ? `Overall (${pool.length})` : `Balanced (${pool.length})`;
        fullSummary = overallRandom
            ? `Active random pool: ${pool.length} quotes (Overall Random: ${names})`
            : `Active random pool: ${pool.length} quotes (Equal Category Weight: ${names})`;
    }

    if (activePoolLabel) activePoolLabel.textContent = shortLabel;
    if (cfgPoolSummary) cfgPoolSummary.textContent = fullSummary;
}

const STORAGE_KEY_HISTORY = 'nano_qotd_recent_history';
function getRecentHistory() {
    try {
        const stored = localStorage.getItem(STORAGE_KEY_HISTORY);
        return stored ? JSON.parse(stored) : [];
    } catch (e) {
        return [];
    }
}

function recordQuoteToHistory(quoteId, windowSize = 20) {
    let history = getRecentHistory();
    history = history.filter(id => id !== quoteId);
    history.push(quoteId);
    while (history.length > windowSize) {
        history.shift();
    }
    try {
        localStorage.setItem(STORAGE_KEY_HISTORY, JSON.stringify(history));
    } catch (e) {}
    return history;
}

let timerSecondsRemaining = 60 * 60;
let timerRunning = false;

async function loadAppConfig() {
    try {
        const resp = await fetch('../res/config.json');
        if (resp.ok) {
            const data = await resp.json();
            if (data.serial) Object.assign(appConfig.serial = appConfig.serial || {}, data.serial);
            if (data.timer) Object.assign(appConfig.timer = appConfig.timer || {}, data.timer);
            if (data.behavior) Object.assign(appConfig.behavior = appConfig.behavior || {}, data.behavior);
            if (data.display) Object.assign(appConfig.display = appConfig.display || {}, data.display);
            if (data.quote_source) Object.assign(appConfig.quote_source = appConfig.quote_source || {}, data.quote_source);
        }
    } catch (e) {
        console.warn("Could not load config.json:", e);
    }

    try {
        const override = localStorage.getItem('nano_qotd_config_override');
        if (override) {
            const parsed = JSON.parse(override);
            if (parsed.serial) Object.assign(appConfig.serial = appConfig.serial || {}, parsed.serial);
            if (parsed.timer) Object.assign(appConfig.timer = appConfig.timer || {}, parsed.timer);
            if (parsed.behavior) Object.assign(appConfig.behavior = appConfig.behavior || {}, parsed.behavior);
            if (parsed.display) {
                const serverOpacity = appConfig.display?.damask_opacity;
                Object.assign(appConfig.display = appConfig.display || {}, parsed.display);
                if (parsed.display.damask_opacity === 0.14 && serverOpacity !== undefined) {
                    appConfig.display.damask_opacity = serverOpacity;
                }
            }
            if (parsed.quote_source) Object.assign(appConfig.quote_source = appConfig.quote_source || {}, parsed.quote_source);
        }
    } catch (e) {}

    if (appConfig.behavior?.language && langSelect) {
        currentLang = appConfig.behavior.language;
        langSelect.value = currentLang;
    }
    if (appConfig.serial?.baud_rate && baudSelect) {
        const normalized = normalizeBaudRate(appConfig.serial.baud_rate);
        appConfig.serial.baud_rate = normalized;
        baudSelect.value = String(normalized);
        currentBaud = normalized;
    }
    const damaskModeEl = document.getElementById('damaskModeSelect');
    if (damaskModeEl) {
        damaskModeEl.value = getDamaskMode();
    }

    await Promise.all([
        loadPortraitManifest(),
        loadQuoteDatabasesFromQotdFolder()
    ]);
    updateActivePoolIndicator();
    initAutoRefreshTimer();
    initConfigurationManager();
}

function updateHistoryBadge() {
    const badge = document.getElementById('cfgHistoryBadge');
    if (badge) {
        const count = getRecentHistory().length;
        const windowSize = appConfig.timer?.no_repeat_window ?? 20;
        badge.textContent = `History buffer: ${count} of ${windowSize} past quote IDs stored`;
    }
}

function initConfigurationManager() {
    const openConfigBtn = document.getElementById('openConfigBtn');
    const configModal = document.getElementById('configModal');
    const closeConfigBtn = document.getElementById('closeConfigBtn');
    const saveConfigBtn = document.getElementById('saveConfigBtn');
    const exportConfigBtn = document.getElementById('exportConfigBtn');
    const resetConfigBtn = document.getElementById('resetConfigBtn');
    const clearHistoryBtn = document.getElementById('clearHistoryBtn');

    const cfgIncludeHistorical = document.getElementById('cfgIncludeHistorical');
    const cfgIncludeCinema = document.getElementById('cfgIncludeCinema');
    const cfgIncludeMusicArt = document.getElementById('cfgIncludeMusicArt');
    const cfgIncludeMusicMainstream = document.getElementById('cfgIncludeMusicMainstream');
    const cfgIncludeLiterature = document.getElementById('cfgIncludeLiterature');
    const cfgOverallRandom = document.getElementById('cfgOverallRandom');
    const cfgTimerEnabled = document.getElementById('cfgTimerEnabled');
    const cfgTimerInterval = document.getElementById('cfgTimerInterval');
    const cfgTimerWindow = document.getElementById('cfgTimerWindow');
    const cfgSerialBaud = document.getElementById('cfgSerialBaud');
    const cfgSerialPort = document.getElementById('cfgSerialPort');
    const cfgLanguage = document.getElementById('cfgLanguage');
    const cfgStartupFetch = document.getElementById('cfgStartupFetch');
    const cfgDamaskMode = document.getElementById('cfgDamaskMode');

    if (!configModal) return;

    function previewFormPool() {
        updateActivePoolIndicator({
            include_historical: cfgIncludeHistorical ? cfgIncludeHistorical.checked : true,
            include_cinema: cfgIncludeCinema ? cfgIncludeCinema.checked : true,
            include_music_art: cfgIncludeMusicArt ? cfgIncludeMusicArt.checked : true,
            include_music_mainstream: cfgIncludeMusicMainstream ? cfgIncludeMusicMainstream.checked : true,
            include_literature: cfgIncludeLiterature ? cfgIncludeLiterature.checked : true,
            overall_random: cfgOverallRandom ? cfgOverallRandom.checked : true
        });
    }

    [cfgIncludeHistorical, cfgIncludeCinema, cfgIncludeMusicArt, cfgIncludeMusicMainstream, cfgIncludeLiterature, cfgOverallRandom].forEach(el => {
        if (el) el.addEventListener('change', previewFormPool);
    });

    // Light-dismiss click outside fallback for browsers without native closedby
    if (!('closedBy' in HTMLDialogElement.prototype)) {
        const outside = (e, dialog) => {
            const r = dialog.getBoundingClientRect();
            return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
        };
        let pressedOutside = false;
        configModal.addEventListener('pointerdown', (e) => { pressedOutside = outside(e, configModal); });
        configModal.addEventListener('pointerup', (e) => { if (pressedOutside && outside(e, configModal)) configModal.close(); });
    }

    function populateForm() {
        if (cfgIncludeHistorical) cfgIncludeHistorical.checked = (appConfig.quote_source?.include_historical ?? appConfig.quote_source?.historical_mode) !== false;
        if (cfgIncludeCinema) cfgIncludeCinema.checked = appConfig.quote_source?.include_cinema !== false;
        if (cfgIncludeMusicArt) cfgIncludeMusicArt.checked = appConfig.quote_source?.include_music_art !== false;
        if (cfgIncludeMusicMainstream) cfgIncludeMusicMainstream.checked = appConfig.quote_source?.include_music_mainstream !== false;
        if (cfgIncludeLiterature) cfgIncludeLiterature.checked = appConfig.quote_source?.include_literature !== false;
        if (cfgOverallRandom) cfgOverallRandom.checked = appConfig.quote_source?.overall_random !== false;
        if (cfgTimerEnabled) cfgTimerEnabled.checked = appConfig.timer?.enabled !== false;
        if (cfgTimerInterval) cfgTimerInterval.value = appConfig.timer?.interval_minutes ?? 60;
        if (cfgTimerWindow) cfgTimerWindow.value = appConfig.timer?.no_repeat_window ?? 20;
        if (cfgSerialBaud) cfgSerialBaud.value = String(appConfig.serial?.baud_rate ?? 115200);
        if (cfgSerialPort) cfgSerialPort.value = appConfig.serial?.port ?? "/dev/ttyUSB0";
        if (cfgLanguage) cfgLanguage.value = appConfig.behavior?.language ?? currentLang ?? "it";
        if (cfgStartupFetch) cfgStartupFetch.checked = appConfig.behavior?.fetch_on_startup !== false;
        if (cfgDamaskMode) cfgDamaskMode.value = getDamaskMode();
        updateHistoryBadge();
        previewFormPool();
    }

    if (openConfigBtn) {
        openConfigBtn.addEventListener('click', () => {
            populateForm();
            configModal.showModal();
        });
    }

    if (closeConfigBtn) {
        closeConfigBtn.addEventListener('click', () => {
            updateActivePoolIndicator();
            configModal.close();
        });
    }

    if (clearHistoryBtn) {
        clearHistoryBtn.addEventListener('click', () => {
            try {
                localStorage.removeItem(STORAGE_KEY_HISTORY);
                updateHistoryBadge();
                log("🗑️ [CONFIG] Quote history buffer cleared.", "info");
            } catch (e) {}
        });
    }

    if (resetConfigBtn) {
        resetConfigBtn.addEventListener('click', () => {
            if (cfgIncludeHistorical) cfgIncludeHistorical.checked = true;
            if (cfgIncludeCinema) cfgIncludeCinema.checked = true;
            if (cfgIncludeMusicArt) cfgIncludeMusicArt.checked = true;
            if (cfgIncludeMusicMainstream) cfgIncludeMusicMainstream.checked = true;
            if (cfgIncludeLiterature) cfgIncludeLiterature.checked = true;
            if (cfgOverallRandom) cfgOverallRandom.checked = true;
            if (cfgTimerEnabled) cfgTimerEnabled.checked = true;
            if (cfgTimerInterval) cfgTimerInterval.value = 60;
            if (cfgTimerWindow) cfgTimerWindow.value = 20;
            if (cfgSerialBaud) cfgSerialBaud.value = "115200";
            if (cfgSerialPort) cfgSerialPort.value = "/dev/ttyUSB0";
            if (cfgLanguage) cfgLanguage.value = "it";
            if (cfgStartupFetch) cfgStartupFetch.checked = true;
            if (cfgDamaskMode) cfgDamaskMode.value = "always";
            previewFormPool();
        });
    }

    if (exportConfigBtn) {
        exportConfigBtn.addEventListener('click', () => {
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(appConfig, null, 2));
            const dlAnchor = document.createElement('a');
            dlAnchor.setAttribute("href", dataStr);
            dlAnchor.setAttribute("download", "config.json");
            dlAnchor.click();
            log("📥 [CONFIG] Exported current config.json.", "info");
        });
    }

    if (saveConfigBtn) {
        saveConfigBtn.addEventListener('click', async () => {
            const newIncludeHistorical = cfgIncludeHistorical ? cfgIncludeHistorical.checked : true;
            const newIncludeCinema = cfgIncludeCinema ? cfgIncludeCinema.checked : true;
            const newIncludeMusicArt = cfgIncludeMusicArt ? cfgIncludeMusicArt.checked : true;
            const newIncludeMusicMainstream = cfgIncludeMusicMainstream ? cfgIncludeMusicMainstream.checked : true;
            const newIncludeLiterature = cfgIncludeLiterature ? cfgIncludeLiterature.checked : true;
            const newOverallRandom = cfgOverallRandom ? cfgOverallRandom.checked : true;
            const newInterval = parseInt(cfgTimerInterval?.value, 10) || 60;
            const newWindow = parseInt(cfgTimerWindow?.value, 10) || 20;
            const newBaud = parseInt(cfgSerialBaud?.value, 10) || 115200;
            const newPort = cfgSerialPort?.value.trim() || "/dev/ttyUSB0";
            const newLang = cfgLanguage?.value || "it";
            const newStartup = cfgStartupFetch ? cfgStartupFetch.checked : true;
            const newDamaskMode = normalizeDamaskMode(cfgDamaskMode?.value);

            appConfig.quote_source = {
                ...appConfig.quote_source,
                include_historical: newIncludeHistorical,
                include_cinema: newIncludeCinema,
                include_music_art: newIncludeMusicArt,
                include_music_mainstream: newIncludeMusicMainstream,
                include_literature: newIncludeLiterature,
                overall_random: newOverallRandom,
                historical_mode: newIncludeHistorical,
                language: newLang
            };
            appConfig.timer = {
                enabled: cfgTimerEnabled ? cfgTimerEnabled.checked : true,
                interval_minutes: newInterval,
                no_repeat_window: newWindow
            };
            appConfig.serial = {
                ...appConfig.serial,
                port: newPort,
                baud_rate: newBaud
            };
            appConfig.behavior = {
                ...appConfig.behavior,
                language: newLang,
                fetch_on_startup: newStartup,
                auto_refresh_minutes: newInterval
            };
            appConfig.display = {
                width: 240,
                height: 240,
                block_size: 240,
                ...appConfig.display,
                damask_mode: newDamaskMode,
                damask_opacity: appConfig.display?.damask_opacity ?? 0.09
            };
            delete appConfig.display.damask_overlay;
            const mainDamaskSelect = document.getElementById('damaskModeSelect');
            if (mainDamaskSelect) mainDamaskSelect.value = newDamaskMode;
            await applyDamaskModeToCurrentPreview(newDamaskMode);

            // Save in localStorage override
            try {
                localStorage.setItem('nano_qotd_config_override', JSON.stringify(appConfig));
            } catch (e) {}

            // Save to server if available
            try {
                const resp = await fetch('/api/config', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(appConfig, null, 2)
                });
                if (resp.ok) {
                    log("💾 [CONFIG] Saved to config.json on disk & applied.", "info");
                } else {
                    log("💾 [CONFIG] Saved to browser local storage & applied.", "info");
                }
            } catch (e) {
                log("💾 [CONFIG] Saved to browser local storage & applied.", "info");
            }

            // Apply immediately to UI controls
            if (baudSelect) baudSelect.value = String(newBaud);
            if (langSelect && langSelect.value !== newLang) {
                langSelect.value = newLang;
                currentLang = newLang;
                langSelect.dispatchEvent(new Event('change'));
            }

            updateActivePoolIndicator();
            initAutoRefreshTimer();
            configModal.close();
        });
    }
}

function initAutoRefreshTimer() {
    const intervalMin = appConfig.timer?.interval_minutes ?? 60;
    const windowSize = appConfig.timer?.no_repeat_window ?? 20;
    const enabled = appConfig.timer?.enabled !== false;
    timerSecondsRemaining = intervalMin * 60;

    const timerBadge = document.getElementById('timerBadge');
    const timerText = document.getElementById('timerText');
    const timerIntervalLabel = document.getElementById('timerIntervalLabel');
    const timerWindowLabel = document.getElementById('timerWindowLabel');
    const timerCountdown = document.getElementById('timerCountdown');

    if (timerIntervalLabel) timerIntervalLabel.textContent = `Every ${intervalMin}m`;
    if (timerWindowLabel) timerWindowLabel.textContent = `${windowSize} quotes`;

    if (!enabled || intervalMin <= 0) {
        if (timerBadge) timerBadge.style.display = 'none';
        if (timerCountdown) timerCountdown.textContent = 'Disabled';
        return;
    }

    if (timerBadge) timerBadge.style.display = 'inline-flex';
    if (timerRunning) return;
    timerRunning = true;

    setInterval(async () => {
        if (timerSecondsRemaining > 0) {
            timerSecondsRemaining--;
        }

        const mins = Math.floor(timerSecondsRemaining / 60);
        const secs = timerSecondsRemaining % 60;
        const timeStr = `${mins}m ${secs < 10 ? '0' : ''}${secs}s`;

        if (timerText) timerText.textContent = `⏱️ ${mins}m (${timeStr})`;
        if (timerCountdown) timerCountdown.textContent = timeStr;

        if (timerSecondsRemaining <= 0) {
            timerSecondsRemaining = (appConfig.timer?.interval_minutes ?? 60) * 60;
            log(`⏱️ [TIMER] ${intervalMin}-minute interval reached. Auto-refreshing Quote of the Day...`, "info");
            await fetchAndSendQOTD();
        }
    }, 1000);
}

function resetTimerCountdown() {
    const intervalMin = appConfig.timer?.interval_minutes ?? 60;
    timerSecondsRemaining = intervalMin * 60;
}

// Canvas & Context (User Preview with Logo)
const canvas = document.getElementById('displayCanvas');
const ctx = canvas.getContext('2d');

// Dedicated Offscreen Canvas for Nano Serial Stream (Clean without Logo)
// Arduino Nano firmware overlays the logo automatically from its internal Flash memory
const streamCanvas = document.createElement('canvas');
streamCanvas.width = 240;
streamCanvas.height = 240;
const streamCtx = streamCanvas.getContext('2d');

// DOM Elements
const connectBtn = document.getElementById('connectBtn');
const reconnectSerialBtn = document.getElementById('reconnectSerialBtn');
const forgetSerialBtn = document.getElementById('forgetSerialBtn');
const pairedPortHint = document.getElementById('pairedPortHint');
const disconnectBtn = document.getElementById('disconnectBtn');
const pickRandomBtn = document.getElementById('pickRandomBtn');
const sendQotdBtn = document.getElementById('sendQotdBtn');
const customSendBtn = document.getElementById('customSendBtn');
const resetDisplayBtn = document.getElementById('resetDisplayBtn');
const rebootDeviceBtn = document.getElementById('rebootDeviceBtn');
const baudSelect = document.getElementById('baudSelect');
const langSelect = document.getElementById('langSelect');
const connectionBadge = document.getElementById('connectionBadge');
const statusText = document.getElementById('statusText');
const progressBarFill = document.getElementById('progressBarFill');
const progressPercent = document.getElementById('progressPercent');
const progressDetails = document.getElementById('progressDetails');
const logTerminal = document.getElementById('logTerminal');

const customQuoteInput = document.getElementById('customQuote');
const customAuthorInput = document.getElementById('customAuthor');

// Current QOTD state
let currentQOTD = {
    id: 1,
    quote: "Simplicity is the ultimate sophistication.",
    quote_it: "La semplicità è l'estrema sofisticazione.",
    author: "Leonardo da Vinci",
    years: "1452–1519",
    era: "Renaissance",
    era_it: "Rinascimento",
    portrait_file: "Leonardo_da_Vinci.png",
    image: null
};

// Bottom Logo Image
let logoImage = null;
function loadLogoImage() {
    return new Promise((resolve) => {
        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => {
            logoImage = img;
            resolve(img);
        };
        img.onerror = () => {
            console.warn("Could not load logo from misc/imgs/mfai_logo.png");
            resolve(null);
        };
        img.src = "misc/imgs/mfai_logo.png";
    });
}

// Background Gradients & Damask Tile Overlays Management
const BACKGROUND_FILES = [
    "bg_01_emerald_bl.png", "bg_02_forest_br.png", "bg_03_cyan_tl.png", "bg_04_teal_tr.png",
    "bg_05_sapphire_bl.png", "bg_06_cobalt_bc.png", "bg_07_indigo_br.png", "bg_08_purple_tl.png",
    "bg_09_amethyst_tr.png", "bg_10_magenta_bl.png", "bg_11_crimson_br.png", "bg_12_ruby_tc.png",
    "bg_13_amber_bl.png", "bg_14_orange_br.png", "bg_15_gold_tl.png", "bg_16_bronze_bc.png",
    "bg_17_midnight_lc.png", "bg_18_rose_rc.png", "bg_19_jade_tl.png", "bg_20_scarlet_tr.png"
];
const DAMASK_FILES = [
    "damask_01_venetian_pomegranate.png",
    "damask_02_venetian_brocatelle.png",
    "damask_03_louis_xiv_royal.png",
    "damask_04_versailles_acanthus.png",
    "damask_05_florentine_medici.png",
    "damask_06_tuscan_palmette.png",
    "damask_07_victorian_rose.png",
    "damask_08_rococo_versailles.png",
    "damask_09_genoese_velvet.png",
    "damask_10_ottoman_bursa.png",
    "damask_11_byzantine_samite.png",
    "damask_12_arts_and_crafts.png"
];
let currentBgImage = null;
let currentDamaskImage = null;
let currentDamaskActive = true;

function normalizeDamaskMode(value) {
    if (value === 'always' || value === 'never' || value === 'randomly') return value;
    if (value === false) return 'never';
    if (value === true) return 'always';
    return 'always';
}

function getDamaskMode() {
    const d = appConfig?.display;
    if (d && typeof d.damask_mode === 'string') {
        return normalizeDamaskMode(d.damask_mode);
    }
    if (d && typeof d.damask_overlay === 'boolean') {
        return d.damask_overlay ? 'always' : 'never';
    }
    return 'always';
}

async function applyDamaskModeToCurrentPreview(mode) {
    const normalized = normalizeDamaskMode(mode);
    if (normalized === 'always') {
        currentDamaskActive = true;
        if (!currentDamaskImage) await loadRandomDamask();
    } else if (normalized === 'never') {
        currentDamaskActive = false;
    } else {
        // randomly (50/50)
        currentDamaskActive = Math.random() < 0.5;
        if (currentDamaskActive && !currentDamaskImage) {
            await loadRandomDamask();
        }
    }
    const curText = currentLang === 'it' ? (currentQOTD.quote_it || currentQOTD.quote) : currentQOTD.quote;
    renderScreen(curText, currentQOTD.author, currentQOTD.image, currentLang);
}

function loadRandomDamask() {
    return new Promise((resolve) => {
        const available = DAMASK_FILES.filter(f => !currentDamaskImage || !currentDamaskImage.src || !currentDamaskImage.src.endsWith(f));
        const pool = available.length > 0 ? available : DAMASK_FILES;
        const randFile = pool[Math.floor(Math.random() * pool.length)];

        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => {
            currentDamaskImage = img;
            resolve(img);
        };
        img.onerror = () => {
            console.warn("Failed to load damask tile:", randFile);
            resolve(null);
        };
        img.src = `misc/imgs/damask/${randFile}`;
    });
}

function loadRandomBackground() {
    const bgPromise = new Promise((resolve) => {
        // Exclude current background file if possible so each click changes visibly
        const available = BACKGROUND_FILES.filter(f => !currentBgImage || !currentBgImage.src || !currentBgImage.src.endsWith(f));
        const pool = available.length > 0 ? available : BACKGROUND_FILES;
        const randFile = pool[Math.floor(Math.random() * pool.length)];

        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => {
            currentBgImage = img;
            resolve(img);
        };
        img.onerror = () => {
            console.warn("Failed to load background:", randFile);
            resolve(null);
        };
        img.src = `misc/imgs/backgrounds/${randFile}`;
    });

    const mode = getDamaskMode();
    if (mode === 'always') {
        currentDamaskActive = true;
        return Promise.all([bgPromise, loadRandomDamask()]).then(([bg]) => bg);
    }
    if (mode === 'randomly') {
        currentDamaskActive = Math.random() < 0.5;
        if (currentDamaskActive) {
            return Promise.all([bgPromise, loadRandomDamask()]).then(([bg]) => bg);
        }
        return bgPromise;
    }
    currentDamaskActive = false;
    return bgPromise;
}

async function cycleRandomBackground() {
    await loadRandomBackground();
    const bgName = currentBgImage?.src?.split('/')?.pop()?.replace('.png', '') || 'gradient';
    const damaskName = currentDamaskActive ? currentDamaskImage?.src?.split('/')?.pop()?.replace('.png', '') : null;
    log(`🎨 Changed dial background to ${bgName}${damaskName ? ` + ${damaskName}` : ' (plain gradient)'}`, "info");
    const textToRender = currentLang === 'it' ? (currentQOTD.quote_it || currentQOTD.quote) : currentQOTD.quote;
    renderScreen(textToRender, currentQOTD.author, currentQOTD.image, currentLang);
}

// ----------------------------------------------------------------------------
// Logging Helper
// ----------------------------------------------------------------------------
function log(msg, type = 'info') {
    const time = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    entry.textContent = `[${time}] ${msg}`;
    logTerminal.appendChild(entry);
    logTerminal.scrollTop = logTerminal.scrollHeight;
}

// ----------------------------------------------------------------------------
// Author Directory, Real-Time Search & Quote Selector
// ----------------------------------------------------------------------------
let authorDirectory = [];
let selectedAuthorQuote = null;
let updateAuthorSelectorLanguage = null;
let refreshAuthorDirectory = null;
let selectQuoteInAuthorSelector = null;

function initAuthorSelector() {
    const searchInput = document.getElementById('authorSearchInput');
    const categoryFilter = document.getElementById('authorCategoryFilter');
    const authorSelect = document.getElementById('authorSelect');
    const quoteSelect = document.getElementById('authorQuoteSelect');
    const authorSearchCount = document.getElementById('authorSearchCount');
    const previewAvatar = document.getElementById('authorPreviewAvatar');
    const previewMeta = document.getElementById('authorPreviewMeta');
    const previewQuote = document.getElementById('authorPreviewQuote');
    const sendSelectedBtn = document.getElementById('sendSelectedQuoteBtn');
    const previewSelectedBtn = document.getElementById('previewSelectedQuoteBtn');
    const copyToCustomBtn = document.getElementById('copyToCustomBtn');

    if (!authorSelect) return;

    function rebuildDirectory() {
        const allQuotes = getAllQuotes();
        const map = new Map();
        for (const q of allQuotes) {
            if (!map.has(q.author)) {
                map.set(q.author, {
                    author: q.author,
                    wikiTitle: q.wikiTitle,
                    years: q.years,
                    era: q.era,
                    era_it: q.era_it,
                    category: q.category || 'historical',
                    role: q.role || '',
                    portrait_file: q.portrait_file,
                    quotes: []
                });
            }
            map.get(q.author).quotes.push(q);
        }
        authorDirectory = Array.from(map.values()).sort((a, b) => a.author.localeCompare(b.author));
    }

    rebuildDirectory();
    if (authorDirectory.length === 0) return;

    refreshAuthorDirectory = function() {
        const prevAuthor = authorSelect.value;
        rebuildDirectory();
        filterAndRenderAuthors(searchInput ? searchInput.value : '');
        if (prevAuthor && authorDirectory.some(a => a.author === prevAuthor)) {
            authorSelect.value = prevAuthor;
            populateQuotesForAuthor(prevAuthor);
        }
    };

    function quoteMatchesCategory(q, catVal) {
        if (!catVal || catVal === 'all') return true;
        const qCat = q.category || 'historical';
        if (catVal.includes(':')) {
            const [targetCat, targetRole] = catVal.split(':');
            return qCat === targetCat && (q.role || '') === targetRole;
        }
        return qCat === catVal;
    }

    function filterAndRenderAuthors(filterText = '') {
        const query = filterText.toLowerCase().trim();
        const catVal = categoryFilter ? categoryFilter.value : 'all';

        const filtered = authorDirectory.filter(a => {
            const matchingQuotes = catVal === 'all' ? a.quotes : a.quotes.filter(q => quoteMatchesCategory(q, catVal));
            if (matchingQuotes.length === 0) return false;
            if (!query) return true;
            return (
                a.author.toLowerCase().includes(query) ||
                (a.wikiTitle && a.wikiTitle.toLowerCase().includes(query)) ||
                matchingQuotes.some(q =>
                    (q.era && q.era.toLowerCase().includes(query)) ||
                    (q.era_it && q.era_it.toLowerCase().includes(query)) ||
                    (q.role && q.role.toLowerCase().includes(query))
                )
            );
        });

        authorSelect.innerHTML = '';
        if (filtered.length === 0) {
            const opt = document.createElement('option');
            opt.value = '';
            opt.textContent = 'No authors match search';
            authorSelect.appendChild(opt);
            quoteSelect.innerHTML = '';
            if (authorSearchCount) authorSearchCount.textContent = '0 authors';
            if (previewMeta) previewMeta.textContent = 'No matching author';
            if (previewQuote) previewQuote.textContent = 'Please adjust your search terms or collection filter.';
            return;
        }

        if (authorSearchCount) {
            authorSearchCount.textContent = `${filtered.length} author${filtered.length === 1 ? '' : 's'}`;
        }

        for (const a of filtered) {
            const matchingQuotes = catVal === 'all' ? a.quotes : a.quotes.filter(q => quoteMatchesCategory(q, catVal));
            const opt = document.createElement('option');
            opt.value = a.author;
            const displayCat = catVal === 'all' ? a.category : (catVal.split(':')[0] || a.category);
            const icon = CATEGORY_ICONS[displayCat] || '📚';
            opt.textContent = `${icon} ${a.author} (${matchingQuotes.length})`;
            authorSelect.appendChild(opt);
        }

        populateQuotesForAuthor(authorSelect.value);
    }

    function populateQuotesForAuthor(authorName) {
        const authorObj = authorDirectory.find(a => a.author === authorName);
        quoteSelect.innerHTML = '';
        if (!authorObj || authorObj.quotes.length === 0) return;

        const catVal = categoryFilter ? categoryFilter.value : 'all';
        const visibleQuotes = catVal === 'all'
            ? authorObj.quotes
            : authorObj.quotes.filter(q => quoteMatchesCategory(q, catVal));
        const list = visibleQuotes.length > 0 ? visibleQuotes : authorObj.quotes;

        list.forEach((q) => {
            const opt = document.createElement('option');
            opt.value = String(q.id);
            const text = currentLang === 'it' ? (q.quote_it || q.quote) : q.quote;
            const shortText = text.length > 55 ? text.substring(0, 52) + '...' : text;
            opt.textContent = `[#${q.id}] ${shortText}`;
            quoteSelect.appendChild(opt);
        });

        updateSelectedQuotePreview(list[0]);
    }

    function updateSelectedQuotePreview(q) {
        if (!q) return;
        selectedAuthorQuote = q;
        const quoteText = currentLang === 'it' ? (q.quote_it || q.quote) : q.quote;
        const eraText = currentLang === 'it' ? (q.era_it || q.era) : q.era;
        const yearInfo = q.years ? ` (${q.years})` : '';

        if (previewMeta) previewMeta.textContent = `${q.author} • ${eraText}${yearInfo}`;
        if (previewQuote) previewQuote.textContent = `"${quoteText}"`;
        if (previewAvatar) {
            const resolvedFile = resolvePortraitFile(q);
            previewAvatar.src = `misc/imgs/portraits/${resolvedFile}`;
            previewAvatar.onerror = () => {
                previewAvatar.src = 'misc/imgs/portraits/Erasmus.png';
            };
        }
    }

    updateAuthorSelectorLanguage = function() {
        if (authorSelect.value) {
            const currentSelectedQid = quoteSelect.value;
            populateQuotesForAuthor(authorSelect.value);
            if (currentSelectedQid) {
                quoteSelect.value = currentSelectedQid;
                const authorObj = authorDirectory.find(a => a.author === authorSelect.value);
                if (authorObj) {
                    const q = authorObj.quotes.find(item => String(item.id) === currentSelectedQid);
                    if (q) updateSelectedQuotePreview(q);
                }
            }
        }
    };

    const clearSearchBtn = document.getElementById('authorSearchClearBtn');

    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const val = e.target.value;
            if (clearSearchBtn) {
                clearSearchBtn.style.display = val.length > 0 ? 'inline-flex' : 'none';
            }
            filterAndRenderAuthors(val);
        });
    }

    if (categoryFilter) {
        categoryFilter.addEventListener('change', () => {
            filterAndRenderAuthors(searchInput ? searchInput.value : '');
        });
    }

    if (clearSearchBtn && searchInput) {
        clearSearchBtn.addEventListener('click', () => {
            searchInput.value = '';
            clearSearchBtn.style.display = 'none';
            searchInput.focus();
            filterAndRenderAuthors('');
        });
    }

    authorSelect.addEventListener('change', () => {
        populateQuotesForAuthor(authorSelect.value);
    });

    quoteSelect.addEventListener('change', () => {
        const qid = parseInt(quoteSelect.value, 10);
        const authorObj = authorDirectory.find(a => a.author === authorSelect.value);
        if (authorObj) {
            const q = authorObj.quotes.find(item => item.id === qid);
            if (q) updateSelectedQuotePreview(q);
        }
    });

    if (previewSelectedBtn) {
        previewSelectedBtn.addEventListener('click', async () => {
            if (!selectedAuthorQuote) return;
            const q = selectedAuthorQuote;
            log(`Previewing quote #${q.id}: ${q.author}`, "info");
            const img = await loadAuthorImage(q.author, q.portrait_file);
            currentQOTD = { ...currentQOTD, ...q, image: img };
            const textToRender = currentLang === 'it' ? (q.quote_it || q.quote) : q.quote;
            renderScreen(textToRender, q.author, img, currentLang);
        });
    }

    if (sendSelectedBtn) {
        sendSelectedBtn.addEventListener('click', async () => {
            if (!selectedAuthorQuote) return;
            const q = selectedAuthorQuote;
            log(`Selecting & streaming quote #${q.id}: ${q.author}...`, "info");
            resetTimerCountdown();
            recordQuoteToHistory(q.id, appConfig.timer?.no_repeat_window ?? 20);

            const img = await loadAuthorImage(q.author, q.portrait_file);
            currentQOTD = { ...currentQOTD, ...q, image: img };
            const textToRender = currentLang === 'it' ? (q.quote_it || q.quote) : q.quote;
            renderScreen(textToRender, q.author, img, currentLang);

            if (isConnected) {
                await transferCanvasToNano();
            } else {
                log("Display preview updated. Connect serial port to transfer to Nano.", "info");
            }
        });
    }

    const authorRandomBgBtn = document.getElementById('authorRandomBgBtn');
    if (authorRandomBgBtn) {
        authorRandomBgBtn.addEventListener('click', async () => {
            await loadRandomBackground();
            const bgName = currentBgImage?.src?.split('/')?.pop()?.replace('.png', '') || 'gradient';
            log(`🎨 Changed dial background to ${bgName} for selected author quote`, "info");
            if (selectedAuthorQuote) {
                const q = selectedAuthorQuote;
                const img = await loadAuthorImage(q.author, q.portrait_file);
                currentQOTD = { ...currentQOTD, ...q, image: img };
                const textToRender = currentLang === 'it' ? (q.quote_it || q.quote) : q.quote;
                renderScreen(textToRender, q.author, img, currentLang);
            } else {
                const textToRender = currentLang === 'it' ? (currentQOTD.quote_it || currentQOTD.quote) : currentQOTD.quote;
                renderScreen(textToRender, currentQOTD.author, currentQOTD.image, currentLang);
            }
        });
    }

    if (copyToCustomBtn) {
        copyToCustomBtn.addEventListener('click', () => {
            if (!selectedAuthorQuote) return;
            const q = selectedAuthorQuote;
            if (customAuthorInput) customAuthorInput.value = q.author;
            if (customQuoteInput) customQuoteInput.value = currentLang === 'it' ? (q.quote_it || q.quote) : q.quote;
            log(`📋 Copied quote #${q.id} to Custom Quote inputs below.`, "info");
            customAuthorInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
        });
    }

    selectQuoteInAuthorSelector = function(q) {
        if (!q || !authorSelect || !quoteSelect) return;
        const match = authorDirectory.find(a => a.author === q.author);
        if (!match) return;
        authorSelect.value = match.author;
        populateQuotesForAuthor(match.author);
        if (q.id !== undefined && q.id !== null) {
            quoteSelect.value = String(q.id);
            const found = match.quotes.find(item => item.id === q.id);
            if (found) updateSelectedQuotePreview(found);
        }
    };

    // Populate initial author list
    filterAndRenderAuthors('');
}

// ----------------------------------------------------------------------------
// Initial Setup & Rendering
// ----------------------------------------------------------------------------
window.addEventListener('DOMContentLoaded', async () => {
    // Check Web Serial support
    if (!('serial' in navigator)) {
        log("Web Serial API is not supported in this browser. Please use Chrome, Edge, or Opera.", "error");
        connectBtn.disabled = true;
        if (reconnectSerialBtn) reconnectSerialBtn.disabled = true;
        if (forgetSerialBtn) forgetSerialBtn.disabled = true;
        statusText.textContent = "Web Serial Unsupported";
    } else {
        refreshPairedPortHint();
        navigator.serial.addEventListener('disconnect', async (event) => {
            if (port && event.target === port) {
                log("⚠️ Serial device disconnected physically.", "error");
                await closeSerial(true);
            }
            refreshPairedPortHint();
        });
    }

    if (langSelect) {
        currentLang = langSelect.value || 'it';
        langSelect.addEventListener('change', () => {
            currentLang = langSelect.value;
            log(`Language switched to: ${currentLang.toUpperCase()} (${currentLang === 'it' ? 'Italiano' : 'English'})`, "info");
            const textToRender = currentLang === 'it' ? (currentQOTD.quote_it || currentQOTD.quote) : currentQOTD.quote;
            renderScreen(textToRender, currentQOTD.author, currentQOTD.image, currentLang);
            if (updateAuthorSelectorLanguage) updateAuthorSelectorLanguage();
        });
    }

    // Initialize author directory and UI listeners immediately
    initAuthorSelector();

    // Wait for config, portrait manifest, qotd JSON lists, logo, random background, and Playfair Display fonts before initial render
    const loadPlayfairFonts = async () => {
        if (!document.fonts) return;
        await Promise.all([
            document.fonts.load('700 48px "Playfair Display"'),
            document.fonts.load('italic 400 48px "Playfair Display"'),
            document.fonts.load('700 50px "Playfair Display"'),
            document.fonts.load('400 48px "Playfair Display"')
        ]).catch(() => {});
        await document.fonts.ready.catch(() => {});
    };

    await Promise.all([
        loadAppConfig(),
        loadLogoImage(),
        loadPlayfairFonts()
    ]);
    await loadRandomBackground();

    // Pick a random item from the configured active quote pool for the initial preview
    const initialQotd = await fetchQuote();
    const portraitImg = await loadAuthorImage(initialQotd.author, initialQotd.portrait_file);
    currentQOTD = { ...initialQotd, image: portraitImg };

    const initialText = currentLang === 'it' ? (currentQOTD.quote_it || currentQOTD.quote) : currentQOTD.quote;
    renderScreen(initialText, currentQOTD.author, portraitImg, currentLang);

    // Sync the Author Selector preview card with the initial random pick
    if (selectQuoteInAuthorSelector) {
        selectQuoteInAuthorSelector(currentQOTD);
    }

    // Automatically reconnect & sync baud rate with any already-paired connected Nano on reload
    autoSyncPairedDeviceOnLoad();
});

// ----------------------------------------------------------------------------
// Web Serial Connection, Stall Recovery & Clean Stream Teardown
// ----------------------------------------------------------------------------
function delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function withTimeout(promise, ms, label = "Operation") {
    let timer;
    return Promise.race([
        promise.finally(() => clearTimeout(timer)),
        new Promise((_, reject) => {
            timer = setTimeout(() => reject(new Error(`${label} timed out after ${ms}ms`)), ms);
        })
    ]);
}

function clearPendingHandshakes(reason = "Serial reset") {
    if (ackTimer) {
        clearTimeout(ackTimer);
        ackTimer = null;
    }
    if (ackRejecter) {
        const rej = ackRejecter;
        ackResolver = null;
        ackRejecter = null;
        currentWaitingBlock = -1;
        rej(new Error(reason));
    } else {
        ackResolver = null;
        ackRejecter = null;
        currentWaitingBlock = -1;
    }
    if (pongResolver) {
        const res = pongResolver;
        pongResolver = null;
        res(false);
    }
    if (baudAckResolver) {
        const res = baudAckResolver;
        baudAckResolver = null;
        res(false);
    }
}

async function refreshPairedPortHint() {
    if (!pairedPortHint || !('serial' in navigator)) return;
    try {
        const ports = await navigator.serial.getPorts();
        if (ports.length === 0) {
            pairedPortHint.innerHTML = 'No paired serial port yet • Click <strong>Connect Nano</strong> to pair.';
        } else {
            const openCount = ports.filter(p => p.readable || p.writable).length;
            const info = ports[0].getInfo ? ports[0].getInfo() : {};
            const vidPid = info.usbVendorId
                ? ` (USB ${info.usbVendorId.toString(16).padStart(4, '0')}:${(info.usbProductId || 0).toString(16).padStart(4, '0')})`
                : '';
            if (isConnected) {
                pairedPortHint.innerHTML = `Paired port active${vidPid} • Click <strong>Reset &amp; Reconnect</strong> if transfer stalls.`;
            } else if (openCount > 0) {
                pairedPortHint.innerHTML = `⚠️ Paired port${vidPid} is still open/occupied in browser • Click <strong>Reset &amp; Reconnect</strong> to reclaim without rebooting.`;
            } else {
                pairedPortHint.innerHTML = `Paired port remembered${vidPid} • Click <strong>Reset &amp; Reconnect</strong> for instant reconnect without picker.`;
            }
        }
    } catch (e) {
        // Ignore if getPorts unsupported
    }
}

async function stopReaderStream() {
    if (reader) {
        try {
            await withTimeout(reader.cancel(), 800, "reader.cancel");
        } catch (e) {}
        try {
            reader.releaseLock();
        } catch (e) {}
        reader = null;
    }
    if (readableStreamClosed) {
        try {
            await withTimeout(readableStreamClosed.catch(() => {}), 800, "readableStreamClosed");
        } catch (e) {}
        readableStreamClosed = null;
    }
    if (readLoopPromise) {
        try {
            await withTimeout(readLoopPromise.catch(() => {}), 800, "readLoopPromise");
        } catch (e) {}
        readLoopPromise = null;
    }
}

async function stopWriterStream(abort = false) {
    if (writer) {
        if (abort) {
            try {
                await withTimeout(writer.abort(), 600, "writer.abort");
            } catch (e) {}
        }
        try {
            writer.releaseLock();
        } catch (e) {}
        writer = null;
    }
}

async function safelyClosePortHandle(p) {
    if (!p) return;
    try {
        // Only attempt to close if open or streams exist
        if (p.readable || p.writable) {
            await withTimeout(p.close(), 1200, "port.close");
        }
    } catch (e) {
        console.warn("safelyClosePortHandle:", e);
    }
}

async function releaseStalePairedPorts(exceptPort = null) {
    if (!('serial' in navigator)) return;
    try {
        const ports = await navigator.serial.getPorts();
        for (const p of ports) {
            if (exceptPort && p === exceptPort) continue;
            if (p.readable || p.writable) {
                log("🧹 Releasing stale occupied browser serial handle...", "info");
                await safelyClosePortHandle(p);
            }
        }
    } catch (e) {
        console.warn("releaseStalePairedPorts:", e);
    }
}

async function pingNano(timeoutMs = 1200) {
    if (!writer) return false;
    return new Promise(async (resolve) => {
        let settled = false;
        const finish = (ok) => {
            if (settled) return;
            settled = true;
            pongResolver = null;
            clearTimeout(timer);
            resolve(ok);
        };
        const timer = setTimeout(() => finish(false), timeoutMs);
        pongResolver = finish;
        try {
            const encoder = new TextEncoder();
            // Send newline first to flush any partial command line, then PING
            await withTimeout(writer.write(encoder.encode("\nPING\n")), 600, "PING write");
        } catch (e) {
            finish(false);
        }
    });
}

async function attachStreamsToOpenPort(targetPort) {
    port = targetPort;

    // Ensure any previous locks held by us are cleanly released
    await stopReaderStream();
    await stopWriterStream(false);

    if (!port.writable || !port.readable) {
        throw new Error("Port streams are not available");
    }

    writer = port.writable.getWriter();
    isConnected = true;
    isStreaming = false;
    abortTransfer = false;

    // Start background reading loop
    readLoopPromise = readSerialLoop();
    updateConnectionUI(true);
    await refreshPairedPortHint();
}

async function requestNanoBaudSwitch(targetBaud, timeoutMs = 1000) {
    if (!writer) return false;
    return new Promise(async (resolve) => {
        let settled = false;
        const finish = (ok) => {
            if (settled) return;
            settled = true;
            baudAckResolver = null;
            clearTimeout(timer);
            resolve(ok);
        };
        const timer = setTimeout(() => finish(false), timeoutMs);
        baudAckResolver = (ackedBaud) => finish(ackedBaud === targetBaud);
        try {
            const encoder = new TextEncoder();
            await withTimeout(writer.write(encoder.encode(`\nBAUD:${targetBaud}\n`)), 800, `TX BAUD:${targetBaud}`);
            log(`TX: BAUD:${targetBaud}`, 'tx');
        } catch (e) {
            finish(false);
        }
    });
}

async function reopenPortAtBaud(selectedPort, baudRate) {
    await stopReaderStream();
    await stopWriterStream(true);
    await safelyClosePortHandle(selectedPort);
    await delay(150);
    await selectedPort.open({ baudRate });
    currentBaud = baudRate;
    await attachStreamsToOpenPort(selectedPort);
}

async function openAndConnectPort(selectedPort, { allowDirectReuse = true, autoSyncMode = false } = {}) {
    const lastBaud = getLastConnectedBaud();
    const configBaud = normalizeBaudRate(baudSelect ? baudSelect.value : appConfig.serial?.baud_rate);
    const probeOrder = autoSyncMode
        ? [...new Set([lastBaud, configBaud, ...SUPPORTED_BAUD_RATES].filter(b => SUPPORTED_BAUD_RATES.includes(b)))]
        : [configBaud, ...SUPPORTED_BAUD_RATES.filter(b => b !== configBaud)];
    const targetBaud = probeOrder[0];

    currentBaud = targetBaud;
    if (baudSelect) baudSelect.value = String(targetBaud);

    // Release any other stale open ports in this browser origin first
    await releaseStalePairedPorts(selectedPort);

    // Case 1: Port is ALREADY open in this browser tab/origin (paired & occupied!)
    // Try attaching directly first WITHOUT closing/reopening -> ZERO device reboot!
    let alreadyOpened = false;
    if (allowDirectReuse && (selectedPort.readable || selectedPort.writable)) {
        const readableFree = selectedPort.readable && !selectedPort.readable.locked;
        const writableFree = selectedPort.writable && !selectedPort.writable.locked;

        if (readableFree && writableFree) {
            log("♻️ Port is already open — re-attaching without rebooting Nano...", "info");
            await attachStreamsToOpenPort(selectedPort);
            const alive = await pingNano(1000);
            if (alive) {
                rememberConnectedBaud(currentBaud);
                setSerialAutoSync(true);
                log(`✅ Hot-reattached to Nano at ${currentBaud} baud (PONG confirmed, zero reboot)!`, "info");
                return true;
            }
            log("⚠️ No PONG on hot-reattach; performing clean stream close & reopen...", "info");
        } else {
            log("🧹 Port streams were locked; releasing and reopening cleanly...", "info");
        }

        if (port === selectedPort) {
            await closeSerial(true);
        } else {
            await safelyClosePortHandle(selectedPort);
        }
        await delay(250);
    }

    // Case 2: Open the port at targetBaud (with automatic retry if transiently busy)
    if (!alreadyOpened) {
        try {
            await selectedPort.open({ baudRate: targetBaud });
        } catch (openErr) {
            if (openErr.name === 'InvalidStateError') {
                log("♻️ Port reported already open; closing stale handle and reopening...", "info");
                await safelyClosePortHandle(selectedPort);
                await delay(300);
                await selectedPort.open({ baudRate: targetBaud });
            } else if (openErr.name === 'NetworkError') {
                if (autoSyncMode) {
                    log("ℹ️ Paired serial port is currently busy (held by another app/tab). Auto-sync skipped.", "info");
                    return false;
                }
                log("⚠️ Serial port busy (NetworkError). Attempting cleanup & retry...", "info");
                await closeSerial(true);
                await releaseStalePairedPorts();
                await delay(350);
                try {
                    await selectedPort.open({ baudRate: targetBaud });
                } catch (retryErr) {
                    throw new Error(
                        "Port is locked by another app/tab (e.g. headless_bridge.py, PlatformIO monitor, or another browser tab). Close the other holder and click Reset & Reconnect."
                    );
                }
            } else {
                throw openErr;
            }
        }
        await attachStreamsToOpenPort(selectedPort);
    }

    // Step A: Probe PONG at targetBaud (allows time for CH340 warm-boot init)
    let alive = await pingNano(700);
    if (!alive) {
        await delay(900); // ATmega328P old bootloader takes ~1.2s on DTR warm reset
        alive = await pingNano(900);
    }

    if (alive) {
        rememberConnectedBaud(targetBaud);
        setSerialAutoSync(true);
        if (baudSelect) baudSelect.value = String(targetBaud);
        updateConnectionUI(true);
        log(`✅ ${autoSyncMode ? 'Auto-synced' : 'Connected & verified'} with Nano at ${targetBaud} baud (PONG received)!`, "info");
        return true;
    }

    // Step B: Nano didn't respond at targetBaud — probe remaining supported rates
    const fallbackBauds = probeOrder.slice(1);
    log(`🔍 No PONG at ${targetBaud} baud — probing Nano at [${fallbackBauds.join(', ')}] to sync speed...`, "info");

    for (const probeBaud of fallbackBauds) {
        try {
            await reopenPortAtBaud(selectedPort, probeBaud);
            let found = await pingNano(700);
            if (!found) {
                await delay(900);
                found = await pingNano(900);
            }
            if (found) {
                if (autoSyncMode) {
                    // Reload auto-sync: match the connected Nano's active speed immediately (no extra switch/reset)
                    currentBaud = probeBaud;
                    if (baudSelect) baudSelect.value = String(probeBaud);
                    rememberConnectedBaud(probeBaud);
                    setSerialAutoSync(true);
                    updateConnectionUI(true);
                    log(`✅ Auto-synced with connected Nano at ${probeBaud} baud (PONG confirmed)!`, "info");
                    return true;
                }
                log(`📡 Detected Nano responding at ${probeBaud} baud! Requesting switch to ${targetBaud} baud...`, "info");
                const acked = await requestNanoBaudSwitch(targetBaud, 1000);
                if (acked) {
                    log(`⚡ Nano confirmed ACK:BAUD:${targetBaud} — switching host port to ${targetBaud} baud...`, "info");
                    await delay(60);
                    await reopenPortAtBaud(selectedPort, targetBaud);
                    let verified = await pingNano(800);
                    if (!verified) {
                        await delay(900);
                        verified = await pingNano(1000);
                    }
                    if (verified) {
                        rememberConnectedBaud(targetBaud);
                        setSerialAutoSync(true);
                        log(`🚀 High-speed link active at ${targetBaud} baud (PONG verified, 0% clock error)!`, "info");
                        return true;
                    }
                } else {
                    log(`⚠️ Firmware did not ACK BAUD:${targetBaud} (older firmware?). Staying connected at ${probeBaud} baud.`, "error");
                    currentBaud = probeBaud;
                    if (baudSelect) baudSelect.value = String(probeBaud);
                    rememberConnectedBaud(probeBaud);
                    setSerialAutoSync(true);
                    updateConnectionUI(true);
                    return true;
                }
            }
        } catch (probeErr) {
            console.warn(`Probe at ${probeBaud} failed:`, probeErr);
        }
    }

    if (autoSyncMode) {
        // No PONG on any rate during background auto-sync -> release cleanly instead of holding a dead port
        await closeSerial(true);
        log("ℹ️ Paired device did not respond to auto-sync probe — click Connect Nano when ready.", "info");
        return false;
    }

    // Manual connect fallback: leave open at targetBaud
    await reopenPortAtBaud(selectedPort, targetBaud);
    rememberConnectedBaud(targetBaud);
    setSerialAutoSync(true);
    log(`🔌 Serial port opened at ${targetBaud} baud (waiting for Nano responses or button press).`, "info");
    return true;
}

async function autoSyncPairedDeviceOnLoad() {
    if (!('serial' in navigator) || isConnected || isReconnecting) return;
    if (!isSerialAutoSyncAllowed()) {
        log("ℹ️ Auto-reconnect paused (port was manually disconnected). Click Connect Nano to reconnect.", "info");
        return;
    }
    try {
        const ports = await navigator.serial.getPorts();
        if (!ports || ports.length === 0) return;

        // Brief settle delay after page reload so previous tab's OS handle finishes closing
        await delay(200);
        if (isConnected || isReconnecting) return;

        isReconnecting = true;
        log("🔄 Paired Nano detected on reload — auto-syncing serial link & baud rate...", "info");
        await openAndConnectPort(ports[0], { allowDirectReuse: true, autoSyncMode: true });
    } catch (err) {
        console.warn("autoSyncPairedDeviceOnLoad:", err);
        if (!isConnected) {
            await closeSerial(true);
            log(`ℹ️ Auto-sync skipped (${err.message}). Click Connect Nano when ready.`, "info");
        }
    } finally {
        isReconnecting = false;
        updateConnectionUI(isConnected);
        await refreshPairedPortHint();
    }
}

if ('serial' in navigator) {
    navigator.serial.addEventListener('connect', async (e) => {
        await refreshPairedPortHint();
        if (!isConnected && !isReconnecting && isSerialAutoSyncAllowed() && e.target) {
            log("🔌 Paired Nano USB reconnected — auto-syncing speed...", "info");
            isReconnecting = true;
            try {
                await delay(300);
                await openAndConnectPort(e.target, { allowDirectReuse: true, autoSyncMode: true });
            } catch (err) {
                log(`ℹ️ USB auto-sync skipped: ${err.message}`, "info");
            } finally {
                isReconnecting = false;
                updateConnectionUI(isConnected);
                await refreshPairedPortHint();
            }
        }
    });
}

window.addEventListener('pagehide', () => {
    if (port) {
        // Best-effort quick release so page reload reclaims the OS serial port immediately
        closeSerial(true);
    }
});

if (baudSelect) {
    baudSelect.addEventListener('change', async () => {
        const newBaud = normalizeBaudRate(baudSelect.value);
        if (!isConnected || !port || isStreaming || isReconnecting) return;
        if (newBaud === currentBaud) return;

        isReconnecting = true;
        try {
            log(`⚡ Negotiating live baud rate change: ${currentBaud} → ${newBaud} baud...`, "info");
            const acked = await requestNanoBaudSwitch(newBaud, 1000);
            if (!acked) {
                log(`⚠️ Nano did not acknowledge BAUD:${newBaud} (flash updated firmware to enable dynamic speed switching). Reverting to ${currentBaud}.`, "error");
                baudSelect.value = String(currentBaud);
                return;
            }
            await delay(60);
            await reopenPortAtBaud(port, newBaud);
            let verified = await pingNano(800);
            if (!verified) {
                await delay(900);
                verified = await pingNano(1000);
            }
            if (verified) {
                rememberConnectedBaud(newBaud);
                log(`🚀 Live baud switch complete: now running at ${newBaud} baud!`, "info");
            } else {
                log(`⚠️ Reopened at ${newBaud} baud (no PONG yet — click Reset & Reconnect if needed).`, "error");
            }
        } catch (err) {
            log(`Baud switch error: ${err.message}`, "error");
        } finally {
            isReconnecting = false;
            updateConnectionUI(isConnected);
        }
    });
}

connectBtn.addEventListener('click', async () => {
    try {
        currentBaud = parseInt(baudSelect.value, 10);
        log(`Requesting serial port at ${currentBaud} baud...`, 'info');

        // Clean up any existing active session first so picker doesn't collide
        if (port) {
            await closeSerial(true);
        }

        const selectedPort = await navigator.serial.requestPort();
        await openAndConnectPort(selectedPort, { allowDirectReuse: true });
    } catch (err) {
        if (err.name === 'NotFoundError') {
            log("Port selection cancelled.", "info");
        } else {
            log(`Connection failed: ${err.message}`, 'error');
        }
        if (!isConnected) updateConnectionUI(false);
        await refreshPairedPortHint();
    }
});

async function sendRebootToNano() {
    if (!isConnected || !writer) {
        log("Not connected to Nano — connect or click Reset & Reconnect first.", "info");
        return;
    }
    try {
        if (isStreaming) {
            abortTransfer = true;
            clearPendingHandshakes("REBOOT command requested");
            await delay(100);
        }
        log("⚡ Sending REBOOT command to Nano (hardware GC9A01 re-init + current QOTD re-sync)...", "info");
        // Prefix with newline to clear any partial text in Nano RX buffer
        const encoder = new TextEncoder();
        await withTimeout(writer.write(encoder.encode("\nREBOOT\n")), 1500, "TX REBOOT");
        log("TX: REBOOT", "tx");
    } catch (err) {
        log(`REBOOT command failed: ${err.message}`, "error");
    }
}

if (reconnectSerialBtn) {
    reconnectSerialBtn.addEventListener('click', async () => {
        if (isReconnecting) return;
        isReconnecting = true;
        reconnectSerialBtn.disabled = true;

        try {
            log("🔄 [RECOVERY] Resetting serial link, re-initializing GC9A01 display & syncing current QOTD...", "info");

            // 1. Immediately abort any stuck transfer & clear UI lockouts
            abortTransfer = true;
            isStreaming = false;
            clearPendingHandshakes("Reset & Reconnect triggered");
            if (pickRandomBtn) pickRandomBtn.disabled = false;
            if (sendQotdBtn) sendQotdBtn.disabled = false;
            customSendBtn.disabled = false;
            progressBarFill.style.width = '0%';
            progressPercent.textContent = '0%';
            progressDetails.textContent = 'Recovering serial link...';

            // 2. Stage 1 (Zero-Reboot Soft Reset): if port is currently open, try stream-level reset + PING
            if (port && port.readable && port.writable) {
                log("♻️ Stage 1: Soft-resetting JS streams on open port...", "info");
                const existingPort = port;
                await stopReaderStream();
                await stopWriterStream(true);
                await delay(100);

                if (existingPort.readable && !existingPort.readable.locked &&
                    existingPort.writable && !existingPort.writable.locked) {
                    try {
                        await attachStreamsToOpenPort(existingPort);
                        const alive = await pingNano(1200);
                        if (alive) {
                            progressDetails.textContent = 'Re-initializing display...';
                            log("🎉 Serial link recovered (PONG)! Sending REBOOT to wake/re-init GC9A01 display...", "info");
                            await sendRebootToNano();
                            return;
                        }
                        log("⚠️ Nano did not respond to soft PING (may be exiting a stalled stream). Proceeding to Stage 2...", "info");
                    } catch (softErr) {
                        log(`⚠️ Soft re-attach failed (${softErr.message}). Proceeding to Stage 2...`, "info");
                    }
                }
            }

            // 3. Stage 2: Cleanly close active & stale handles, then reopen already-paired port automatically
            const targetPort = port;
            await closeSerial(true);
            await releaseStalePairedPorts();
            await delay(250);

            let portToOpen = targetPort;
            if (!portToOpen) {
                const pairedPorts = await navigator.serial.getPorts();
                if (pairedPorts.length > 0) {
                    portToOpen = pairedPorts[0];
                    log("🔌 Reclaiming previously paired serial port automatically...", "info");
                } else {
                    log("No paired port found — opening browser port picker...", "info");
                    portToOpen = await navigator.serial.requestPort();
                }
            }

            await openAndConnectPort(portToOpen, { allowDirectReuse: false });
            // Send REBOOT so firmware re-initializes the GC9A01 display (even if black) and requests current QOTD
            progressDetails.textContent = 'Re-initializing display...';
            await sendRebootToNano();
        } catch (err) {
            if (err.name !== 'NotFoundError') {
                log(`❌ Recovery failed: ${err.message}`, "error");
            }
            updateConnectionUI(false);
            progressDetails.textContent = 'Idle';
        } finally {
            isReconnecting = false;
            reconnectSerialBtn.disabled = false;
            await refreshPairedPortHint();
        }
    });
}

if (forgetSerialBtn) {
    forgetSerialBtn.addEventListener('click', async () => {
        setSerialAutoSync(false);
        try {
            await closeSerial(true);
            const ports = await navigator.serial.getPorts();
            let forgotten = 0;
            for (const p of ports) {
                await safelyClosePortHandle(p);
                if (typeof p.forget === 'function') {
                    await p.forget();
                    forgotten++;
                }
            }
            if (forgotten > 0) {
                log(`🔓 Unpaired & released ${forgotten} browser serial port(s). Click Connect Nano to pair fresh.`, "info");
            } else {
                log("🔓 Released serial handles. (No paired ports to forget.)", "info");
            }
        } catch (err) {
            log(`Error unpairing port: ${err.message}`, "error");
        } finally {
            await refreshPairedPortHint();
        }
    });
}

disconnectBtn.addEventListener('click', async () => {
    setSerialAutoSync(false);
    await closeSerial(false);
});

async function closeSerial(silent = false) {
    abortTransfer = true;
    isStreaming = false;
    isConnected = false;
    clearPendingHandshakes("Serial disconnected");

    const closingPort = port;
    port = null;

    try {
        await stopReaderStream();
        await stopWriterStream(true);
        await safelyClosePortHandle(closingPort);
    } catch (e) {
        console.warn("Error closing port:", e);
    }

    updateConnectionUI(false);
    await refreshPairedPortHint();
    if (!silent) {
        log("Disconnected cleanly from serial port.", "info");
    }
}

function updateConnectionUI(connected) {
    if (connected) {
        connectionBadge.className = "status-badge connected";
        statusText.textContent = `Connected (${currentBaud} baud)`;
        connectBtn.disabled = true;
        baudSelect.disabled = isStreaming; // Allow live baud switching when connected & idle
        disconnectBtn.disabled = false;
        resetDisplayBtn.disabled = false;
        if (rebootDeviceBtn) rebootDeviceBtn.disabled = false;
    } else {
        connectionBadge.className = "status-badge";
        statusText.textContent = "Disconnected";
        connectBtn.disabled = false;
        baudSelect.disabled = false;
        disconnectBtn.disabled = true;
        resetDisplayBtn.disabled = true;
        if (rebootDeviceBtn) rebootDeviceBtn.disabled = true;
    }
}

// ----------------------------------------------------------------------------
// Background Serial Reading Loop (Listens for BTN:PRESS, PONG & ACK Handshakes)
// ----------------------------------------------------------------------------
async function readSerialLoop() {
    let lineBuffer = "";
    const activePort = port;
    if (!activePort || !activePort.readable) return;

    const decoder = new TextDecoderStream();
    readableStreamClosed = activePort.readable.pipeTo(decoder.writable);
    reader = decoder.readable.getReader();

    try {
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            if (value) {
                lineBuffer += value;
                const lines = lineBuffer.split("\n");
                lineBuffer = lines.pop(); // Retain incomplete line

                for (const rawLine of lines) {
                    const line = rawLine.trim();
                    if (!line) continue;
                    handleIncomingSerialLine(line);
                }
            }
        }
    } catch (err) {
        if (isConnected && !isReconnecting) {
            log(`Serial read error: ${err.message}`, 'error');
        }
    } finally {
        if (reader) {
            try {
                reader.releaseLock();
            } catch (e) {}
            reader = null;
        }
    }
}

function handleIncomingSerialLine(line) {
    // 0. Health / Handshake Probe Response
    if (line === "PONG") {
        if (pongResolver) {
            const res = pongResolver;
            pongResolver = null;
            res(true);
            return;
        }
        log("[NANO] PONG", "rx");
        return;
    }

    // 1. Hardware Button Event: Arduino Nano detected physical press on Pin D2
    if (line === "BTN:PRESS") {
        log("👉 [BUTTON EVENT] Physical button pressed on Nano! Fetching new QOTD...", "info");
        fetchAndSendQOTD();
        return;
    }

    // 1b. Firmware Display Reboot, Baud Negotiation & Current QOTD Sync Request
    if (line.startsWith("ACK:BAUD:")) {
        const ackedRate = parseInt(line.substring(9), 10);
        if (baudAckResolver) {
            const res = baudAckResolver;
            baudAckResolver = null;
            res(ackedRate);
            return;
        }
        log(`⚡ [NANO] Baud rate confirmed: ${ackedRate}`, "rx");
        return;
    }

    if (line === "ERR:BAUD") {
        if (baudAckResolver) {
            const res = baudAckResolver;
            baudAckResolver = null;
            res(false);
        }
        log("❌ [NANO] Unsupported baud rate requested.", "error");
        return;
    }

    if (line === "ACK:REBOOT") {
        log("⚡ [NANO] Confirmed REBOOT — hardware re-initializing GC9A01 display...", "info");
        return;
    }

    if (line === "QOTD:REQ_CURRENT") {
        log("📺 [NANO] Display re-initialized! Firmware requested current QOTD — streaming preview...", "info");
        if (!isStreaming) {
            sendCurrentQOTD();
        }
        return;
    }

    if (line === "NANO_QOTD:READY") {
        log("📟 Arduino Nano signaled READY state.", "info");
        if (pongResolver) {
            const res = pongResolver;
            pongResolver = null;
            res(true);
        }
        return;
    }

    // 2. Transfer Handshake Signals
    if (line === "ACK:START") {
        if (ackResolver && currentWaitingBlock === -99) {
            if (ackTimer) { clearTimeout(ackTimer); ackTimer = null; }
            const res = ackResolver;
            ackResolver = null;
            ackRejecter = null;
            currentWaitingBlock = -1;
            res(true);
        }
    } else if (line.startsWith("ACK:")) {
        const ackIdx = parseInt(line.substring(4), 10);
        if (ackResolver && ackIdx === currentWaitingBlock) {
            if (ackTimer) { clearTimeout(ackTimer); ackTimer = null; }
            const res = ackResolver;
            ackResolver = null;
            ackRejecter = null;
            currentWaitingBlock = -1;
            res(true);
        }
    } else if (line.startsWith("NACK:")) {
        const nackIdx = parseInt(line.substring(5), 10);
        if (ackRejecter && nackIdx === currentWaitingBlock) {
            if (ackTimer) { clearTimeout(ackTimer); ackTimer = null; }
            const rej = ackRejecter;
            ackResolver = null;
            ackRejecter = null;
            currentWaitingBlock = -1;
            rej(new Error(`NACK for block ${nackIdx}`));
        }
    } else if (line === "DONE") {
        log("✅ Screen transfer completed successfully on Nano!", "info");
    } else {
        log(`[NANO] ${line}`, "rx");
    }
}

// ----------------------------------------------------------------------------
// Quote & Author Portrait Fetching (Historical, Cinema, Art/Jazz & Mainstream Music)
// ----------------------------------------------------------------------------
async function fetchQuote() {
    log(`Seeking Quote of the Day (${currentLang.toUpperCase()})...`, "info");

    const { pool, enabledBuckets, overallRandom } = getActiveQuotePool();

    if (pool.length > 0) {
        // When multiple sources are enabled and overall_random is false, weight enabled categories equally
        let selectionPool = pool;
        if (enabledBuckets.length > 1 && !overallRandom) {
            const chosenBucket = enabledBuckets[Math.floor(Math.random() * enabledBuckets.length)];
            selectionPool = chosenBucket.items;
        }

        // Exclude recent quotes to prevent repetitions within configured window
        const recentHistory = getRecentHistory();
        const windowSize = appConfig.timer?.no_repeat_window ?? 20;
        let candidates = selectionPool.filter(q => !recentHistory.includes(q.id));
        if (candidates.length === 0) {
            candidates = pool.filter(q => !recentHistory.includes(q.id));
        }
        if (candidates.length === 0) {
            candidates = pool;
        }

        const randomIndex = Math.floor(Math.random() * candidates.length);
        const item = candidates[randomIndex];
        recordQuoteToHistory(item.id, windowSize);

        const eraText = currentLang === 'it' ? (item.era_it || item.era) : item.era;
        const yearInfo = item.years ? ` (${item.years}, ${eraText})` : '';
        const catIcon = CATEGORY_ICONS[item.category] || '📚';
        const modeTag = overallRandom ? 'Overall Random' : 'Balanced Category';

        log(`Selected ${catIcon} #${item.id}: ${item.author}${yearInfo} [${modeTag}, pool=${pool.length}, buffer=${recentHistory.length}/${windowSize}]`, "info");
        return {
            id: item.id,
            quote: item.quote,
            quote_it: item.quote_it || item.quote,
            author: item.author,
            years: item.years,
            era: item.era,
            era_it: item.era_it,
            category: item.category || 'historical',
            role: item.role || '',
            wikiTitle: item.wikiTitle,
            portrait_file: resolvePortraitFile(item)
        };
    }

    // Default fallback
    return {
        id: 1,
        quote: "Simplicity is the ultimate sophistication.",
        quote_it: "La semplicità è l'estrema sofisticazione.",
        author: "Leonardo da Vinci",
        years: "1452–1519",
        era: "Renaissance",
        era_it: "Rinascimento",
        wikiTitle: "Leonardo_da_Vinci",
        portrait_file: "Leonardo_da_Vinci.png"
    };
}

async function loadAuthorImage(authorName, portraitFile = null) {
    // 1. Resolve via deduplicated misc/imgs/portraits/manifest.json first
    const resolvedFile = resolvePortraitFile(authorName, portraitFile);
    if (resolvedFile) {
        const cachedUrl = `misc/imgs/portraits/${resolvedFile}`;
        const cachedImg = await tryLoadImage(cachedUrl);
        if (cachedImg) {
            log(`Loaded cached portrait: ${resolvedFile}`, "info");
            return cachedImg;
        }
    }

    // 2. Query Wikipedia REST API for author thumbnail
    const cleanName = authorName
        .replace(/\(.*?\)/g, '')
        .replace(/^(Sir|Dr\.|Lord|Saint)\s+/i, '')
        .trim();

    try {
        const wikiEndpoint = `https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(cleanName.replace(/\s+/g, '_'))}`;
        const res = await fetch(wikiEndpoint);
        if (res.ok) {
            const data = await res.json();
            if (data.thumbnail && data.thumbnail.source) {
                log(`Found Wikipedia portrait for ${cleanName}`, "info");
                const netImg = await tryLoadImage(data.thumbnail.source);
                if (netImg) return netImg;
            }
        }
    } catch (e) {
        console.warn("Wikipedia lookup failed:", e);
    }

    return null; // Will draw artistic procedural monogram
}

function tryLoadImage(url) {
    return new Promise((resolve) => {
        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => resolve(img);
        img.onerror = () => resolve(null);
        img.src = url;
    });
}

// ----------------------------------------------------------------------------
// Circular 240x240 Display Renderer (4x Supersampled Anti-Aliased)
// ----------------------------------------------------------------------------
function renderScreen(quoteText, authorName, portraitImg, lang = 'it') {
    const scale = 4;
    const W = 240 * scale;
    const H = 240 * scale;
    const CX = 120 * scale;
    const CY = 120 * scale;

    const offscreen = document.createElement('canvas');
    offscreen.width = W;
    offscreen.height = H;
    const octx = offscreen.getContext('2d');
    octx.imageSmoothingEnabled = true;
    octx.imageSmoothingQuality = 'high';

    // 1. Circular Background Clip
    octx.save();
    octx.beginPath();
    octx.arc(CX, CY, 120 * scale, 0, Math.PI * 2);
    octx.clip();

    if (currentBgImage) {
        octx.drawImage(currentBgImage, 0, 0, W, H);
    } else {
        // Dark sleek radial gradient fallback
        const bgGrad = octx.createRadialGradient(CX, 80 * scale, 10 * scale, CX, CY, 120 * scale);
        bgGrad.addColorStop(0, '#151d2f');
        bgGrad.addColorStop(0.7, '#0a0e18');
        bgGrad.addColorStop(1, '#05070c');
        octx.fillStyle = bgGrad;
        octx.fillRect(0, 0, W, H);
    }

    // 1b. Authentic Tiled Damask Overlay on top of radial gradient
    const damaskOpacity = Number(appConfig?.display?.damask_opacity ?? 0.09);
    if (currentDamaskActive && currentDamaskImage && damaskOpacity > 0) {
        octx.save();
        octx.globalAlpha = Math.max(0, Math.min(1, damaskOpacity));
        octx.drawImage(currentDamaskImage, 0, 0, W, H);
        octx.restore();
    }

    // 2. Enlarged Author Portrait (Radius 42px, Diameter 84px, moved +2px down to Y=56)
    const portraitCY = 56 * scale;
    const portraitR = 42 * scale;

    if (portraitImg) {
        octx.save();
        octx.beginPath();
        octx.arc(CX, portraitCY, portraitR, 0, Math.PI * 2);
        octx.clip();

        // Center-crop portrait image to circle
        const sw = portraitImg.naturalWidth || portraitImg.width;
        const sh = portraitImg.naturalHeight || portraitImg.height;
        const minDim = Math.min(sw, sh);
        const sx = (sw - minDim) / 2;
        const sy = (sh - minDim) / 2;

        octx.drawImage(portraitImg, sx, sy, minDim, minDim, CX - portraitR, portraitCY - portraitR, portraitR * 2, portraitR * 2);
        octx.restore();
    } else {
        // Monogram placeholder circle
        octx.beginPath();
        octx.arc(CX, portraitCY, portraitR, 0, Math.PI * 2);
        octx.fillStyle = '#1c283d';
        octx.fill();

        octx.fillStyle = '#ffffff';
        octx.font = `bold ${30 * scale}px "Playfair Display", Georgia, serif`;
        octx.textAlign = 'center';
        octx.textBaseline = 'middle';
        const initial = (authorName || 'Q').trim().charAt(0).toUpperCase();
        octx.fillText(initial, CX, portraitCY);
    }

    // Antialiased Gold & White Rim around author portrait
    octx.beginPath();
    octx.arc(CX, portraitCY, portraitR + 2 * scale, 0, Math.PI * 2);
    octx.strokeStyle = '#f5b041';
    octx.lineWidth = 2.2 * scale;
    octx.stroke();

    octx.beginPath();
    octx.arc(CX, portraitCY, portraitR + 4 * scale, 0, Math.PI * 2);
    octx.strokeStyle = 'rgba(255, 255, 255, 0.45)';
    octx.lineWidth = 1 * scale;
    octx.stroke();

    // 3. Author Name (+5px spacing below portrait, Y=111) - White Playfair Display Bold
    octx.fillStyle = '#ffffff';
    octx.font = `bold ${12.5 * scale}px "Playfair Display", Georgia, serif`;
    octx.textAlign = 'center';
    octx.textBaseline = 'middle';
    octx.fillText(authorName, CX, 111 * scale);

    // Decorative divider line (1px crisp white) is drawn after 240x240 downsampling below to avoid subpixel thickening

    // 4. Multi-line Word-Wrapped Quote Text (Enlarged for high readability on 1.28" display)
    const maxSafeWidth = 158 * scale;
    const maxLines = 5;
    const qLen = quoteText.length;
    let baseFs = 11.0;
    if (qLen <= 60) {
        baseFs = 14.0;
    } else if (qLen <= 95) {
        baseFs = 13.0;
    } else if (qLen <= 130) {
        baseFs = 12.0;
    }

    const words = quoteText.split(' ');
    let lines = [];
    let chosenFs = baseFs;

    for (const fsStep of [baseFs, baseFs - 0.5, baseFs - 1.0, 10.5]) {
        octx.font = `italic ${fsStep * scale}px "Playfair Display", Georgia, serif`;
        lines = [];
        let currentLine = '';
        for (let n = 0; n < words.length; n++) {
            let testLine = currentLine + (currentLine ? ' ' : '') + words[n];
            let metrics = octx.measureText(testLine);
            if (metrics.width > maxSafeWidth && currentLine) {
                lines.push(currentLine);
                currentLine = words[n];
            } else {
                currentLine = testLine;
            }
        }
        if (currentLine) {
            lines.push(currentLine);
        }
        if (lines.length <= maxLines) {
            chosenFs = fsStep;
            break;
        }
    }

    if (lines.length > maxLines) {
        lines = lines.slice(0, maxLines);
        lines[maxLines - 1] += '...';
    }

    const fontSize = chosenFs * scale;
    const lineHeight = (chosenFs + 3.5) * scale;
    const totalTextHeight = lines.length * lineHeight;
    let textStartY = 123 * scale + (80 * scale - totalTextHeight) / 2;

    // Tripled-size English double quotes in Playfair font (logo orange #ff6600, graphical watermark behind text)
    // Measure exact text line widths & glyph ink bounds for pixel-identical alignment:
    // - Single-row quote: left & right quotes share the EXACT same optical Y (centered on the line).
    // - Multi-row quote: opening quote frames top-left of first line, closing quote frames bottom-right of last line.
    // - X placement: snug before first char of first row & after last char of last row with spacing, strictly clamped to [minX, maxX].
    const rRing = 115 * scale;
    const ringMargin = 5.0 * scale;
    const textGap = 5.5 * scale;

    // Measure first and last quote lines using the chosen quote font (Playfair Display Italic)
    octx.font = `italic ${fontSize}px "Playfair Display", Georgia, serif`;
    const firstLineW = lines.length > 0 ? octx.measureText(lines[0]).width : 0;
    const lastLineW = lines.length > 0 ? octx.measureText(lines[lines.length - 1]).width : 0;

    octx.fillStyle = 'rgba(255, 102, 0, 0.84)';
    octx.font = `bold ${48 * scale}px "Playfair Display", "DejaVu Serif", Georgia, serif`;
    octx.textAlign = 'center';
    octx.textBaseline = 'alphabetic';

    const mOpen = octx.measureText('“');
    const mClose = octx.measureText('”');

    // Compute exact visual center target Y for each quote glyph
    let targetCenterYOpen, targetCenterYClose;
    if (lines.length === 1) {
        targetCenterYOpen = textStartY;
        targetCenterYClose = textStartY;
    } else {
        targetCenterYOpen = textStartY - 2.5 * scale;
        targetCenterYClose = textStartY + (lines.length - 1) * lineHeight + 2.5 * scale;
    }

    const openAscent = mOpen.actualBoundingBoxAscent || 15.0 * scale;
    const openDescent = mOpen.actualBoundingBoxDescent || -1.5 * scale;
    const openHalfH = (openAscent + openDescent) / 2;
    const openHalfW = ((mOpen.actualBoundingBoxLeft || 9.25 * scale) + (mOpen.actualBoundingBoxRight || 9.25 * scale)) / 2;

    const closeAscent = mClose.actualBoundingBoxAscent || 15.0 * scale;
    const closeDescent = mClose.actualBoundingBoxDescent || -1.5 * scale;
    const closeHalfH = (closeAscent + closeDescent) / 2;
    const closeHalfW = ((mClose.actualBoundingBoxLeft || 9.25 * scale) + (mClose.actualBoundingBoxRight || 9.25 * scale)) / 2;

    // Circular ring compliance bounds [minOpenX, maxCloseX] across each glyph's ink top & bottom
    const dyOpen = Math.max(Math.abs((targetCenterYOpen - openHalfH) - CY), Math.abs((targetCenterYOpen + openHalfH) - CY));
    const xRingLeft = CX - Math.sqrt(Math.max(0, rRing * rRing - dyOpen * dyOpen));
    const minOpenX = xRingLeft + ringMargin + openHalfW;
    const desiredOpenX = (CX - firstLineW / 2) - textGap - openHalfW;
    const xOpenCenter = Math.max(minOpenX, desiredOpenX);

    const dyClose = Math.max(Math.abs((targetCenterYClose - closeHalfH) - CY), Math.abs((targetCenterYClose + closeHalfH) - CY));
    const xRingRight = CX + Math.sqrt(Math.max(0, rRing * rRing - dyClose * dyClose));
    const maxCloseX = xRingRight - ringMargin - closeHalfW;
    const desiredCloseX = (CX + lastLineW / 2) + textGap + closeHalfW;
    const xCloseCenter = Math.min(maxCloseX, desiredCloseX);

    // Convert desired optical center Y to alphabetic baseline Y:
    // baselineY = targetCenterY + (ascent - descent) / 2
    const yOpenBaseline = targetCenterYOpen + (openAscent - openDescent) / 2;
    const yCloseBaseline = targetCenterYClose + (closeAscent - closeDescent) / 2;

    octx.fillText('“', xOpenCenter, yOpenBaseline);
    octx.fillText('”', xCloseCenter, yCloseBaseline);

    // Restore middle baseline for quote lines
    octx.textBaseline = 'middle';

    // Draw Quote Lines on top (overlapping quotes) in Playfair Display Italic
    octx.fillStyle = '#f0f6fc';
    octx.font = `italic ${fontSize}px "Playfair Display", Georgia, serif`;
    for (let l = 0; l < lines.length; l++) {
        octx.fillText(lines[l], CX, textStartY + l * lineHeight);
    }

    // 5. Antialiased Outer Dial Rings (Gold outer + White inner rim)
    octx.beginPath();
    octx.arc(CX, CY, 118 * scale, 0, Math.PI * 2);
    octx.strokeStyle = '#f5b041';
    octx.lineWidth = 1.8 * scale;
    octx.stroke();

    octx.beginPath();
    octx.arc(CX, CY, 115 * scale, 0, Math.PI * 2);
    octx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
    octx.lineWidth = 1 * scale;
    octx.stroke();

    // Note: Bottom logo badge is NOT rendered on server/client; it is overlaid on-device from MCU Flash memory
    octx.restore();

    // 1. Downsample smoothly from 960x960 to 240x240 onto streamCanvas (WITHOUT logo for device stream)
    streamCtx.clearRect(0, 0, 240, 240);
    streamCtx.imageSmoothingEnabled = true;
    streamCtx.imageSmoothingQuality = 'high';
    streamCtx.drawImage(offscreen, 0, 0, 240, 240);

    // Crisp 1px 50%-opacity white divider under author name (half length: 56px centered x=92..147, y=120)
    streamCtx.fillStyle = 'rgba(255, 255, 255, 0.5)';
    streamCtx.fillRect(92, 120, 56, 1);

    // 2. Render onto displayCanvas with logo overlay ONLY for WebApp preview fidelity
    ctx.clearRect(0, 0, 240, 240);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(streamCanvas, 0, 0, 240, 240);

    // Overlay logo at (94, 197, 52, 32) matching exact MCU Flash placement
    if (logoImage) {
        ctx.drawImage(logoImage, 94, 197, 52, 32);
    }
}

// ----------------------------------------------------------------------------
// RGB565 Conversion with Spatial Dithering & Block-by-Block Streaming
// ----------------------------------------------------------------------------
const BAYER8_PATTERN = [
    [ 0, 32,  8, 40,  2, 34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44,  4, 36, 14, 46,  6, 38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [ 3, 35, 11, 43,  1, 33,  9, 41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47,  7, 39, 13, 45,  5, 37],
    [63, 31, 55, 23, 61, 29, 53, 21]
];

function getCanvasRGB565() {
    // Extract raw RGB565 from streamCtx (streamCanvas) WITHOUT logo
    // Arduino Nano hardware firmware overlays the logo automatically from its internal Flash memory
    const imgData = streamCtx.getImageData(0, 0, 240, 240).data;
    const totalPixels = 240 * 240;
    const buffer = new Uint8Array(totalPixels * 2); // 115,200 bytes
    const stepRB = 255.0 / 31.0;
    const stepG = 255.0 / 63.0;

    for (let y = 0; y < 240; y++) {
        const rowBayer = BAYER8_PATTERN[y & 7];
        for (let x = 0; x < 240; x++) {
            const i = y * 240 + x;
            const offset = i * 4;
            const dither = (rowBayer[x & 7] / 64.0) - 0.5;

            const r = imgData[offset];
            const g = imgData[offset + 1];
            const b = imgData[offset + 2];

            // Dithered quantization to 5-6-5 bits to eliminate banding on GC9A01 LCD
            const r5 = Math.min(Math.max(Math.round((r + dither * stepRB) / stepRB), 0), 31);
            const g6 = Math.min(Math.max(Math.round((g + dither * stepG) / stepG), 0), 63);
            const b5 = Math.min(Math.max(Math.round((b + dither * stepRB) / stepRB), 0), 31);
            const rgb565 = (r5 << 11) | (g6 << 5) | b5;

            // Big-endian transfer
            buffer[i * 2] = (rgb565 >> 8) & 0xFF;
            buffer[i * 2 + 1] = rgb565 & 0xFF;
        }
    }
    return buffer;
}

function waitForAck(expectedBlock, timeoutMs = 2000) {
    return new Promise((resolve, reject) => {
        if (ackTimer) {
            clearTimeout(ackTimer);
            ackTimer = null;
        }
        currentWaitingBlock = expectedBlock;
        ackResolver = resolve;
        ackRejecter = reject;

        ackTimer = setTimeout(() => {
            ackTimer = null;
            if (currentWaitingBlock === expectedBlock && ackRejecter) {
                const rej = ackRejecter;
                ackResolver = null;
                ackRejecter = null;
                currentWaitingBlock = -1;
                rej(new Error(`Timeout waiting for ACK:${expectedBlock}`));
            }
        }, timeoutMs);
    });
}

async function transferCanvasToNano() {
    if (!isConnected || isStreaming || !writer) return;

    try {
        isStreaming = true;
        abortTransfer = false;
        if (pickRandomBtn) pickRandomBtn.disabled = true;
        if (sendQotdBtn) sendQotdBtn.disabled = true;
        if (baudSelect) baudSelect.disabled = true;
        customSendBtn.disabled = true;
        connectionBadge.className = "status-badge streaming";
        statusText.textContent = "Streaming to GC9A01...";

        const rgbData = getCanvasRGB565();
        const BLOCK_PAYLOAD_SIZE = 240; // 240 bytes payload per block
        const TOTAL_BLOCKS = rgbData.length / BLOCK_PAYLOAD_SIZE; // 480 blocks

        log(`Starting transfer: ${TOTAL_BLOCKS} blocks (${BLOCK_PAYLOAD_SIZE} bytes/block)...`, "tx");

        // Step 1: Send START command and await ACK:START
        await sendTextCommand("START");
        await waitForAck(-99, 3000); // -99 signals ACK:START

        const startTime = Date.now();

        // Step 2: Stream each block with flow-control
        for (let blockIdx = 0; blockIdx < TOTAL_BLOCKS; blockIdx++) {
            if (abortTransfer || !isConnected || !writer) {
                throw new Error("Transfer aborted by serial reset/disconnect");
            }

            const offset = blockIdx * BLOCK_PAYLOAD_SIZE;
            const payload = rgbData.subarray(offset, offset + BLOCK_PAYLOAD_SIZE);

            // Compute single-byte sum checksum
            let checksum = 0;
            for (let i = 0; i < payload.length; i++) {
                checksum = (checksum + payload[i]) & 0xFF;
            }

            // Packet format: [0xAA, 0x55, idxH, idxL, lenH, lenL, payload(240B), checksum(1B)] = 247 bytes
            const packet = new Uint8Array(2 + 2 + 2 + BLOCK_PAYLOAD_SIZE + 1);
            packet[0] = 0xAA;
            packet[1] = 0x55;
            packet[2] = (blockIdx >> 8) & 0xFF;
            packet[3] = blockIdx & 0xFF;
            packet[4] = (BLOCK_PAYLOAD_SIZE >> 8) & 0xFF;
            packet[5] = BLOCK_PAYLOAD_SIZE & 0xFF;
            packet.set(payload, 6);
            packet[6 + BLOCK_PAYLOAD_SIZE] = checksum;

            // Transmit with retry logic & write timeout
            let retries = 3;
            let ackReceived = false;

            while (retries > 0 && !ackReceived) {
                if (abortTransfer || !isConnected || !writer) {
                    throw new Error("Transfer aborted by serial reset/disconnect");
                }
                try {
                    await withTimeout(writer.write(packet), 2000, `Write block ${blockIdx}`);
                    await waitForAck(blockIdx, 1500);
                    ackReceived = true;
                } catch (err) {
                    if (abortTransfer) throw err;
                    retries--;
                    log(`Retry block ${blockIdx} (${retries} left): ${err.message}`, "error");
                    if (retries === 0) throw err;
                }
            }

            // Update progress bar
            const percent = Math.round(((blockIdx + 1) / TOTAL_BLOCKS) * 100);
            progressBarFill.style.width = `${percent}%`;
            progressPercent.textContent = `${percent}%`;
            const elapsedSec = ((Date.now() - startTime) / 1000).toFixed(1);
            const kbps = ((blockIdx + 1) * BLOCK_PAYLOAD_SIZE / 1024 / (elapsedSec || 1)).toFixed(1);
            progressDetails.textContent = `Block ${blockIdx + 1}/${TOTAL_BLOCKS} (${kbps} KB/s, ${elapsedSec}s)`;
        }

        const totalTime = ((Date.now() - startTime) / 1000).toFixed(1);
        log(`🎉 Full 240x240 screen transferred in ${totalTime}s!`, "info");

    } catch (err) {
        log(`Streaming failed: ${err.message} (Tip: click "Reset & Reconnect" to recover without rebooting Nano)`, "error");
    } finally {
        isStreaming = false;
        updateConnectionUI(isConnected);
        if (pickRandomBtn) pickRandomBtn.disabled = false;
        if (sendQotdBtn) sendQotdBtn.disabled = false;
        customSendBtn.disabled = false;
    }
}

async function sendTextCommand(cmd) {
    if (!writer) return;
    const encoder = new TextEncoder();
    await withTimeout(writer.write(encoder.encode(cmd + '\n')), 1500, `TX ${cmd}`);
    log(`TX: ${cmd}`, 'tx');
}

// ----------------------------------------------------------------------------
// Action Handlers
// ----------------------------------------------------------------------------
async function pickRandomQOTD() {
    try {
        if (pickRandomBtn) pickRandomBtn.disabled = true;
        const qotd = await fetchQuote();
        currentQOTD = { ...currentQOTD, ...qotd };

        // Pick random background on new quote fetch (overwriting previous rendering)
        await loadRandomBackground();

        log(`Fetching portrait for ${qotd.author}...`, "info");
        const portraitImg = await loadAuthorImage(qotd.author, qotd.portrait_file);
        currentQOTD.image = portraitImg;

        const textToRender = currentLang === 'it' ? (qotd.quote_it || qotd.quote) : qotd.quote;
        renderScreen(textToRender, qotd.author, portraitImg, currentLang);

        if (selectQuoteInAuthorSelector) {
            selectQuoteInAuthorSelector(currentQOTD);
        }
        return currentQOTD;
    } catch (err) {
        log(`Error picking random QOTD: ${err.message}`, "error");
        return null;
    } finally {
        if (pickRandomBtn && !isStreaming) pickRandomBtn.disabled = false;
    }
}

async function sendCurrentQOTD() {
    if (!isConnected) {
        log("Not connected to serial port. Connect Nano first to send the current preview.", "info");
        return;
    }
    resetTimerCountdown();
    await transferCanvasToNano();
}

async function fetchAndSendQOTD() {
    resetTimerCountdown();
    const picked = await pickRandomQOTD();
    if (!picked) return;
    if (isConnected) {
        await transferCanvasToNano();
    } else {
        log("Display preview updated. Connect serial port to transfer to Nano.", "info");
    }
}

if (pickRandomBtn) {
    pickRandomBtn.addEventListener('click', pickRandomQOTD);
}

if (sendQotdBtn) {
    sendQotdBtn.addEventListener('click', sendCurrentQOTD);
}

const randomBgBtn = document.getElementById('randomBgBtn');
if (randomBgBtn) {
    randomBgBtn.addEventListener('click', cycleRandomBackground);
}

const damaskModeSelect = document.getElementById('damaskModeSelect');
if (damaskModeSelect) {
    damaskModeSelect.addEventListener('change', async () => {
        const mode = normalizeDamaskMode(damaskModeSelect.value);
        appConfig.display = {
            width: 240,
            height: 240,
            block_size: 240,
            ...appConfig.display,
            damask_mode: mode,
            damask_opacity: appConfig.display?.damask_opacity ?? 0.09
        };
        delete appConfig.display.damask_overlay;
        const cfgDamaskEl = document.getElementById('cfgDamaskMode');
        if (cfgDamaskEl) cfgDamaskEl.value = mode;

        await applyDamaskModeToCurrentPreview(mode);
        log(`🏛️ Damask overlay mode set to: ${mode}`, "info");

        try {
            localStorage.setItem('nano_qotd_config_override', JSON.stringify(appConfig));
        } catch (e) {}
        try {
            await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(appConfig, null, 2)
            });
        } catch (e) {}
    });
}

customSendBtn.addEventListener('click', async () => {
    const quote = customQuoteInput.value.trim() || (currentLang === 'it' ? currentQOTD.quote_it : currentQOTD.quote);
    const author = customAuthorInput.value.trim() || currentQOTD.author;

    log(`Applying custom quote: "${quote}" - ${author}`, "info");
    const img = await loadAuthorImage(author);
    renderScreen(quote, author, img, currentLang);

    if (isConnected) {
        await transferCanvasToNano();
    }
});

if (rebootDeviceBtn) {
    rebootDeviceBtn.addEventListener('click', sendRebootToNano);
}

resetDisplayBtn.addEventListener('click', async () => {
    if (isConnected) {
        try {
            if (isStreaming) {
                abortTransfer = true;
                clearPendingHandshakes("Display reset requested");
                await delay(100);
            }
            await sendTextCommand("RESET");
            progressBarFill.style.width = '0%';
            progressPercent.textContent = '0%';
            progressDetails.textContent = 'Idle';
        } catch (err) {
            log(`Reset command failed: ${err.message}`, "error");
        }
    }
});
