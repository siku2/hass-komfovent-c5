class KomfoventCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
  }

  setConfig(config) {
    if (!config) {
      throw new Error('Invalid configuration');
    }

    // Read dynamic entity mappings passed from Lovelace YAML
    this._config = {
      title: config.title || '',
      // Temperature sensors
      t_outdoor: config.t_outdoor || null,
      t_supply: config.t_supply || null,
      t_extract: config.t_extract || null,
      t_exhaust: config.t_exhaust || null,
      // Temperature setpoints
      set_supply: config.set_supply || null,
      set_extract: config.set_extract || null,
      // Airflow measurements
      flow_supply: config.flow_supply || null,
      flow_extract: config.flow_extract || null,
      // Fan speed percentages
      fan_supply: config.fan_supply || null,
      fan_extract: config.fan_extract || null,
      // Rotary heat exchanger
      rotor: config.rotor || null,
      efficiency: config.efficiency || null,
      // Post-heater
      heater: config.heater || null,
      // Air quality index
      aqi: config.aqi || null,
      // Filters (impurity % sensor or binary clean/dirty sensor)
      filter_outdoor: config.filter_outdoor || null,
      filter_extract: config.filter_extract || null,
    };
  }

  set hass(hass) {
    this._hass = hass;
    this.render();
  }

  getVal(entityId, decimals = 1) {
    if (!this._hass || !entityId || !this._hass.states[entityId]) return null;
    const s = this._hass.states[entityId].state;
    if (s === 'unknown' || s === 'unavailable') return null;
    const v = parseFloat(s);
    return isNaN(v) ? null : v.toFixed(decimals);
  }

  getRaw(entityId) {
    if (!this._hass || !entityId || !this._hass.states[entityId]) return null;
    const s = this._hass.states[entityId].state;
    return (s === 'unknown' || s === 'unavailable') ? null : s;
  }

  escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  getFilterState(entityId) {
    if (!entityId) return null;
    const raw = this.getRaw(entityId);
    if (raw === null) {
      return {
        available: false,
        label: '--',
        color: 'var(--secondary-text-color, #9e9e9e)',
        stroke: 'currentColor',
        fillPct: 0,
        isDirty: false,
      };
    }

    const trimmed = raw.trim();
    const num = Number(trimmed);
    if (trimmed !== '' && !isNaN(num)) {
      const pct = Math.max(0, Math.min(100, num));
      let color = '#4caf50';
      if (pct >= 80) color = '#f44336';
      else if (pct >= 60) color = '#ff9800';
      return {
        available: true,
        label: `${Math.round(pct)}%`,
        color,
        stroke: color,
        fillPct: pct,
        isDirty: pct >= 80,
      };
    }

    const normalized = trimmed.toLowerCase();
    if (['on', 'dirty', 'problem', 'true', 'change', 'replace'].includes(normalized)) {
      return {
        available: true,
        label: 'Dirty',
        color: '#f44336',
        stroke: '#f44336',
        fillPct: 100,
        isDirty: true,
      };
    }
    if (['off', 'clean', 'ok', 'false'].includes(normalized)) {
      return {
        available: true,
        label: 'OK',
        color: '#4caf50',
        stroke: '#4caf50',
        fillPct: 0,
        isDirty: false,
      };
    }

    return {
      available: true,
      label: this.escapeHtml(trimmed),
      color: 'var(--primary-text-color, #212121)',
      stroke: 'currentColor',
      fillPct: 0,
      isDirty: false,
    };
  }

  render() {
    if (!this._hass || !this._config) return;

    // Retrieve live values from configured entities
    const tOutdoor = this.getVal(this._config.t_outdoor);
    const tSupply = this.getVal(this._config.t_supply);
    const tExtract = this.getVal(this._config.t_extract);
    const tExhaust = this.getVal(this._config.t_exhaust);

    const setSupply = this.getVal(this._config.set_supply);
    const setExtract = this.getVal(this._config.set_extract);

    const flowSupply = this.getVal(this._config.flow_supply, 0);
    const flowExtract = this.getVal(this._config.flow_extract, 0);

    const fanSupply = parseFloat(this.getVal(this._config.fan_supply, 1) || 0);
    const fanExtract = parseFloat(this.getVal(this._config.fan_extract, 1) || 0);
    const rotorLevel = parseFloat(this.getVal(this._config.rotor, 1) || 0);
    const heaterLevel = parseFloat(this.getVal(this._config.heater, 0) || 0);

    const aqi = this.getRaw(this._config.aqi);

    const filterOutdoor = this.getFilterState(this._config.filter_outdoor);
    const filterExtract = this.getFilterState(this._config.filter_extract);

    const outdoorFillH = filterOutdoor ? (filterOutdoor.fillPct / 100) * 48 : 0;
    const outdoorFillY = 219 - outdoorFillH;
    const extractFillH = filterExtract ? (filterExtract.fillPct / 100) * 48 : 0;
    const extractFillY = 129 - extractFillH;

    let eff = this.getRaw(this._config.efficiency);
    if (eff !== null) {
      const effNum = parseFloat(eff);
      eff = isNaN(effNum) ? eff : `${effNum.toFixed(1)}%`;
    }

    // Dynamic rotation timing (seconds per rotation)
    const durFanExhaust = fanExtract > 0 ? Math.max(0.4, 3.5 / (fanExtract / 25)) : 0;
    const durFanSupply = fanSupply > 0 ? Math.max(0.4, 3.5 / (fanSupply / 25)) : 0;
    const durRotor = rotorLevel > 0 ? Math.max(0.7, 4.5 / (rotorLevel / 20)) : 0;

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
        }
        ha-card {
          padding: 16px;
          border-radius: var(--ha-card-border-radius, 16px);
          background: var(--ha-card-background, var(--card-background-color, #fff));
          box-shadow: var(--ha-card-box-shadow, none);
          box-sizing: border-box;
          font-family: inherit;
        }
        .card-header {
          font-size: 1.2rem;
          font-weight: 500;
          color: var(--primary-text-color);
          margin-bottom: 12px;
        }
        .svg-container {
          width: 100%;
          position: relative;
        }
        svg {
          width: 100%;
          height: auto;
          display: block;
          overflow: visible;
        }

        .txt-title { font-size: 13px; font-weight: bold; }
        .txt-sub { font-size: 11px; fill: var(--secondary-text-color, #757575); }
        .txt-val { font-size: 11px; font-weight: bold; fill: var(--primary-text-color, #212121); }
        .txt-label { font-size: 13px; font-weight: bold; fill: var(--primary-text-color, #424242); }

        .c-exhaust { fill: #ff9800; }
        .c-extract { fill: #ffb74d; }
        .c-outdoor { fill: #03a9f4; }
        .c-supply { fill: #4caf50; }

        .wireframe { stroke: var(--divider-color, #ccc); fill: none; }
        .box-component { fill: var(--card-background-color, #fff); stroke: var(--primary-text-color, #333); stroke-width: 1.5; }
        
        @keyframes spin {
          100% { transform: rotate(360deg); }
        }
        @keyframes filter-pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.35; }
        }
        .filter-alert {
          animation: filter-pulse 1.6s ease-in-out infinite;
        }
        .fan-exhaust {
          transform-origin: 240px 105px;
          ${durFanExhaust > 0 ? `animation: spin ${durFanExhaust}s linear infinite;` : ''}
        }
        .fan-supply {
          transform-origin: 460px 195px;
          ${durFanSupply > 0 ? `animation: spin ${durFanSupply}s linear infinite;` : ''}
        }
        .rotor-spin {
          transform-origin: 350px 150px;
          ${durRotor > 0 ? `animation: spin ${durRotor}s linear infinite;` : ''}
        }
      </style>

      <ha-card>
        ${this._config.title ? `<div class="card-header">${this._config.title}</div>` : ''}
        <div class="svg-container">
          <svg viewBox="0 0 700 300">
            <!-- UPPER DUCT: Extract -> Exhaust -->
            <path d="M 570 105 L 130 105" stroke="#03a9f4" stroke-width="14" stroke-linecap="round" fill="none" opacity="0.8" />
            <polygon points="120,105 135,97 135,113" fill="#03a9f4" />

            <!-- LOWER DUCT: Outdoor -> Supply -->
            <path d="M 130 195 L 570 195" stroke="#ff7043" stroke-width="14" stroke-linecap="round" fill="none" opacity="0.8" />
            <polygon points="580,195 565,187 565,203" fill="#ff7043" />

            <!-- MAIN CASING -->
            <rect x="195" y="60" width="310" height="180" rx="4" class="wireframe" stroke-width="1.8" stroke-dasharray="5,4" />

            <!-- ZONE LABELS -->
            <text x="130" y="155" text-anchor="middle" class="txt-label">OUTDOOR</text>
            <text x="570" y="155" text-anchor="middle" class="txt-label">ROOM</text>

            <!-- OUTDOOR AIR FILTER -->
            <g>
              <title>Outdoor Air Filter${filterOutdoor ? `: ${filterOutdoor.label}` : ''}</title>
              <rect x="215" y="170" width="50" height="50" class="box-component"${filterOutdoor && filterOutdoor.isDirty ? ' style="stroke:#f44336;stroke-width:2;"' : ''} />
              ${filterOutdoor && filterOutdoor.available && outdoorFillH > 0 ? `<rect x="216" y="${outdoorFillY.toFixed(1)}" width="48" height="${outdoorFillH.toFixed(1)}" fill="${filterOutdoor.color}" opacity="0.22" />` : ''}
              <polygon points="220,175 260,195 220,215" fill="none" stroke="${filterOutdoor ? filterOutdoor.stroke : 'currentColor'}" stroke-width="${filterOutdoor && filterOutdoor.available ? '1.8' : '1.5'}" />
              <polygon points="220,185 240,195 220,205" fill="none" stroke="${filterOutdoor ? filterOutdoor.stroke : 'currentColor'}" stroke-width="${filterOutdoor && filterOutdoor.available ? '1.8' : '1.5'}" />
              ${filterOutdoor && filterOutdoor.isDirty ? '<circle cx="261" cy="174" r="4" fill="#f44336" class="filter-alert" />' : ''}
            </g>
            ${filterOutdoor ? `<text x="240" y="235" text-anchor="middle" class="txt-val" style="fill:${filterOutdoor.color};">${filterOutdoor.label}</text>` : ''}

            <!-- EXHAUST FAN -->
            <rect x="215" y="80" width="50" height="50" class="box-component" />
            <g class="fan-exhaust">
              <circle cx="240" cy="105" r="21" fill="none" stroke="currentColor" stroke-width="1.5" />
              <circle cx="240" cy="105" r="4" fill="${fanExtract > 0 ? '#ff9800' : 'currentColor'}" />
              <path d="M 240 105 Q 248 93 240 86 Q 232 93 240 105" fill="${fanExtract > 0 ? '#ff9800' : 'currentColor'}" />
              <path d="M 240 105 Q 252 113 259 105 Q 252 97 240 105" fill="${fanExtract > 0 ? '#ff9800' : 'currentColor'}" />
              <path d="M 240 105 Q 232 117 240 124 Q 248 117 240 105" fill="${fanExtract > 0 ? '#ff9800' : 'currentColor'}" />
              <path d="M 240 105 Q 228 97 221 105 Q 228 113 240 105" fill="${fanExtract > 0 ? '#ff9800' : 'currentColor'}" />
            </g>
            ${this._config.fan_extract ? `<text x="240" y="73" text-anchor="middle" class="txt-val">${fanExtract.toFixed(1)}%</text>` : ''}

            <!-- ROTARY HEAT EXCHANGER -->
            <circle cx="350" cy="150" r="44" class="box-component" stroke-width="2" />
            <g class="rotor-spin">
              <circle cx="350" cy="150" r="40" fill="none" stroke="${rotorLevel > 0 ? '#4caf50' : 'currentColor'}" stroke-width="3" stroke-dasharray="24,14" />
              <path d="M 330 150 A 20 20 0 0 1 370 150" fill="none" stroke="${rotorLevel > 0 ? '#4caf50' : 'currentColor'}" stroke-width="2.5" />
              <path d="M 370 150 A 20 20 0 0 1 330 150" fill="none" stroke="${rotorLevel > 0 ? '#4caf50' : 'currentColor'}" stroke-width="2.5" />
            </g>
            ${this._config.rotor ? `<text x="350" y="52" text-anchor="middle" class="txt-val">Rotor: ${rotorLevel.toFixed(1)}%</text>` : ''}
            ${this._config.efficiency && eff !== null ? `<text x="350" y="258" text-anchor="middle" class="txt-val" style="fill:#4caf50;">Eff: ${eff}</text>` : ''}

            <!-- EXTRACT AIR FILTER -->
            <g>
              <title>Extract Air Filter${filterExtract ? `: ${filterExtract.label}` : ''}</title>
              <rect x="435" y="80" width="50" height="50" class="box-component"${filterExtract && filterExtract.isDirty ? ' style="stroke:#f44336;stroke-width:2;"' : ''} />
              ${filterExtract && filterExtract.available && extractFillH > 0 ? `<rect x="436" y="${extractFillY.toFixed(1)}" width="48" height="${extractFillH.toFixed(1)}" fill="${filterExtract.color}" opacity="0.22" />` : ''}
              <polygon points="480,85 440,105 480,125" fill="none" stroke="${filterExtract ? filterExtract.stroke : 'currentColor'}" stroke-width="${filterExtract && filterExtract.available ? '1.8' : '1.5'}" />
              <polygon points="480,95 460,105 480,115" fill="none" stroke="${filterExtract ? filterExtract.stroke : 'currentColor'}" stroke-width="${filterExtract && filterExtract.available ? '1.8' : '1.5'}" />
              ${filterExtract && filterExtract.isDirty ? '<circle cx="481" cy="84" r="4" fill="#f44336" class="filter-alert" />' : ''}
            </g>
            ${filterExtract ? `<text x="460" y="73" text-anchor="middle" class="txt-val" style="fill:${filterExtract.color};">${filterExtract.label}</text>` : ''}

            <!-- SUPPLY FAN -->
            <rect x="435" y="170" width="50" height="50" class="box-component" />
            <g class="fan-supply">
              <circle cx="460" cy="195" r="21" fill="none" stroke="currentColor" stroke-width="1.5" />
              <circle cx="460" cy="195" r="4" fill="${fanSupply > 0 ? '#03a9f4' : 'currentColor'}" />
              <path d="M 460 195 Q 468 183 460 176 Q 452 183 460 195" fill="${fanSupply > 0 ? '#03a9f4' : 'currentColor'}" />
              <path d="M 460 195 Q 472 203 479 195 Q 472 187 460 195" fill="${fanSupply > 0 ? '#03a9f4' : 'currentColor'}" />
              <path d="M 460 195 Q 452 207 460 214 Q 468 207 460 195" fill="${fanSupply > 0 ? '#03a9f4' : 'currentColor'}" />
              <path d="M 460 195 Q 448 187 441 195 Q 448 203 460 195" fill="${fanSupply > 0 ? '#03a9f4' : 'currentColor'}" />
            </g>
            ${this._config.fan_supply ? `<text x="460" y="235" text-anchor="middle" class="txt-val">${fanSupply.toFixed(1)}%</text>` : ''}

            <!-- POST-HEATER -->
            <rect x="500" y="175" width="36" height="40" class="box-component" />
            <line x1="500" y1="175" x2="536" y2="215" stroke="currentColor" stroke-width="1" />
            <text x="510" y="190" font-size="11" font-weight="bold" fill="currentColor">-</text>
            <text x="522" y="208" font-size="11" font-weight="bold" fill="currentColor">+</text>
            ${this._config.heater && heaterLevel > 0 ? `
              <circle cx="518" cy="165" r="4" fill="#f44336" />
              <text x="518" y="155" text-anchor="middle" font-size="10" font-weight="bold" fill="#f44336">${heaterLevel.toFixed(0)}%</text>
            ` : ''}

            <!-- SENSOR READINGS -->
            <!-- Top Left: Exhaust Air -->
            ${this._config.t_exhaust ? `<text x="25" y="80" class="txt-title c-exhaust">Exhaust: ${tExhaust !== null ? `${tExhaust} °C` : '--'}</text>` : ''}

            <!-- Bottom Left: Outdoor Air -->
            ${this._config.t_outdoor ? `<text x="25" y="215" class="txt-title c-outdoor">Outdoor: ${tOutdoor !== null ? `${tOutdoor} °C` : '--'}</text>` : ''}

            <!-- Top Right: Extract Air -->
            ${this._config.t_extract ? `<text x="675" y="55" text-anchor="end" class="txt-title c-extract">Extract: ${tExtract !== null ? `${tExtract} °C` : '--'}</text>` : ''}
            ${this._config.set_extract && setExtract !== null ? `<text x="675" y="73" text-anchor="end" class="txt-sub">Set: ${setExtract} °C</text>` : ''}
            ${this._config.flow_extract && flowExtract !== null ? `<text x="675" y="90" text-anchor="end" class="txt-sub">${flowExtract} m³/h</text>` : ''}
            ${this._config.aqi && aqi !== null ? `<text x="675" y="107" text-anchor="end" class="txt-sub">AQI: ${aqi}</text>` : ''}

            <!-- Bottom Right: Supply Air -->
            ${this._config.t_supply ? `<text x="675" y="200" text-anchor="end" class="txt-title c-supply">Supply: ${tSupply !== null ? `${tSupply} °C` : '--'}</text>` : ''}
            ${this._config.set_supply && setSupply !== null ? `<text x="675" y="218" text-anchor="end" class="txt-sub">Set: ${setSupply} °C</text>` : ''}
            ${this._config.flow_supply && flowSupply !== null ? `<text x="675" y="235" text-anchor="end" class="txt-sub">${flowSupply} m³/h</text>` : ''}
          </svg>
        </div>
      </ha-card>
    `;
  }

  getCardSize() {
    return 4;
  }
}

customElements.define('komfovent-card', KomfoventCard);
window.customCards = window.customCards || [];
window.customCards.push({
  type: 'komfovent-card',
  name: 'Komfovent VMC Card',
  description: 'Dynamic SVG schematic card for Komfovent C5 AHU with configurable entities'
});
