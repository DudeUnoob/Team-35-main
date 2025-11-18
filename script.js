let map;
let heatmap;

// Sample GeoJSON data. In a real application, you would fetch this from a server.
const povertyData = {
  "type": "FeatureCollection",
  "features": [
    { "type": "Feature", "properties": { "poverty_rate": 18.6 }, "geometry": { "type": "Point", "coordinates": [-86.3077, 32.3668] } }, // Montgomery, AL
    { "type": "Feature", "properties": { "poverty_rate": 22.3 }, "geometry": { "type": "Point", "coordinates": [-92.1994, 34.7465] } }, // Little Rock, AR
    { "type": "Feature", "properties": { "poverty_rate": 12.3 }, "geometry": { "type": "Point", "coordinates": [-112.0740, 33.4484] } }, // Phoenix, AZ
    { "type": "Feature", "properties": { "poverty_rate": 11.8 }, "geometry": { "type": "Point", "coordinates": [-121.4944, 38.5816] } }, // Sacramento, CA
    { "type": "Feature", "properties": { "poverty_rate": 9.3 }, "geometry": { "type": "Point", "coordinates": [-104.9903, 39.7392] } }, // Denver, CO
    { "type": "Feature", "properties": { "poverty_rate": 16.8 }, "geometry": { "type": "Point", "coordinates": [-81.6557, 30.3322] } }, // Jacksonville, FL
    { "type": "Feature", "properties": { "poverty_rate": 24.6 }, "geometry": { "type": "Point", "coordinates": [-84.3880, 33.7490] } }, // Atlanta, GA
    { "type": "Feature", "properties": { "poverty_rate": 20.3 }, "geometry": { "type": "Point", "coordinates": [-87.6298, 41.8781] } }, // Chicago, IL
    { "type": "Feature", "properties": { "poverty_rate": 21.7 }, "geometry": { "type": "Point", "coordinates": [-86.1581, 39.7684] } }, // Indianapolis, IN
    { "type": "Feature", "properties": { "poverty_rate": 29.4 }, "geometry": { "type": "Point", "coordinates": [-90.0715, 29.9511] } }, // New Orleans, LA
    { "type": "Feature", "properties": { "poverty_rate": 35.5 }, "geometry": { "type": "Point", "coordinates": [-83.0458, 42.3314] } }, // Detroit, MI
    { "type": "Feature", "properties": { "poverty_rate": 25.1 }, "geometry": { "type": "Point", "coordinates": [-93.2650, 44.9778] } }, // Minneapolis, MN
    { "type": "Feature", "properties": { "poverty_rate": 16.2 }, "geometry": { "type": "Point", "coordinates": [-92.1735, 38.5767] } }, // Jefferson City, MO
    { "type": "Feature", "properties": { "poverty_rate": 28.3 }, "geometry": { "type": "Point", "coordinates": [-90.1994, 38.6270] } }, // St. Louis, MO
    { "type": "Feature", "properties": { "poverty_rate": 28.0 }, "geometry": { "type": "Point", "coordinates": [-74.1724, 40.7357] } }, // Newark, NJ
    { "type": "Feature", "properties": { "poverty_rate": 19.2 }, "geometry": { "type": "Point", "coordinates": [-73.9712, 40.7831] } }, // New York, NY
    { "type": "Feature", "properties": { "poverty_rate": 25.1 }, "geometry": { "type": "Point", "coordinates": [-81.6944, 41.4993] } } // Cleveland, OH
  ]
};

async function initMap() {
  const { Map } = await google.maps.importLibrary("maps");
  const { HeatmapLayer } = await google.maps.importLibrary("visualization");

  map = new Map(document.getElementById('map'), {
    zoom: 4,
    center: { lat: 39.8283, lng: -98.5795 }, // Center of the U.S.
    mapId: 'DEMO_MAP_ID'
  });

  const heatmapData = getPoints();

  heatmap = new HeatmapLayer({
    data: heatmapData,
    map: map
  });

  // Customize the heatmap
  const gradient = [
    'rgba(0, 255, 255, 0)',
    'rgba(0, 255, 255, 1)',
    'rgba(0, 191, 255, 1)',
    'rgba(0, 127, 255, 1)',
    'rgba(0, 63, 255, 1)',
    'rgba(0, 0, 255, 1)',
    'rgba(0, 0, 223, 1)',
    'rgba(0, 0, 191, 1)',
    'rgba(0, 0, 159, 1)',
    'rgba(0, 0, 127, 1)',
    'rgba(63, 0, 91, 1)',
    'rgba(127, 0, 63, 1)',
    'rgba(191, 0, 31, 1)',
    'rgba(255, 0, 0, 1)'
  ];
  heatmap.set('gradient', heatmap.get('gradient') ? null : gradient);
  heatmap.set('radius', 20);
  heatmap.set('opacity', 0.6);

  map.controls[google.maps.ControlPosition.TOP_LEFT].push(document.getElementById('panel'));
}

function getPoints() {
  const points = [];
  for (const feature of povertyData.features) {
    const coords = feature.geometry.coordinates;
    const latLng = new google.maps.LatLng(coords[1], coords[0]);
    points.push({
      location: latLng,
      weight: feature.properties.poverty_rate
    });
  }
  return points;
}

initMap();
