import { getSignal } from '../data.js';

export function splitIntoPieces(text, marks) {
  const cuts = new Set([0, text.length]);
  for (const mark of marks) {
    cuts.add(Math.max(0, mark.start));
    cuts.add(Math.min(text.length, mark.end));
  }
  const points = [...cuts].sort((a, b) => a - b);
  const pieces = [];
  for (let i = 0; i < points.length - 1; i += 1) {
    const start = points[i];
    const end = points[i + 1];
    const signalIds = marks
      .filter((mark) => mark.start <= start && mark.end >= end)
      .map((mark) => mark.signal_id);
    pieces.push({ start, end, text: text.slice(start, end), signalIds: [...new Set(signalIds)] });
  }
  return pieces;
}

export default function HighlightedText({ text, marks }) {
  const pieces = splitIntoPieces(text, marks);
  return (
    <p className="email-text">
      {pieces.map((piece) =>
        piece.signalIds.length === 0 ? (
          <span key={piece.start}>{piece.text}</span>
        ) : (
          <mark
            key={piece.start}
            className="signal-mark"
            title={piece.signalIds.map((id) => getSignal(id)?.name).join(' · ')}
          >
            <span className="visually-hidden">
              {' '}(señal: {piece.signalIds.map((id) => getSignal(id)?.name).join(', ')}){' '}
            </span>
            {piece.text}
          </mark>
        )
      )}
    </p>
  );
}
