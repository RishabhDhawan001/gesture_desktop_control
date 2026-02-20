export default function MappingPanel({ gestures, mapping, onChange }) {
  return (
    <div className="card">
      <h2>Gesture Mapping</h2>
      {gestures.map((g) => (
        <div key={g} className="mapping-row">
          <span>{g}</span>
          <select
            value={mapping[g]?.action || ""}
            onChange={(e) => onChange(g, e.target.value)}
          >
            <option value="">Select Action</option>
            <option value="TAB_NEXT">Next Tab</option>
            <option value="TAB_PREV">Previous Tab</option>
            <option value="MEDIA_PLAY_PAUSE">Play / Pause</option>
          </select>
        </div>
      ))}
    </div>
  );
}
