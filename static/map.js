const COLORS = { lagging: "#d95f02", "in line": "#bdbdbd", outperforming: "#1b9e77" };

const map = L.map("map").setView([33.45, -112.07], 9);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

function describe(info) {
  const money = info.price.toLocaleString("en-US", {
    style: "currency", currency: "USD", maximumFractionDigits: 0,
  });
  return `<b>${info.city} (${info.zip})</b><br>
    Typical price: ${money}<br>
    Last 12 months: ${info.change_12m_pct}%<br>
    Vs. metro outlook: ${info.vs_metro_pts} pts (${info.outlook})`;
}

async function main() {
  const [zipsResponse, shapesResponse] = await Promise.all([
    fetch("/zips"),
    fetch("zips.geojson"),
  ]);
  const zips = await zipsResponse.json();
  const shapes = await shapesResponse.json();

  const byZip = {};
  for (const z of zips) {
    byZip[z.zip] = z;
  }

  L.geoJSON(shapes, {
    style: (feature) => {
      const info = byZip[feature.properties.ZCTA5CE20];
      return {
        color: "#555", weight: 1, fillOpacity: 0.6,
        fillColor: info ? COLORS[info.outlook] : "#eeeeee",
      };
    },
    onEachFeature: (feature, layer) => {
      const info = byZip[feature.properties.ZCTA5CE20];
      if (!info) return;
      layer.bindTooltip(describe(info), { sticky: true });
      layer.on("mouseover", () => layer.setStyle({ weight: 3 }));
      layer.on("mouseout", () => layer.setStyle({ weight: 1 }));
    },
  }).addTo(map);
}

main();