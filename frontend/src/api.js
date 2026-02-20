const API = "http://127.0.0.1:8000";

export const getGestures = async () => {
  const res = await fetch(`${API}/api/gestures`);
  return res.json();
};

export const getMapping = async () => {
  const res = await fetch(`${API}/api/mapping`);
  return res.json();
};

export const saveMapping = async (mapping) => {
  await fetch(`${API}/api/mapping`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(mapping),
  });
};

export const trainModel = async () => {
  await fetch(`${API}/api/train`, { method: "POST" });
};

export const startService = async () => {
  await fetch(`${API}/api/service/start`, { method: "POST" });
};

export const stopService = async () => {
  await fetch(`${API}/api/service/stop`, { method: "POST" });
};
