import React, { createContext, useContext, useState, useEffect } from 'react';

export const THEMES = {
  cyber: {
    id: 'cyber',
    name: 'Cyber Indigo',
    dot: 'bg-indigo-500',
    primary: 'indigo',
    accent: 'cyan',
    bgClass: 'bg-[#090d16]',
    radialGlow: 'radial-gradient(circle at 50% 0%, rgba(99, 102, 241, 0.18) 0%, rgba(6, 182, 212, 0.08) 35%, transparent 70%)',
    gradientText: 'from-indigo-400 via-purple-300 to-cyan-400',
    gradientBtn: 'from-indigo-600 via-purple-600 to-cyan-500 hover:from-indigo-500 hover:via-purple-500 hover:to-cyan-400',
    btnShadow: 'shadow-lg shadow-indigo-600/25',
    activeNav: 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-600/30',
    badge: 'bg-indigo-500/10 text-indigo-400 border-indigo-500/20',
    cardBorderHover: 'hover:border-indigo-500/40',
    ring: 'ring-indigo-500/50',
    accentColor: '#6366f1'
  },
  emerald: {
    id: 'emerald',
    name: 'Emerald Aurora',
    dot: 'bg-emerald-500',
    primary: 'emerald',
    accent: 'teal',
    bgClass: 'bg-[#06120e]',
    radialGlow: 'radial-gradient(circle at 50% 0%, rgba(16, 185, 129, 0.18) 0%, rgba(20, 184, 166, 0.08) 35%, transparent 70%)',
    gradientText: 'from-emerald-400 via-teal-300 to-cyan-400',
    gradientBtn: 'from-emerald-600 via-teal-600 to-cyan-600 hover:from-emerald-500 hover:via-teal-500 hover:to-cyan-500',
    btnShadow: 'shadow-lg shadow-emerald-600/25',
    activeNav: 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-md shadow-emerald-600/30',
    badge: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    cardBorderHover: 'hover:border-emerald-500/40',
    ring: 'ring-emerald-500/50',
    accentColor: '#10b981'
  },
  sunset: {
    id: 'sunset',
    name: 'Sunset Nebula',
    dot: 'bg-rose-500',
    primary: 'rose',
    accent: 'amber',
    bgClass: 'bg-[#120914]',
    radialGlow: 'radial-gradient(circle at 50% 0%, rgba(244, 63, 94, 0.18) 0%, rgba(245, 158, 11, 0.08) 35%, transparent 70%)',
    gradientText: 'from-rose-400 via-pink-300 to-amber-300',
    gradientBtn: 'from-rose-600 via-pink-600 to-amber-500 hover:from-rose-500 hover:via-pink-500 hover:to-amber-400',
    btnShadow: 'shadow-lg shadow-rose-600/25',
    activeNav: 'bg-gradient-to-r from-rose-600 to-amber-600 text-white shadow-md shadow-rose-600/30',
    badge: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    cardBorderHover: 'hover:border-rose-500/40',
    ring: 'ring-rose-500/50',
    accentColor: '#f43f5e'
  },
  ocean: {
    id: 'ocean',
    name: 'Ocean Deep',
    dot: 'bg-sky-500',
    primary: 'sky',
    accent: 'blue',
    bgClass: 'bg-[#070e1b]',
    radialGlow: 'radial-gradient(circle at 50% 0%, rgba(14, 165, 233, 0.18) 0%, rgba(59, 130, 246, 0.08) 35%, transparent 70%)',
    gradientText: 'from-sky-400 via-blue-300 to-indigo-300',
    gradientBtn: 'from-sky-500 via-blue-600 to-indigo-600 hover:from-sky-400 hover:via-blue-500 hover:to-indigo-500',
    btnShadow: 'shadow-lg shadow-sky-600/25',
    activeNav: 'bg-gradient-to-r from-sky-600 to-blue-600 text-white shadow-md shadow-sky-600/30',
    badge: 'bg-sky-500/10 text-sky-400 border-sky-500/20',
    cardBorderHover: 'hover:border-sky-500/40',
    ring: 'ring-sky-500/50',
    accentColor: '#0ea5e9'
  }
};

const ThemeContext = createContext();

export function ThemeProvider({ children }) {
  const [themeId, setThemeId] = useState(() => {
    return localStorage.getItem('isl-theme') || 'cyber';
  });

  const currentTheme = THEMES[themeId] || THEMES.cyber;

  const setTheme = (id) => {
    if (THEMES[id]) {
      setThemeId(id);
      localStorage.setItem('isl-theme', id);
    }
  };

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', themeId);
  }, [themeId]);

  return (
    <ThemeContext.Provider value={{ theme: currentTheme, themeId, setTheme, themes: THEMES }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
}
