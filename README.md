# 2027 Global Geopolitics, Trade & Diplomacy Atlas

A standalone, zero-build, bilingual (**English / 繁體中文**) interactive world geopolitics website covering **205 jurisdictions** with real Natural Earth 110m vector borders, 4 choropleth color layers, multilateral & bilateral diplomacy lines, trade corridors, maritime chokepoints, and conflict flashpoints.

## Features
- **All 205 Countries & Territories:** 174 Natural Earth vector landmass polygons + 31 island/microstate/hub pins (including Hong Kong SAR, Macao SAR, Singapore, Taiwan).
- **4 Choropleth Color Layers:**
  1. Political Spectrum (Left–Right & Governance Systems)
  2. Economic Wealth (World Bank Income Groups & GDP per Capita)
  3. Citizen Happiness (World Happiness Report 2026 — 145 surveyed countries)
  4. Conflict & Geopolitical Risk
- **Interactive Overlays:** 123 explicit bilateral ties, automatic shared-bloc/treaty links, 6 major trade corridors & 5 maritime chokepoints, and 9 conflict flashpoints.
- **50 Deep Late-2026 Multi-Party Dossiers** + **155 Global Baseline Dossiers**, with 5 tabs (*Parties & Polls*, *Trade & Econ*, *Conflicts*, *Actions*, *All Connections*).
- **Instant Bilingual Switcher (`EN` / `繁體中文`)** and **Light / Dark Theme Toggle**.

## Run Locally
```bash
python3 -m http.server 8080
```
Then open `http://localhost:8080`.

## Deploy Publicly
Because this site is 100% static (`index.html` + `favicon.svg`), it can be deployed directly to **GitHub Pages**, **Cloudflare Pages**, **Vercel**, or **Netlify** with zero build steps.
