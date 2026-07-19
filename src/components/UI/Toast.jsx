import React, { useEffect, useState } from 'react';

const Toast = ({ message, type = 'success', duration = 3000, onClose }) => {
  const [isVisible, setIsVisible] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsVisible(false);
      setTimeout(onClose, 300);
    }, duration);

    return () => clearTimeout(timer);
  }, [duration, onClose]);

  const typeStyles = {
    success: 'bg-green-500 border-green-600',
    error: 'bg-red-500 border-red-600',
    warning: 'bg-yellow-500 border-yellow-600',
    info: 'bg-blue-500 border-blue-600',
  };

  const iconMap = {
    success: '✅',
    error: '❌',
    warning: '⚠️',
    info: 'ℹ️',
  };

  const getMessage = () => {
    if (typeof message === 'string') return message;
    if (typeof message === 'object') {
      return message.message || message.detail || JSON.stringify(message);
    }
    return String(message);
  };

  return (
    <div
      className={`
        fixed top-4 right-4 z-[100] max-w-sm w-full
        transform transition-all duration-300 ease-out
        ${isVisible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'}
      `}
    >
      <div
        className={`
        rounded-lg shadow-2xl border-l-4 p-4
        ${typeStyles[type] || typeStyles.success}
        bg-white
      `}
      >
        <div className="flex items-start gap-3">
          <div className="text-2xl flex-shrink-0">{iconMap[type] || '✅'}</div>

          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-900 break-words">{getMessage()}</p>
          </div>

          <button
            onClick={() => {
              setIsVisible(false);
              setTimeout(onClose, 300);
            }}
            className="flex-shrink-0 text-gray-400 hover:text-gray-600 transition"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>

        {/* Progress bar */}
        <div className="mt-3 w-full h-1 bg-gray-200 rounded-full overflow-hidden">
          <div
            className={`
              h-full rounded-full transition-all duration-300 ease-linear
              ${typeStyles[type]?.replace('border-', 'bg-') || 'bg-green-500'}
            `}
            style={{
              width: '100%',
              animation: `shrink ${duration}ms linear forwards`,
            }}
          />
        </div>
      </div>
    </div>
  );
};

// ✅ Add styles to a separate style tag in your index.css or App.css
// Add this to your index.css:
/*
@keyframes shrink {
  from { width: 100%; }
  to { width: 0%; }
}
*/

export default Toast;
