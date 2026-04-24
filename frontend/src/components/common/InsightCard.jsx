import React from 'react';
import { TrendingUp, TrendingDown, Info } from 'lucide-react';

const InsightCard = ({ insight }) => {
  const { type, text } = insight;

  // Determine styling based on insight type
  let bgColor, textColor, Icon;

  switch (type) {
    case 'positive':
      bgColor = 'bg-emerald-50';
      textColor = 'text-emerald-700';
      Icon = TrendingUp;
      break;
    case 'negative':
      bgColor = 'bg-red-50';
      textColor = 'text-red-700';
      Icon = TrendingDown;
      break;
    case 'neutral':
    default:
      bgColor = 'bg-blue-50';
      textColor = 'text-blue-700';
      Icon = Info;
      break;
  }

  return (
    <div className={`p-4 rounded-xl flex items-start gap-4 shadow-sm border border-white/50 ${bgColor} transition-opacity`}>
      <div className={`p-2 rounded-full bg-white/60 shadow-sm ${textColor}`}>
        <Icon size={20} />
      </div>
      <p className={`text-sm font-medium leading-relaxed mt-1 ${textColor}`}>
        {text}
      </p>
    </div>
  );
};

export default InsightCard;
