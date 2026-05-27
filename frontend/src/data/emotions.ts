export const emotionEmojis: Record<string, string> = {
  angry: '😠',
  disgust: '🤢',
  fear: '😨',
  happy: '😊',
  neutral: '😐',
  pleasant: '😄',
  sad: '😢'
};

export const emotionColors: Record<string, { bg: string; border: string; text: string }> = {
  angry: { bg: 'bg-red-950/80', border: 'border-red-700', text: 'text-red-200' },
  disgust: { bg: 'bg-green-950/80', border: 'border-green-700', text: 'text-green-200' },
  fear: { bg: 'bg-purple-950/80', border: 'border-purple-700', text: 'text-purple-200' },
  happy: { bg: 'bg-yellow-950/80', border: 'border-yellow-700', text: 'text-yellow-200' },
  neutral: { bg: 'bg-slate-800/80', border: 'border-slate-600', text: 'text-slate-200' },
  pleasant: { bg: 'bg-pink-950/80', border: 'border-pink-700', text: 'text-pink-200' },
  sad: { bg: 'bg-blue-950/80', border: 'border-blue-700', text: 'text-blue-200' }
};

export const emotionDescriptions: Record<string, string> = {
  angry: 'You sound frustrated or upset right now.',
  disgust: 'Your tone expresses disapproval or revulsion.',
  fear: 'You seem anxious or fearful at the moment.',
  happy: 'You sound joyful and upbeat!',
  neutral: 'Your tone is calm and composed.',
  pleasant: 'You sound delighted and content.',
  sad: 'You seem to be experiencing sadness.'
};
