import { useEffect, useState } from "react";
import {
  getGestures,
  getMapping,
  saveMapping,
  trainModel,
  startService,
  stopService,
} from "./api";
import LivePanel from "./components/LivePanel";
import MappingPanel from "./components/MappingPanel";
import "./styles.css";

export default function App() {
  const [gestures, setGestures] = useState([]);
  const [mapping, setMapping] = useState({});
  const [gesture, setGesture] = useState(null);
  const [confidence, setConfidence] = useState(0);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    loadData();
    connectWebSocket();
  }, []);

  const loadData = async () => {
    const g = await getGestures();
    setGestures(g.gestures);
    const m = await getMapping();
    setMapping(m);
  };

  const connectWebSocket = () => {
    const ws = new WebSocket("ws://127.0.0.1:8000/ws");

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === "prediction") {
        setGesture(data.gesture);
        setConfidence(data.confidence);
      }

      if (data.type === "status") {
        setRunning(data.running);
      }
    };
  };

  const handleMappingChange = async (gesture, action) => {
    const updated = { ...mapping, [gesture]: { action } };
    setMapping(updated);
    await saveMapping(updated);
  };

  return (
    <div className="container">
      <h1>Gesture Desktop Control</h1>

      <div className="controls">
        <button onClick={trainModel}>Retrain Model</button>
        <button onClick={startService}>Start</button>
        <button onClick={stopService}>Stop</button>
      </div>

      <LivePanel
        gesture={gesture}
        confidence={confidence}
        running={running}
      />

      <MappingPanel
        gestures={gestures}
        mapping={mapping}
        onChange={handleMappingChange}
      />
    </div>
  );
}
