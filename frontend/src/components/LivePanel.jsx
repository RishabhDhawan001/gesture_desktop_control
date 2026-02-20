export default function LivePanel({ gesture, confidence, running }) {
  return (
    <div className="card">
      <h2>Live Detection</h2>
      <p><strong>Gesture:</strong> {gesture || "None"}</p>
      <p><strong>Confidence:</strong> {(confidence * 100).toFixed(1)}%</p>
      <p><strong>Status:</strong> {running ? "Running" : "Stopped"}</p>
    </div>
  );
}
