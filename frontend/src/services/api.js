const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
export const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000/ws/recognition';

export async function fetchHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/health`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch backend health:', err);
    return { status: 'offline', error: err.message };
  }
}

export async function fetchSupportedClasses() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/classes`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch classes:', err);
    return { classes: [], total: 0 };
  }
}

export async function predictSequence(sequence) {
  const res = await fetch(`${API_BASE_URL}/api/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ sequence }),
  });
  if (!res.ok) throw new Error(`HTTP error: ${res.status}`);
  return await res.json();
}

export async function fetchHistory(limit = 50) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/history?limit=${limit}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch history:', err);
    return { history: [], total: 0 };
  }
}

export async function clearHistory() {
  const res = await fetch(`${API_BASE_URL}/api/history`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error(`HTTP error: ${res.status}`);
  return await res.json();
}

export async function fetchAvailableSamples() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/samples`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch available samples:', err);
    return { samples: [], total: 0 };
  }
}

export async function fetchSampleSequence(className) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/sample/${className}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch sample sequence:', err);
    return null;
  }
}

export async function predictFrameImage(image) {
  try {
    const res = await fetch(`${API_BASE_URL}/api/predict_frame`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ image }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Frame prediction error:', err);
    return null;
  }
}
