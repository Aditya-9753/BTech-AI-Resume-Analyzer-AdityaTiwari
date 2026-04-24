export const formatPercentage = (value, decimals = 1) => {
  if (typeof value !== 'number') return '0%';
  return `${(value * 100).toFixed(decimals)}%`;
};

export const formatNumber = (value, decimals = 2) => {
  if (typeof value !== 'number') return '0';
  return value.toFixed(decimals);
};

export const formatScore = (score) => {
  if (typeof score !== 'number') return '0';
  return Math.round(score);
};

export default formatPercentage;
