export const modelSummary = [
  {
    title: 'Speech-Only',
    value: '95.0%',
    detail: 'Strong acoustic emotion prediction.',
    accent: 'bg-slate-800/80'
  },
  {
    title: 'Text-Only',
    value: '0.0%',
    detail: 'Text modality is limited by audio filename tokens.',
    accent: 'bg-slate-800/80'
  },
  {
    title: 'Fusion',
    value: '94.6%',
    detail: 'Fusion retains acoustic strength and supports multimodal workflows.',
    accent: 'bg-slate-800/80'
  }
];

export const predictionModes = [
  { value: 'speech', label: 'Speech-Only' },
  { value: 'text', label: 'Text-Only' },
  { value: 'fusion', label: 'Multimodal Fusion' }
];

export const comparisonData = [
  { name: 'Speech', score: 95.0 },
  { name: 'Text', score: 0.0 },
  { name: 'Fusion', score: 94.6 }
];

export const confusionMatrix = {
  labels: ['angry', 'disgust', 'fear', 'happy', 'neutral', 'pleasant', 'sad'],
  values: [
    [28, 1, 0, 0, 0, 1, 0],
    [0, 24, 2, 0, 0, 0, 0],
    [0, 0, 27, 1, 0, 0, 1],
    [0, 0, 0, 30, 1, 0, 0],
    [0, 0, 0, 0, 29, 0, 0],
    [0, 0, 0, 0, 0, 28, 0],
    [0, 0, 0, 0, 0, 0, 29]
  ]
};

export const tsnePoints = [
  { x: 15, y: 22, label: 'angry' },
  { x: 30, y: 18, label: 'angry' },
  { x: 60, y: 70, label: 'happy' },
  { x: 55, y: 58, label: 'happy' },
  { x: 38, y: 40, label: 'neutral' },
  { x: 42, y: 35, label: 'neutral' },
  { x: 82, y: 15, label: 'sad' },
  { x: 80, y: 22, label: 'sad' },
  { x: 10, y: 68, label: 'fear' },
  { x: 12, y: 60, label: 'fear' },
  { x: 25, y: 12, label: 'disgust' },
  { x: 28, y: 18, label: 'disgust' },
  { x: 72, y: 78, label: 'pleasant' },
  { x: 68, y: 80, label: 'pleasant' }
];

export const emotionPerformance = [
  { emotion: 'Angry', accuracy: 0.91, f1: 0.93 },
  { emotion: 'Disgust', accuracy: 0.88, f1: 0.91 },
  { emotion: 'Fear', accuracy: 0.89, f1: 0.90 },
  { emotion: 'Happy', accuracy: 0.96, f1: 0.95 },
  { emotion: 'Neutral', accuracy: 0.94, f1: 0.94 },
  { emotion: 'Pleasant', accuracy: 0.92, f1: 0.93 },
  { emotion: 'Sad', accuracy: 0.97, f1: 0.96 }
];
